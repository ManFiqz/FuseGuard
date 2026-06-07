"""
Load configuration from environment / .env file.
All hardware-specific settings live here so gpio_monitor and mqtt_client
stay free of magic numbers.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Room identity ─────────────────────────────────────────────────────────────
ROOM_ID = os.environ.get("ROOM_ID", "").strip()
if not ROOM_ID:
    raise EnvironmentError("ROOM_ID must be set in .env (e.g. ROOM_ID=101)")

# ── MQTT broker ───────────────────────────────────────────────────────────────
MQTT_HOST     = os.environ.get("MQTT_BROKER_HOST", "").strip()
MQTT_PORT     = int(os.environ.get("MQTT_BROKER_PORT", 8883))
MQTT_USER     = os.environ.get("MQTT_BROKER_USER", "")
MQTT_PASSWORD = os.environ.get("MQTT_BROKER_PASSWORD", "")

if not MQTT_HOST:
    raise EnvironmentError("MQTT_BROKER_HOST must be set in .env")

# ── Timing ────────────────────────────────────────────────────────────────────
# How often to sample GPIO pins (seconds).  1.0 gives 1 Hz polling.
POLL_INTERVAL      = float(os.environ.get("POLL_INTERVAL", 1.0))
# How often to publish a heartbeat even when nothing has changed (seconds).
HEARTBEAT_INTERVAL = int(os.environ.get("HEARTBEAT_INTERVAL", 30))

# ── MQTT topics ───────────────────────────────────────────────────────────────
TOPIC_BREAKERS  = f"fuseguard/rooms/{ROOM_ID}/breakers"
TOPIC_HEARTBEAT = f"fuseguard/rooms/{ROOM_ID}/heartbeat"

# ── GPIO pin assignments ──────────────────────────────────────────────────────
# Each entry maps a breaker label to a BCM GPIO pin number.
# Reed switch wired between the pin and GND with an internal pull-up.
#   Switch closed (MCB ON)    → pin pulled LOW  → gpiozero Button.is_pressed = True
#   Switch open   (MCB TRIPPED) → pin floats HIGH → gpiozero Button.is_pressed = False
#
# Override any pin via environment:  B1_PIN=17  B2_PIN=27  B3_PIN=22
BREAKER_PINS: dict[str, int] = {}
for label, default_pin in [("B1", 17), ("B2", 27), ("B3", 22)]:
    env_key = f"{label}_PIN"
    pin = int(os.environ.get(env_key, default_pin))
    BREAKER_PINS[label] = pin

# ── Mock mode ─────────────────────────────────────────────────────────────────
# Set MOCK_GPIO=true to run without real hardware (for development / testing).
MOCK_GPIO = os.environ.get("MOCK_GPIO", "false").lower() == "true"
