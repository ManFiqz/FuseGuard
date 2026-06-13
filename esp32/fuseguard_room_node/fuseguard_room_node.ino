// FuseGuard - Room Node v4
// Broker IP and Room ID are configured via the captive portal on first boot —
// the same firmware binary can be flashed on every node without modification.
//
// Topic format:
//   fuseguard/rooms/{roomId}/breakers  → {"B1":"ON","B2":"TRIPPED","B3":"ON","B4":"ON","ts":...}
//   fuseguard/rooms/{roomId}/heartbeat → {"pi_id":"esp32-{roomId}","uptime_s":...,"ts":...}
//
// Circuit mapping: B1=Lights, B2=AC, B3=Outlets, B4=Bathroom

#include <WiFiManager.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Preferences.h>
#include "config.h"

// ── Circuit definitions ───────────────────────────────────────────────────────
const int NUM_CIRCUITS       = 6;
const int LED_PINS[]         = { 4,    5,    18,   19,   21,   22   };
const int BTN_PINS[]         = { 14,   27,   26,   25,   32,   13   };
const char* BREAKER_LABELS[] = { "B1", "B2", "B3", "B4", "B5", "B6" };

// ── Timing constants ──────────────────────────────────────────────────────────
const unsigned long DEBOUNCE_MS   = 50;
const unsigned long HEARTBEAT_MS  = 30000;
const unsigned long CFG_HOLD_MS   = 3000;   // hold BOOT button this long to open portal

// Built-in BOOT button — held low opens config portal without resetting WiFi
const int CFG_BTN_PIN = 0;

// ── State ─────────────────────────────────────────────────────────────────────
bool stableState[NUM_CIRCUITS];
bool lastState[NUM_CIRCUITS];
unsigned long lastChangeTime[NUM_CIRCUITS];
unsigned long lastHeartbeat   = 0;
unsigned long cfgBtnPressedAt = 0;
bool          cfgBtnHeld      = false;

// ── Runtime config (loaded from flash, editable via portal) ──────────────────
char g_broker[40];
char g_roomId[10];

Preferences  prefs;
WiFiClient   wifiClient;
PubSubClient mqtt(wifiClient);

// ── Flash helpers ─────────────────────────────────────────────────────────────
void loadConfig() {
  prefs.begin("fuseguard", true);
  String b = prefs.getString("broker",  MQTT_BROKER_DEFAULT);
  String r = prefs.getString("room_id", ROOM_ID_DEFAULT);
  prefs.end();
  b.toCharArray(g_broker, sizeof(g_broker));
  r.toCharArray(g_roomId, sizeof(g_roomId));
}

void saveConfig(const char* broker, const char* roomId) {
  prefs.begin("fuseguard", false);
  prefs.putString("broker",  broker);
  prefs.putString("room_id", roomId);
  prefs.end();
}

// ── MQTT helpers ──────────────────────────────────────────────────────────────
void connectMQTT() {
  mqtt.setServer(g_broker, MQTT_PORT);
  String clientId = String("fuseguard-room-") + g_roomId;
  Serial.print("Connecting to MQTT...");
  unsigned long start = millis();
  while (!mqtt.connected()) {
    if (millis() - start > 5000) { Serial.println(" timed out."); return; }
    if (mqtt.connect(clientId.c_str())) { Serial.println(" connected."); }
    else { delay(500); Serial.print("."); }
  }
}

void publishBreakers() {
  if (!mqtt.connected()) return;
  char topic[64];
  snprintf(topic, sizeof(topic), "fuseguard/rooms/%s/breakers", g_roomId);

  StaticJsonDocument<192> doc;
  for (int i = 0; i < NUM_CIRCUITS; i++)
    doc[BREAKER_LABELS[i]] = (stableState[i] == HIGH) ? "ON" : "TRIPPED";
  doc["ts"] = millis();

  char payload[192];
  serializeJson(doc, payload);
  mqtt.publish(topic, payload);
  Serial.print("  MQTT breakers → "); Serial.println(payload);
}

void publishHeartbeat() {
  if (!mqtt.connected()) return;
  char topic[64];
  snprintf(topic, sizeof(topic), "fuseguard/rooms/%s/heartbeat", g_roomId);

  StaticJsonDocument<128> doc;
  doc["pi_id"]    = String("esp32-") + g_roomId;
  doc["uptime_s"] = millis() / 1000;
  doc["ts"]       = millis();

  char payload[128];
  serializeJson(doc, payload);
  mqtt.publish(topic, payload);
  Serial.println("  MQTT heartbeat sent.");
}

// ── Setup ─────────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  delay(500);

  pinMode(CFG_BTN_PIN, INPUT_PULLUP);

  for (int i = 0; i < NUM_CIRCUITS; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    pinMode(BTN_PINS[i], INPUT_PULLUP);
    digitalWrite(LED_PINS[i], HIGH);
    stableState[i]    = HIGH;
    lastState[i]      = HIGH;
    lastChangeTime[i] = 0;
  }

  // Load broker IP and room ID saved from previous portal session
  loadConfig();
  Serial.printf("\nSaved config → broker: %s  room: %s\n", g_broker, g_roomId);

  // Custom portal fields, pre-filled with saved values
  WiFiManagerParameter paramBroker("broker", "MQTT Broker IP",       g_broker, 40);
  WiFiManagerParameter paramRoom(  "room",   "Room ID (e.g. 205)",   g_roomId, 10);

  WiFiManager wm;
  wm.addParameter(&paramBroker);
  wm.addParameter(&paramRoom);
  wm.setConfigPortalTimeout(120);

  Serial.println("Starting WiFi...");
  if (!wm.autoConnect("FuseGuard-Setup")) {
    Serial.println("WiFi portal timed out — restarting.");
    ESP.restart();
  }

  // Persist whatever the portal returned (same values if portal wasn't shown)
  saveConfig(paramBroker.getValue(), paramRoom.getValue());
  strncpy(g_broker, paramBroker.getValue(), sizeof(g_broker));
  strncpy(g_roomId, paramRoom.getValue(), sizeof(g_roomId));

  Serial.printf("WiFi OK. IP: %s\n", WiFi.localIP().toString().c_str());
  Serial.printf("Room: %s  Broker: %s:%d\n\n", g_roomId, g_broker, MQTT_PORT);

  connectMQTT();
  publishBreakers();
  publishHeartbeat();

  Serial.println("=== FuseGuard Room Node Ready ===");
  Serial.printf("Room %s — all circuits NORMAL. Press a button to simulate a trip.\n\n", g_roomId);
}

// ── Config portal trigger (hold BOOT button 3 s) ──────────────────────────────
// Uses 50 ms debounce so a single noise glitch does not reset the hold timer.
void checkConfigButton() {
  static bool          rawLast    = HIGH;
  static unsigned long debounceAt = 0;

  bool raw = digitalRead(CFG_BTN_PIN);

  // Track when the raw reading last changed
  if (raw != rawLast) {
    rawLast    = raw;
    debounceAt = millis();
  }

  // Only consider a reading "stable" after 50 ms of no change
  bool stable      = (millis() - debounceAt) >= 50;
  bool pressedNow  = stable && (raw == LOW);
  bool releasedNow = stable && (raw == HIGH);

  if (pressedNow && !cfgBtnHeld) {
    cfgBtnHeld      = true;
    cfgBtnPressedAt = millis();
    Serial.println("[CONFIG] BOOT pressed — hold for 3 s to open portal...");

  } else if (releasedNow && cfgBtnHeld) {
    cfgBtnHeld = false;
    Serial.println("[CONFIG] Released too early.");

  } else if (cfgBtnHeld && (millis() - cfgBtnPressedAt >= CFG_HOLD_MS)) {
    cfgBtnHeld = false;
    Serial.println("[CONFIG] Held 3 s — opening portal. Connect to FuseGuard-Setup.");

    // Flash all LEDs 3 times as visual confirmation
    for (int f = 0; f < 3; f++) {
      for (int i = 0; i < NUM_CIRCUITS; i++) digitalWrite(LED_PINS[i], LOW);
      delay(150);
      for (int i = 0; i < NUM_CIRCUITS; i++) digitalWrite(LED_PINS[i], HIGH);
      delay(150);
    }

    WiFiManagerParameter paramBroker("broker", "MQTT Broker IP",     g_broker, 40);
    WiFiManagerParameter paramRoom(  "room",   "Room ID (e.g. 205)", g_roomId, 10);

    WiFiManager wm;
    wm.addParameter(&paramBroker);
    wm.addParameter(&paramRoom);
    wm.setConfigPortalTimeout(120);
    wm.startConfigPortal("FuseGuard-Setup");

    saveConfig(paramBroker.getValue(), paramRoom.getValue());
    strncpy(g_broker, paramBroker.getValue(), sizeof(g_broker));
    strncpy(g_roomId, paramRoom.getValue(), sizeof(g_roomId));

    Serial.printf("[CONFIG] Saved → room: %s  broker: %s\n", g_roomId, g_broker);
    mqtt.disconnect();
  }
}

// ── Loop ──────────────────────────────────────────────────────────────────────
void loop() {
  checkConfigButton();

  if (WiFi.status() == WL_CONNECTED && !mqtt.connected()) {
    connectMQTT();
    if (mqtt.connected()) publishBreakers();  // re-sync DB on reconnect
  }
  mqtt.loop();

  bool anyChange = false;

  for (int i = 0; i < NUM_CIRCUITS; i++) {
    bool reading = digitalRead(BTN_PINS[i]);

    if (reading != lastState[i]) {
      lastChangeTime[i] = millis();
      lastState[i]      = reading;
    }

    if ((millis() - lastChangeTime[i]) >= DEBOUNCE_MS && reading != stableState[i]) {
      stableState[i] = reading;
      anyChange = true;

      if (stableState[i] == LOW) {
        digitalWrite(LED_PINS[i], LOW);
        Serial.printf("[ALERT] TRIPPED  → %s\n", BREAKER_LABELS[i]);
      } else {
        digitalWrite(LED_PINS[i], HIGH);
        Serial.printf("[OK]    RESTORED → %s\n", BREAKER_LABELS[i]);
      }
    }
  }

  if (anyChange) publishBreakers();

  if (millis() - lastHeartbeat >= HEARTBEAT_MS) {
    lastHeartbeat = millis();
    publishHeartbeat();
  }
}
