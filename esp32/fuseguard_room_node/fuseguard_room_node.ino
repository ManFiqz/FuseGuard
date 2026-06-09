// FuseGuard - Room Node v3
// Topic format matches backend MQTTListener:
//   fuseguard/rooms/{ROOM_ID}/breakers  → {"B1":"ON","B2":"TRIPPED","B3":"ON","B4":"ON","ts":...}
//   fuseguard/rooms/{ROOM_ID}/heartbeat → {"pi_id":"esp32-101","uptime_s":...,"ts":...}
//
// Circuit mapping: B1=Lights, B2=AC, B3=Outlets, B4=Bathroom

#include <WiFiManager.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include "config.h"

// ── Circuit definitions ───────────────────────────────────────────────────────
const int NUM_CIRCUITS      = 4;
const int LED_PINS[]        = { 5,    18,   19,        22 };
const int BTN_PINS[]        = { 27,   26,   25,        33 };
const char* BREAKER_LABELS[] = { "B1", "B2", "B3",     "B4" };

// ── State ─────────────────────────────────────────────────────────────────────
const unsigned long DEBOUNCE_MS  = 50;
const unsigned long HEARTBEAT_MS = 30000;

bool lastState[NUM_CIRCUITS];
bool stableState[NUM_CIRCUITS];
unsigned long lastChangeTime[NUM_CIRCUITS];
unsigned long lastHeartbeat = 0;

WiFiClient   wifiClient;
PubSubClient mqtt(wifiClient);

// ── MQTT helpers ──────────────────────────────────────────────────────────────
void connectMQTT() {
  mqtt.setServer(MQTT_BROKER, MQTT_PORT);
  String clientId = "fuseguard-room-" + String(ROOM_ID);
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
  snprintf(topic, sizeof(topic), "fuseguard/rooms/%s/breakers", ROOM_ID);

  StaticJsonDocument<192> doc;
  for (int i = 0; i < NUM_CIRCUITS; i++) {
    doc[BREAKER_LABELS[i]] = (stableState[i] == HIGH) ? "ON" : "TRIPPED";
  }
  doc["ts"] = millis();

  char payload[192];
  serializeJson(doc, payload);
  mqtt.publish(topic, payload);
  Serial.print("  MQTT breakers → "); Serial.println(payload);
}

void publishHeartbeat() {
  if (!mqtt.connected()) return;

  char topic[64];
  snprintf(topic, sizeof(topic), "fuseguard/rooms/%s/heartbeat", ROOM_ID);

  StaticJsonDocument<128> doc;
  doc["pi_id"]    = "esp32-" + String(ROOM_ID);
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

  for (int i = 0; i < NUM_CIRCUITS; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    pinMode(BTN_PINS[i], INPUT_PULLUP);
    digitalWrite(LED_PINS[i], HIGH);
    stableState[i]    = HIGH;
    lastState[i]      = HIGH;
    lastChangeTime[i] = 0;
  }

  WiFiManager wm;
  wm.setConfigPortalTimeout(120);
  Serial.println("\nStarting WiFi...");
  if (!wm.autoConnect("FuseGuard-Setup")) {
    Serial.println("WiFi portal timed out — restarting.");
    ESP.restart();
  }
  Serial.print("WiFi connected. IP: "); Serial.println(WiFi.localIP());

  connectMQTT();
  publishBreakers();   // send initial state on boot
  publishHeartbeat();

  Serial.println("\n=== FuseGuard Room Node Ready ===");
  Serial.println("All circuits NORMAL. Press a button to simulate a breaker trip.\n");
}

// ── Loop ──────────────────────────────────────────────────────────────────────
void loop() {
  if (WiFi.status() == WL_CONNECTED && !mqtt.connected()) {
    connectMQTT();
    if (mqtt.connected()) publishBreakers();  // sync DB when backend restarts
  }
  mqtt.loop();

  bool anyChange = false;

  for (int i = 0; i < NUM_CIRCUITS; i++) {
    bool reading = digitalRead(BTN_PINS[i]);

    if (reading != lastState[i]) {
      lastChangeTime[i] = millis();
      lastState[i] = reading;
    }

    if ((millis() - lastChangeTime[i]) >= DEBOUNCE_MS && reading != stableState[i]) {
      stableState[i] = reading;
      anyChange = true;

      if (stableState[i] == LOW) {
        digitalWrite(LED_PINS[i], LOW);
        Serial.print("[ALERT] TRIPPED  → "); Serial.println(BREAKER_LABELS[i]);
      } else {
        digitalWrite(LED_PINS[i], HIGH);
        Serial.print("[OK]    RESTORED → "); Serial.println(BREAKER_LABELS[i]);
      }
    }
  }

  if (anyChange) publishBreakers();

  // Heartbeat every 30 seconds
  if (millis() - lastHeartbeat >= HEARTBEAT_MS) {
    lastHeartbeat = millis();
    publishHeartbeat();
  }
}
