// FuseGuard ESP32 — Default configuration
// These values are used only on the very first boot (before the captive portal
// has been used). After that, values are saved to flash and these are ignored.
// To reconfigure a device, hold the reset button for 3 s during boot (not yet wired)
// or erase flash and reflash.

#define MQTT_BROKER_DEFAULT  "192.168.0.246"   // your PC / server local IP
#define MQTT_PORT            1883
#define ROOM_ID_DEFAULT      "101"
