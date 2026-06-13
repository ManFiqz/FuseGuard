# FuseGuard – Wiring Diagram & GPIO Reference

## System Overview

```
[ Distribution Board / Fuse Box ]
        |
  +-----+-----+
  |  MCB (B1) |  ← Miniature Circuit Breaker (ON / TRIPPED)
  |  MCB (B2) |     Production: reed switch on MCB lever
  |  MCB (B3) |     Development: pushbutton simulates trip
  |  MCB (B4) |
  |  MCB (B5) |
  |  MCB (B6) |
  +-----+-----+
        |
  [ Pushbuttons / Reed Switches ]  ← 1 per MCB, INPUT_PULLUP
  [ Status LEDs ]                  ← 1 per MCB, shows current state
        |
  [ ESP32 Dev Board ]              ← NodeMCU-32S or equivalent
        |  (Wi-Fi / LAN)
  [ Mosquitto MQTT Broker ]        ← Local LAN, port 1883
        |
  [ Flask Backend ]                ← Alert engine + Socket.IO
        |
  [ Web Dashboard ]                ← Browser-based UI
```

---

## Sensing Principle

In the development setup a pushbutton simulates each MCB:

| Button State | GPIO State | ESP32 Reports |
|---|---|---|
| Not pressed (MCB ON) | HIGH — internal pull-up active | `"ON"` |
| Pressed (MCB TRIPPED) | LOW — button shorts to GND | `"TRIPPED"` |

In production, replace each pushbutton with a NO (Normally Open) reed switch mounted
on the MCB lever. A neodymium magnet glued to the lever closes the switch when the
MCB is ON, and opens it (TRIPPED) when the breaker trips.

---

## ESP32 Pin Mapping (6 circuits)

| Circuit | Label | Default Name | LED GPIO | Button GPIO | Notes |
|---------|-------|--------------|----------|-------------|-------|
| 1 | B1 | Lights   | GPIO 4  | GPIO 14 | |
| 2 | B2 | AC       | GPIO 5  | GPIO 27 | |
| 3 | B3 | Outlets  | GPIO 18 | GPIO 26 | |
| 4 | B4 | Bathroom | GPIO 19 | GPIO 25 | |
| 5 | B5 | Kitchen  | GPIO 21 | GPIO 32 | |
| 6 | B6 | Spare    | GPIO 22 | GPIO 13 | |

**BOOT button:** GPIO 0 (built-in). Hold for 3 seconds to re-open the WiFiManager
configuration portal without wiping saved Wi-Fi credentials.

---

## Wiring Schematic (per circuit)

```
Button / Reed Switch
────────────────────
3.3 V (INPUT_PULLUP) ──┬── ESP32 GPIO (Button Pin)
                        │
                      [ Button / Reed Switch ]
                        │
                       GND

Status LED
──────────
ESP32 GPIO (LED Pin)
        │
      [330 Ω resistor]
        │
      [LED anode  (+)]
        │
      [LED cathode (–)]
        │
       GND
```

LED logic (active-LOW drive):
- `HIGH` → LED **on** → circuit Normal
- `LOW`  → LED **off** → circuit Tripped

---

## Materials Required

### Development (breadboard demo)

| Item | Qty | Notes |
|------|-----|-------|
| ESP32 development board | 1× | NodeMCU-32S, DevKit v1, or equivalent |
| LED (any colour) | 6× | Status indicator per circuit |
| 330 Ω resistor | 6× | Current-limiting for each LED |
| Tactile pushbutton | 6× | Simulates MCB trip |
| Breadboard | 1× | 400-point or larger |
| Jumper wires (M-M) | ~30× | |
| USB cable | 1× | Power + firmware upload |

### Production (hotel room installation)

| Item | Qty | Notes |
|------|-----|-------|
| NO reed switch | 6× | MKA10110 or similar, rated ≥ 50 V / 0.5 A |
| Neodymium magnet (10×5×3 mm) | 6× | Attach to MCB lever with cable ties or adhesive |
| 2-conductor 26 AWG wire | ~2 m per circuit | Reed switch to ESP32 enclosure |
| Weatherproof DIN-rail enclosure | 1× | Mount ESP32 inside or beside the fuse box cabinet |
| 5 V USB power supply | 1× | Stable, UPS-backed preferred for 24/7 operation |

---

## MQTT Topics

The ESP32 publishes to two topics per room:

```
fuseguard/rooms/{roomId}/breakers
→ {"B1":"ON","B2":"TRIPPED","B3":"ON","B4":"ON","B5":"ON","B6":"ON","ts":12345}

fuseguard/rooms/{roomId}/heartbeat
→ {"pi_id":"esp32-{roomId}","uptime_s":3600,"ts":12345}
```

**Broker:** Local Mosquitto instance at `<your-PC-local-IP>:1883` (LAN, no TLS required).  
**Room ID** is configured via the captive portal on first boot and persisted to ESP32 flash.

---

## First-Time Configuration (WiFiManager Captive Portal)

On first boot — or after flashing new firmware — the ESP32 creates a Wi-Fi access point:

| Field | Value |
|-------|-------|
| SSID | `FuseGuard-Setup` |
| Portal URL | `192.168.4.1` |
| Timeout | 120 seconds (then reboots) |

Connect to `FuseGuard-Setup` from any phone or laptop, open `192.168.4.1`, and fill in:

1. **Wi-Fi SSID + Password** — hotel/LAN network
2. **MQTT Broker IP** — IP address of the machine running Mosquitto
3. **Room ID** — e.g. `101`, `205`, `302`

Settings are saved to ESP32 flash (Preferences library). To re-open the portal without
resetting Wi-Fi credentials, hold the **BOOT button for 3 seconds** — all LEDs will
flash three times as confirmation.

---

## Auto-Discovery

No database pre-configuration is needed before deploying a new ESP32.  
On the first MQTT message from an unknown Room ID, the backend automatically:

1. Creates a new Room record (floor derived from `room_id ÷ 100`)
2. Creates CircuitBreaker records for each label in the message (B1–B6)
3. Emits a `new_room` Socket.IO event — the Room List updates live on all dashboards

---

## Heartbeat & Connectivity

```
[ ESP32 Room Node ]
      │  Wi-Fi (hotel LAN)
[ Mosquitto MQTT Broker ]  port 1883
      │
[ Flask Backend — alert_engine.py ]
      │
      ├─ fuseguard/rooms/{room_id}/breakers   → circuit states (on change)
      └─ fuseguard/rooms/{room_id}/heartbeat  → alive signal every 30 s
```

If an ESP32 stops sending heartbeats for longer than `heartbeat_timeout_seconds`
(default: 60 s), the backend creates a **"Room Node Offline"** warning alert.
When the ESP32 reconnects and resumes heartbeats the alert is automatically resolved.

---

## Safety Notes

> **IMPORTANT — Read before installation**

1. **Never touch live conductors.** Reed switches are mounted externally on the MCB
   lever — no contact with live wires is required.
2. **Only a qualified electrician** should open the distribution board panel.
3. The ESP32 and all wiring must be **isolated from mains voltage**.
   MCBs operate at 240 V AC; ESP32 GPIO is 3.3 V DC.
4. Use a **separate cable conduit** for reed switch wiring; never bundle with mains cables.
5. Ensure the USB power supply is **UPS-backed** where possible for 24/7 monitoring.
6. Label all wiring at both ends with the circuit ID (B1, B2, …).
