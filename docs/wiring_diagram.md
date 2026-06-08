# FuseGuard – Wiring Diagram & GPIO Reference

## System Overview

```
[ Distribution Board / Fuse Box ]
        |
  +-----+-----+
  |  MCB (B1) |  ← Miniature Circuit Breaker (ON / TRIPPED)
  |  MCB (B2) |
  |  MCB (B3) |
  |  MCB (B4) |
  +-----+-----+
        |
  [ Reed Switches ]   ← 1 per MCB, NO (Normally Open) type
        |
  [ GPIO Inputs ]     ← Raspberry Pi GPIO header
        |
  [ Raspberry Pi ]    ← Runs fuseguard Pi software
        |  (Wi-Fi / LAN)
  [ MQTT Broker ]     ← HiveMQ Cloud TLS
        |
  [ Flask Backend ]   ← Alert engine + WebSocket
        |
  [ Web Dashboard ]   ← Browser-based UI
```

---

## Reed Switch Principle

A reed switch is mounted adjacent to each MCB's lever (non-invasively, using a strong magnet glued to the lever):

| MCB State | Lever Position | Magnet Position | Reed Switch | GPIO State | `is_pressed` | Pi Reports |
|-----------|---------------|-----------------|-------------|------------|--------------|------------|
| ON        | Up (closed)   | Near switch     | **Closed**  | LOW (GND)  | `True`       | `"ON"`     |
| TRIPPED   | Down (open)   | Away from switch| **Open**    | HIGH (3.3V)| `False`      | `"TRIPPED"`|

> **Why pull-up?** `gpiozero.Button(pin, pull_up=True)` internally enables the BCM internal pull-up resistor,
> so the pin sits at 3.3 V when the switch is open, and drops to 0 V when closed.  
> This is the safest default — the Pi stays safe even if the reed switch wire is accidentally disconnected.

---

## Raspberry Pi GPIO Pin Mapping

```
Raspberry Pi 4B / 3B+ (40-pin header)

    3.3V  [1]  [2]  5V
    SDA1  [3]  [4]  5V
    SCL1  [5]  [6]  GND  ──── Reed switch common (GND rail)
  GPIO 4  [7]  [8]  TXD0
     GND  [9] [10]  RXD0
  GPIO17 [11] [12]  GPIO18
  GPIO27 [13] [14]  GND
  GPIO22 [15] [16]  GPIO23
    3.3V [17] [18]  GPIO24
  GPIO10 [19] [20]  GND
   GPIO9 [21] [22]  GPIO25
  GPIO11 [23] [24]  GPIO8
     GND [25] [26]  GPIO7
    SDA0 [27] [28]  SCL0
   GPIO5 [29] [30]  GND
   GPIO6 [31] [32]  GPIO12
  GPIO13 [33] [34]  GND
  GPIO19 [35] [36]  GPIO16
  GPIO26 [37] [38]  GPIO20
     GND [39] [40]  GPIO21
```

### Default Breaker-to-GPIO Assignments

| Breaker | Label | BCM GPIO | Physical Pin | Circuit Description |
|---------|-------|----------|--------------|---------------------|
| B1      | MCB 1 | GPIO 17  | Pin 11       | Air Conditioner     |
| B2      | MCB 2 | GPIO 27  | Pin 13       | Lighting Main       |
| B3      | MCB 3 | GPIO 22  | Pin 15       | Power Sockets       |
| B4      | MCB 4 | GPIO 23  | Pin 16       | Mini-Fridge / TV    |

> Assignments are configured in `raspberry_pi/.env` under `BREAKER_PINS`.  
> Example: `BREAKER_PINS=B1:17,B2:27,B3:22,B4:23`

---

## Wiring Schematic

```
Raspberry Pi GPIO17 (Pin 11) ──── Reed Switch B1 (terminal A)
                                      |
                                   Reed Switch B1 (terminal B)
                                      |
Raspberry Pi GND (Pin 6)  ────────────┘

(Repeat for GPIO27 → B2, GPIO22 → B3, GPIO23 → B4)

Each reed switch is physically clamped/taped next to its MCB lever.
A small permanent magnet (neodymium, ~10×5mm) is attached to the MCB handle.
```

### Wiring Materials Required (per room)

| Item | Quantity | Notes |
|------|----------|-------|
| NO (Normally Open) Reed Switch | 4× | Model: MKA10110 or similar, rated ≥50V/0.5A |
| Neodymium magnet (10×5×3mm) | 4× | Attach to MCB lever with cable ties or adhesive |
| 2-conductor 26 AWG wire | ~2m | From Pi GPIO header to reed switches |
| Raspberry Pi 4 (or 3B+) | 1× | With GPIO header accessible |
| Micro SD card (16GB+) | 1× | Raspbian OS + FuseGuard software |
| 5V/3A USB-C power supply | 1× | Stable power is essential |
| DIN-rail or enclosure mount | 1× | Mount Pi inside or beside the fuse box cabinet |

---

## Safety Notes

> **IMPORTANT — Read before installation**

1. **Never touch live conductors.** The reed switches are mounted externally on the MCB lever — no contact with live wires.
2. **Only a qualified electrician** should open the distribution board panel.
3. The Raspberry Pi and all wiring must be **isolated from mains voltage**. The MCB is 240V AC — the Pi GPIO is 3.3V DC.
4. Use **separate cable conduit** for reed switch wiring; do not bundle with mains cables.
5. Ensure the Pi's 5V power supply is **UPS-backed** where possible for 24/7 monitoring reliability.
6. Label all wiring at both ends with the breaker ID (B1, B2, …).
7. After wiring, run `python main.py` in mock mode (`MOCK_GPIO=true`) first to verify software before going live.

---

## Heartbeat & Connectivity

```
[ Raspberry Pi ]
      |
      | Wi-Fi (hotel network) or wired LAN
      |
[ HiveMQ Cloud MQTT Broker ]  port 8883 (TLS)
      |
[ Flask Backend — mqtt_listener.py ]
      |
      ├─ fuseguard/rooms/{room_id}/breakers   → reed switch states
      └─ fuseguard/rooms/{room_id}/heartbeat  → Pi alive signal (every 30s)
```

If a Pi stops sending heartbeats for longer than `heartbeat_timeout_seconds` (default: 60s),  
the backend creates a **"Room Node Offline"** warning alert on the dashboard.  
When the Pi reconnects and resumes heartbeats, the alert is automatically resolved.

---

## Mock Mode (Development Without Hardware)

Set `MOCK_GPIO=true` in `raspberry_pi/.env` to run without a real Pi:

```
MOCK_GPIO=true
```

The `GPIOMonitor` will use `MockButtonFactory` — it simulates random breaker trips for testing.
All MQTT publishing and heartbeat logic remains active, making it suitable for end-to-end testing.
