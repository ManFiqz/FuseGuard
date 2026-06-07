"""
MQTT client wrapper for FuseGuard Pi nodes.

Handles:
  - TLS connection to HiveMQ Cloud (port 8883)
  - Auto-reconnect with exponential back-off
  - JSON publish helpers for breaker states and heartbeat
"""

import json
import logging
import ssl
import time
import paho.mqtt.client as mqtt
from config import (
    MQTT_HOST, MQTT_PORT, MQTT_USER, MQTT_PASSWORD,
    ROOM_ID, TOPIC_BREAKERS, TOPIC_HEARTBEAT,
)

logger = logging.getLogger(__name__)

_RECONNECT_DELAYS = [2, 5, 10, 30, 60]  # seconds between retries


class MQTTClient:
    """
    Thin wrapper around paho-mqtt that stays connected and exposes
    two publish methods: breaker_states() and heartbeat().
    """

    def __init__(self):
        client_id = f"fuseguard-room{ROOM_ID}-{int(time.time())}"
        self._client = mqtt.Client(client_id=client_id)
        self._client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

        # TLS required for HiveMQ Cloud (port 8883)
        if MQTT_PORT == 8883:
            self._client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)

        self._client.on_connect    = self._on_connect
        self._client.on_disconnect = self._on_disconnect
        self._connected = False

    # ── Connection management ─────────────────────────────────────────────────

    def connect(self):
        """Block until the first successful connection."""
        attempt = 0
        while True:
            try:
                logger.info("Connecting to %s:%d …", MQTT_HOST, MQTT_PORT)
                self._client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
                self._client.loop_start()
                # Give the on_connect callback a moment to fire
                deadline = time.time() + 10
                while not self._connected and time.time() < deadline:
                    time.sleep(0.2)
                if self._connected:
                    return
                raise ConnectionError("Timeout waiting for CONNACK")
            except Exception as exc:
                delay = _RECONNECT_DELAYS[min(attempt, len(_RECONNECT_DELAYS) - 1)]
                logger.warning("Connection failed (%s). Retrying in %ds …", exc, delay)
                attempt += 1
                time.sleep(delay)

    def disconnect(self):
        self._client.loop_stop()
        self._client.disconnect()
        logger.info("MQTT disconnected")

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self._connected = True
            logger.info("MQTT connected to %s", MQTT_HOST)
        else:
            logger.error("MQTT connect failed, rc=%d", rc)

    def _on_disconnect(self, client, userdata, rc):
        self._connected = False
        if rc != 0:
            logger.warning("Unexpected MQTT disconnect (rc=%d) — paho will retry", rc)

    # ── Publish helpers ───────────────────────────────────────────────────────

    def publish_breaker_states(self, states: dict):
        """
        Publish current breaker states.

        Payload: {"B1": "ON", "B2": "TRIPPED", "B3": "ON", "room_id": "101"}
        Topic:   fuseguard/rooms/101/breakers
        """
        payload = {**states, "room_id": ROOM_ID}
        self._publish(TOPIC_BREAKERS, payload)

    def publish_heartbeat(self, states: dict):
        """
        Publish heartbeat with current breaker snapshot.

        Payload: {"room_id": "101", "status": "online", "breakers": {...}}
        Topic:   fuseguard/rooms/101/heartbeat
        """
        payload = {"room_id": ROOM_ID, "status": "online", "breakers": states}
        self._publish(TOPIC_HEARTBEAT, payload)

    def _publish(self, topic: str, payload: dict):
        if not self._connected:
            logger.warning("Not connected — skipping publish to %s", topic)
            return
        try:
            result = self._client.publish(topic, json.dumps(payload), qos=1)
            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                logger.error("Publish failed on %s, rc=%d", topic, result.rc)
            else:
                logger.debug("Published to %s: %s", topic, payload)
        except Exception as exc:
            logger.error("Publish exception on %s: %s", topic, exc)
