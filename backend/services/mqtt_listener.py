"""
Subscribes to the MQTT broker and routes incoming messages to alert_engine.
Runs in a daemon thread — starts automatically when MQTT_BROKER_HOST is set.

Expected topic structure (published by the Raspberry Pi):
  fuseguard/rooms/{room_id}/breakers  →  {"B1":"ON","B2":"TRIPPED","ts":1234567890}
  fuseguard/rooms/{room_id}/heartbeat →  {"pi_id":"pi-101","uptime_s":86400,"ts":...}
"""

import json
import logging
import ssl
import threading
import time
from datetime import datetime

import paho.mqtt.client as mqtt
from services.alert_engine import (
    process_breaker_update,
    process_room_offline,
    process_room_online,
)

logger = logging.getLogger(__name__)

# How often (seconds) the checker thread wakes to evaluate heartbeat ages
_CHECKER_INTERVAL = 30


class MQTTListener:
    def __init__(self, app):
        self.app = app
        cfg = app.config
        self.host = cfg.get("MQTT_BROKER_HOST", "localhost")
        self.port = int(cfg.get("MQTT_BROKER_PORT", 1883))
        self.user = cfg.get("MQTT_BROKER_USER", "")
        self.password = cfg.get("MQTT_BROKER_PASSWORD", "")
        self.base_topic = cfg.get("MQTT_BASE_TOPIC", "fuseguard")
        self.client = None

        # Heartbeat tracking: {room_id: datetime of last heartbeat}
        self._last_heartbeat: dict = {}
        # Rooms that currently have an active PI_OFFLINE alert open
        self._offline_alerted: set = set()
        self._hb_lock = threading.Lock()

    def start(self):
        self.client = mqtt.Client(client_id="fuseguard-backend")
        if self.user:
            self.client.username_pw_set(self.user, self.password)

        # HiveMQ Cloud (and most cloud brokers) require TLS on port 8883
        if self.port == 8883:
            self.client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)
            logger.info("TLS enabled for MQTT connection")

        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = self._on_disconnect
        self.client.reconnect_delay_set(min_delay=2, max_delay=30)

        thread = threading.Thread(target=self._run, daemon=True, name="mqtt-listener")
        thread.start()

        checker = threading.Thread(
            target=self._heartbeat_check_loop, daemon=True, name="hb-checker"
        )
        checker.start()

        logger.info("MQTT listener thread started (broker=%s:%s)", self.host, self.port)

    def _run(self):
        try:
            self.client.connect(self.host, self.port, keepalive=60)
            self.client.loop_forever()
        except Exception as exc:
            logger.error("MQTT listener failed to connect: %s", exc)

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info("MQTT connected to %s:%s", self.host, self.port)
            client.subscribe(f"{self.base_topic}/rooms/+/breakers")
            client.subscribe(f"{self.base_topic}/rooms/+/heartbeat")
        else:
            logger.warning("MQTT connection refused (rc=%s)", rc)

    def _on_message(self, client, userdata, msg):
        try:
            # e.g. "fuseguard/rooms/102/breakers"
            parts = msg.topic.split("/")
            if len(parts) < 4:
                return
            room_id = parts[2]
            event_type = parts[3]
            payload = json.loads(msg.payload.decode())

            if event_type == "breakers":
                states = {k: v for k, v in payload.items() if k.startswith("B")}
                process_breaker_update(self.app, room_id, states)

            elif event_type == "heartbeat":
                self._handle_heartbeat(room_id)

        except Exception as exc:
            logger.error("Error handling MQTT message on %s: %s", msg.topic, exc)

    def _handle_heartbeat(self, room_id: str):
        """Update last-seen time and resolve any active offline alert."""
        with self._hb_lock:
            previously_offline = room_id in self._offline_alerted
            self._last_heartbeat[room_id] = datetime.utcnow()
            if previously_offline:
                self._offline_alerted.discard(room_id)

        if previously_offline:
            process_room_online(self.app, room_id)
            logger.info("Room %s heartbeat resumed — offline alert resolved", room_id)

    def _heartbeat_check_loop(self):
        """Daemon thread: checks heartbeat ages every _CHECKER_INTERVAL seconds."""
        while True:
            time.sleep(_CHECKER_INTERVAL)
            self._check_heartbeats()

    def _check_heartbeats(self):
        """Read timeout from settings and flag any stale rooms."""
        try:
            with self.app.app_context():
                from models import Setting
                offline_enabled = Setting.query.filter_by(key="offline_alert_enabled").first()
                if offline_enabled and offline_enabled.value.lower() == "false":
                    return  # Feature disabled in settings

                timeout_row = Setting.query.filter_by(key="heartbeat_timeout_seconds").first()
                timeout_s = int(timeout_row.value) if timeout_row else 60

            now = datetime.utcnow()
            with self._hb_lock:
                snapshot = dict(self._last_heartbeat)
                already_alerted = set(self._offline_alerted)

            for room_id, last_seen in snapshot.items():
                elapsed = (now - last_seen).total_seconds()
                if elapsed > timeout_s and room_id not in already_alerted:
                    with self._hb_lock:
                        self._offline_alerted.add(room_id)
                    process_room_offline(self.app, room_id, elapsed)

        except Exception as exc:
            logger.error("Heartbeat checker error: %s", exc)

    def _on_disconnect(self, client, userdata, rc):
        if rc != 0:
            logger.warning("MQTT disconnected unexpectedly (rc=%s) — will retry", rc)
