
#include <Arduino.h>
#include <WiFi.h>

// Wi-Fi access point
const char* ssid = "AdaptDrive";
const char* password = "adaptdrive123";

IPAddress localIP(192, 168, 4, 1);
IPAddress gateway(192, 168, 4, 1);
IPAddress subnet(255, 255, 255, 0);

WiFiServer server(5000);
WiFiClient client;

// L9110S motor connections
const int A1A = 25;
const int A1B = 26;
const int B1A = 27;
const int B1B = 32;

// Motor settings
const int PWM_MAX = 255;
const unsigned long COMMAND_TIMEOUT = 300;

// Command reception
char commandBuffer[100];
int bufferIndex = 0;

unsigned long lastCommandTime = 0;
bool timeoutReported = false;

int previousStationCount = -1;


// Stop one motor
void stopMotor(int pin1, int pin2) {
    analogWrite(pin1, 0);
    analogWrite(pin2, 0);
}


// Control one motor
void runMotor(int pin1, int pin2, float speed) {
    speed = constrain(speed, -1.0f, 1.0f);

    int pwm = (int)(abs(speed) * PWM_MAX);

    if (speed > 0) {
        analogWrite(pin1, pwm);
        analogWrite(pin2, 0);
    }
    else if (speed < 0) {
        analogWrite(pin1, 0);
        analogWrite(pin2, pwm);
    }
    else {
        stopMotor(pin1, pin2);
    }
}


// Stop both motors
void stopMotors() {
    stopMotor(A1A, A1B);
    stopMotor(B1A, B1B);
}


// Process a received command
void processCommand(char* command) {

    if (strcmp(command, "STOP") == 0) {
        stopMotors();
        lastCommandTime = millis();
        timeoutReported = false;
        return;
    }

    float steering;
    float speed;

    if (sscanf(command, "STEER %f SPEED %f",
               &steering, &speed) == 2) {

        if (!isfinite(steering) || !isfinite(speed)) {
            stopMotors();
            return;
        }

        steering = constrain(steering, -1.0f, 1.0f);
        speed = constrain(speed, -1.0f, 1.0f);

        // Differential drive mixing
        float leftSpeed = constrain(
            speed + steering, -1.0f, 1.0f
        );

        float rightSpeed = constrain(
            speed - steering, -1.0f, 1.0f
        );

        runMotor(A1A, A1B, leftSpeed);
        runMotor(B1A, B1B, rightSpeed);

        lastCommandTime = millis();
        timeoutReported = false;
    }
}


// Start a new laptop connection
void acceptClient() {
    WiFiClient newClient = server.available();

    if (newClient) {
        if (client) {
            client.stop();
        }

        client = newClient;
        client.setNoDelay(true);

        bufferIndex = 0;
        lastCommandTime = millis();
        timeoutReported = false;

        stopMotors();

        Serial.println("Laptop connected!");
        Serial.print("Client IP: ");
        Serial.println(client.remoteIP());
    }
}


// Read commands from the laptop
void readClient() {

    while (client && client.connected() && client.available()) {

        char incoming = client.read();

        if (incoming == '\n') {
            commandBuffer[bufferIndex] = '\0';

            if (bufferIndex > 0) {
                processCommand(commandBuffer);
            }

            bufferIndex = 0;
        }
        else if (incoming != '\r') {

            if (bufferIndex < sizeof(commandBuffer) - 1) {
                commandBuffer[bufferIndex++] = incoming;
            }
            else {
                bufferIndex = 0;
                stopMotors();
            }
        }
    }
}


// Setup
void setup() {
    Serial.begin(115200);
    delay(1000);

    // Configure motor pins
    pinMode(A1A, OUTPUT);
    pinMode(A1B, OUTPUT);
    pinMode(B1A, OUTPUT);
    pinMode(B1B, OUTPUT);

    stopMotors();

    // Configure Wi-Fi access point
    WiFi.mode(WIFI_AP);
    WiFi.setSleep(false);

    WiFi.softAPConfig(localIP, gateway, subnet);

    bool accessPointStarted = WiFi.softAP(ssid, password);

    if (!accessPointStarted) {
        Serial.println("ERROR: Wi-Fi access point failed!");
        return;
    }

    Serial.println();
    Serial.println("AdaptDrive ESP32 online!");

    Serial.print("IP address: ");
    Serial.println(WiFi.softAPIP());

    // Start TCP server
    server.begin();

    Serial.println("TCP server started on port 5000.");
    Serial.println("Waiting for laptop connection...");
}


// Main loop
void loop() {

    // Report Wi-Fi connections
    int stationCount = WiFi.softAPgetStationNum();

    if (stationCount != previousStationCount) {
        previousStationCount = stationCount;

        Serial.print("Wi-Fi devices connected: ");
        Serial.println(stationCount);
    }

    // Accept laptop connection
    if (!client || !client.connected()) {
        if (client) {
            client.stop();
            stopMotors();
            Serial.println("Laptop disconnected. Motors stopped.");
        }

        acceptClient();
    }

    // Receive and process commands
    if (client && client.connected()) {
        readClient();

        // Communication failsafe
        if (millis() - lastCommandTime > COMMAND_TIMEOUT) {
            stopMotors();

            if (!timeoutReported) {
                Serial.println("Command timeout. Motors stopped.");
                timeoutReported = true;
            }
        }
    }

    delay(1);
}
