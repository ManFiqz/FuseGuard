#!/usr/bin/env python3
"""
FuseGuard — Raspberry Pi room node.

Responsibilities:
  1. Poll reed switch GPIO pins at POLL_INTERVAL seconds.
  2. On any state change, publish breaker states to MQTT immediately.
  3. Publish a heartbeat every HEARTBEAT_INTERVAL seconds regardless.
  4. Handle SIGTERM / SIGINT for clean shutdown (e.g. from systemd).

Run:
  python main.py

Mock mode (no GPIO hardware):
  MOCK_GPIO=true python main.py
"""

import logging
import signal
import sys
import time
import threading

from config import POLL_INTERVAL, HEARTBEAT_INTERVAL, ROOM_ID
from gpio_monitor import GPIOMonitor
from mqtt_client import MQTTClient

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("main")


# ── Globals used by shutdown handler ─────────────────────────────────────────
_running = True
_gpio: GPIOMonitor | None = None
_mqtt: MQTTClient  | None = None


def _shutdown(signum, frame):
    global _running
    logger.info("Shutdown signal received — stopping …")
    _running = False


signal.signal(signal.SIGTERM, _shutdown)
signal.signal(signal.SIGINT,  _shutdown)


# ── Heartbeat thread ──────────────────────────────────────────────────────────

def _heartbeat_loop(gpio: GPIOMonitor, mqtt: MQTTClient):
    """Send a heartbeat with the latest state snapshot every HEARTBEAT_INTERVAL s."""
    while _running:
        try:
            states = gpio.read_all()
            mqtt.publish_heartbeat(states)
            logger.debug("Heartbeat sent")
        except Exception as exc:
            logger.error("Heartbeat error: %s", exc)
        # Sleep in small chunks so shutdown is responsive
        for _ in range(HEARTBEAT_INTERVAL * 10):
            if not _running:
                break
            time.sleep(0.1)


# ── Main loop ─────────────────────────────────────────────────────────────────

def main():
    global _gpio, _mqtt

    logger.info("FuseGuard Pi node starting — Room %s", ROOM_ID)

    _gpio = GPIOMonitor()
    _mqtt = MQTTClient()
    _mqtt.connect()

    # Publish full state on startup so the dashboard is immediately accurate
    initial = _gpio.read_all()
    _mqtt.publish_breaker_states(initial)
    logger.info("Startup states published: %s", initial)

    # Heartbeat runs in a background daemon thread
    hb = threading.Thread(target=_heartbeat_loop, args=(_gpio, _mqtt), daemon=True)
    hb.start()

    logger.info("Polling GPIO every %.1fs …", POLL_INTERVAL)
    try:
        while _running:
            changes = _gpio.poll_changes()
            if changes:
                _mqtt.publish_breaker_states(_gpio.read_all())
            time.sleep(POLL_INTERVAL)
    finally:
        logger.info("Cleaning up …")
        _gpio.close()
        _mqtt.disconnect()
        logger.info("Stopped.")


if __name__ == "__main__":
    main()
