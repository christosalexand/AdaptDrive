#include <Arduino.h>
#include "esp_system.h"

void setup() {
    Serial.begin(115200);
    delay(1000);

    Serial.println();
    Serial.println("=== ADAPTDRIVE BOOT TEST ===");
    Serial.print("Reset reason: ");
    Serial.println((int)esp_reset_reason());
    Serial.println("BOOT OK");
}

void loop() {
    Serial.println("Still running...");
    delay(2000);
}