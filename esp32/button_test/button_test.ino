// FuseGuard — Button & LED Diagnostic
// Flashes each LED once on startup to confirm they work.
// Then monitors all 6 buttons and prints to Serial when pressed/released.
// No WiFi, no MQTT — standalone hardware test only.

const int NUM_CIRCUITS       = 6;
const int LED_PINS[]         = { 4,    5,    18,   19,   21,   22   };
const int BTN_PINS[]         = { 14,   27,   26,   25,   33,   32   };
const char* LABELS[]         = { "B1", "B2", "B3", "B4", "B5", "B6" };

bool lastState[NUM_CIRCUITS];

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("\n=== FuseGuard Button & LED Diagnostic ===");
  Serial.println("Each LED will flash once. Then press any button to test.\n");

  for (int i = 0; i < NUM_CIRCUITS; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    pinMode(BTN_PINS[i], INPUT_PULLUP);
    lastState[i] = HIGH;  // unpressed = HIGH (pullup)
  }

  // Flash each LED individually so you can confirm which ones work
  for (int i = 0; i < NUM_CIRCUITS; i++) {
    Serial.printf("  Testing LED %s (GPIO %d)...\n", LABELS[i], LED_PINS[i]);
    digitalWrite(LED_PINS[i], HIGH);
    delay(400);
    digitalWrite(LED_PINS[i], LOW);
    delay(200);
  }

  // Leave all LEDs on — normal = HIGH
  for (int i = 0; i < NUM_CIRCUITS; i++)
    digitalWrite(LED_PINS[i], HIGH);

  Serial.println("\nAll LEDs should now be ON.");
  Serial.println("Press each button one at a time:\n");
  Serial.println("  Circuit  GPIO-Btn  GPIO-LED  Status");
  Serial.println("  -------  --------  --------  ------");
  for (int i = 0; i < NUM_CIRCUITS; i++)
    Serial.printf("  %-7s  GPIO %-4d  GPIO %-4d  waiting...\n",
                  LABELS[i], BTN_PINS[i], LED_PINS[i]);
  Serial.println();
}

void loop() {
  for (int i = 0; i < NUM_CIRCUITS; i++) {
    bool reading = digitalRead(BTN_PINS[i]);

    if (reading != lastState[i]) {
      delay(30);  // simple debounce
      reading = digitalRead(BTN_PINS[i]);
      if (reading == lastState[i]) continue;

      lastState[i] = reading;

      if (reading == LOW) {
        // Button pressed — turn LED off to simulate a trip
        digitalWrite(LED_PINS[i], LOW);
        Serial.printf("[PRESSED]  %s  GPIO %d → LOW  (LED off)\n",
                      LABELS[i], BTN_PINS[i]);
      } else {
        // Button released — turn LED back on
        digitalWrite(LED_PINS[i], HIGH);
        Serial.printf("[RELEASED] %s  GPIO %d → HIGH (LED on)\n",
                      LABELS[i], BTN_PINS[i]);
      }
    }
  }
}
