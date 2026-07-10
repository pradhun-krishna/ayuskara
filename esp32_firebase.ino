#include <WiFi.h>
#include <FirebaseESP32.h>
#include <DHT.h>
#include <EEPROM.h>

// ------------------- PIN DEFINITIONS -------------------
#define DHT_PIN 4
#define DHT_TYPE DHT11
#define MQ135_PIN 34
#define RELAY1_PIN 5
#define RELAY2_PIN 18
#define RELAY3_PIN 19
#define RELAY4_PIN 21

// ------------------- CREDENTIALS -------------------
#define WIFI_SSID "Paidhuu"
#define WIFI_PASSWORD "66666666"
#define DATABASE_URL "https://ayuskara-default-rtdb.asia-southeast1.firebasedatabase.app/"
#define DATABASE_SECRET "l1Gt06XOfhugbq3YCVbjHJbVMvu2WXIJdAXB7Kld"  // ⚠️ REPLACE WITH YOUR LEGACY FIREBASE SECRET!

// ------------------- EEPROM CONFIG (Storage Days) -------------------
#define EEPROM_SIZE 4
#define EEPROM_DAYS_ADDR 0

// ------------------- OBJECTS & VARIABLES -------------------
DHT dht(DHT_PIN, DHT_TYPE);
FirebaseData fbdo;
FirebaseAuth auth;
FirebaseConfig config;

unsigned long lastReadTime = 0;
unsigned long lastDayIncrementTime = 0;
const unsigned long READ_INTERVAL = 2000;    // Read sensors every 2 seconds
const unsigned long DAY_INTERVAL = 86400000; // Increment storage day every 24h
int storageDays = 0;
bool wifiConnected = false;

// Relay state (Active LOW: HIGH=OFF, LOW=ON)
bool relay1State = HIGH;
bool relay2State = HIGH;
bool relay3State = HIGH;
bool relay4State = HIGH;

// ------------------- FUNCTION PROTOTYPES -------------------
void initEEPROM();
void saveStorageDays(int days);
int loadStorageDays();
void initRelays();
void controlRelaysAutomatically(float humidity);
void sendDataToFirebase(float temp, float hum, int mqRaw, float co2, float h2s, float ammonia, float ethylene);
void receiveCommandsFromFirebase();
float mapFloat(float x, float in_min, float in_max, float out_min, float out_max);

void setup() {
  Serial.begin(115200);
  dht.begin();
  initEEPROM();
  initRelays();

  // Load storage days from EEPROM (persists across power cycles)
  storageDays = loadStorageDays();
  Serial.printf("Loaded Storage Days: %d\n", storageDays);

  // Connect to WiFi
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to WiFi...");
  while (WiFi.status() != WL_CONNECTED) {
    Serial.print(".");
    delay(300);
  }
  wifiConnected = true;
  Serial.println("\nWiFi Connected! IP Address: " + WiFi.localIP().toString());

  // Initialize Firebase
  config.database_url = DATABASE_URL;
  config.signer.tokens.legacy_token = DATABASE_SECRET;
  Firebase.reconnectWiFi(true);
  
  Firebase.begin(&config, &auth);
  Firebase.reconnectWiFi(true);
  Serial.println("Firebase Connected!");

  lastDayIncrementTime = millis();
}

void loop() {
  unsigned long now = millis();

  // ------------------- INCREMENT STORAGE DAY EVERY 24 HOURS -------------------
  if (now - lastDayIncrementTime >= DAY_INTERVAL) {
    storageDays++;
    saveStorageDays(storageDays);
    Serial.printf("Storage Day Incremented! Current Days: %d\n", storageDays);
    lastDayIncrementTime = now;
  }

  // ------------------- READ SENSORS & CONTROL RELAYS -------------------
  if (now - lastReadTime >= READ_INTERVAL) {
    // Read DHT11 Temperature & Humidity
    float temp = dht.readTemperature();
    float hum = dht.readHumidity();

    // Read MQ135 Raw Analog Value
    int mqRaw = analogRead(MQ135_PIN);

    // Only proceed if DHT11 read was successful
    if (!isnan(temp) && !isnan(hum)) {
      // Estimate gas levels from MQ135 raw value (0-4095 for ESP32 ADC)
      float co2 = mapFloat(mqRaw, 0, 4095, 400, 700);      // CO2: 400 (fresh) -> 700 (spoiling)
      float h2s = mapFloat(mqRaw, 0, 4095, 0, 2);          // H2S: 0 -> 2 ppm
      float ammonia = mapFloat(mqRaw, 0, 4095, 0, 6);      // Ammonia: 0 -> 6 ppm
      float ethylene = mapFloat(mqRaw, 0, 4095, 0, 1);     // Ethylene: 0 -> 1 ppm (<0.1 safe, >0.5 spoiling)

      // Automatically control the relay bulbs based on temperature
      controlRelaysAutomatically(temp);

      // Send all sensor data & relay states to Firebase
      sendDataToFirebase(temp, hum, mqRaw, co2, h2s, ammonia, ethylene);

      // Print debug info to Serial Monitor
      Serial.printf("Temp: %.1f°C | Humidity: %.1f%% | MQ135: %d | Ethylene: %.2fppm\n", temp, hum, mqRaw, ethylene);
      Serial.printf("Bulb States: [1:%s, 2:%s, 3:%s, 4:%s]\n",
        relay1State == LOW ? "ON" : "OFF",
        relay2State == LOW ? "ON" : "OFF",
        relay3State == LOW ? "ON" : "OFF",
        relay4State == LOW ? "ON" : "OFF"
      );
    } else {
      Serial.println("Error: Failed to read from DHT11 sensor!");
    }

    lastReadTime = now;
  }

  // ------------------- LISTEN FOR MANUAL RELAY COMMANDS FROM FIREBASE -------------------
  receiveCommandsFromFirebase();
}

// ------------------- HELPER FUNCTION IMPLEMENTATIONS -------------------

void initEEPROM() {
  EEPROM.begin(EEPROM_SIZE);
}

void saveStorageDays(int days) {
  EEPROM.put(EEPROM_DAYS_ADDR, days);
  EEPROM.commit(); // Save changes to flash memory
}

int loadStorageDays() {
  int days = 0;
  EEPROM.get(EEPROM_DAYS_ADDR, days);
  // If days is invalid (e.g., first run), reset to 0
  if (days < 0 || days > 365) {
    days = 0;
    saveStorageDays(days);
    Serial.println("First run: Storage days initialized to 0");
  }
  return days;
}

void initRelays() {
  pinMode(RELAY1_PIN, OUTPUT);
  pinMode(RELAY2_PIN, OUTPUT);
  pinMode(RELAY3_PIN, OUTPUT);
  pinMode(RELAY4_PIN, OUTPUT);
  // Start with all bulbs OFF
  digitalWrite(RELAY1_PIN, HIGH);
  digitalWrite(RELAY2_PIN, HIGH);
  digitalWrite(RELAY3_PIN, HIGH);
  digitalWrite(RELAY4_PIN, HIGH);
}

void controlRelaysAutomatically(float temperature) {
  if (temperature < 30) {
    // Turn ALL 4 bulbs ON to increase temperature
    relay1State = LOW;
    relay2State = LOW;
    relay3State = LOW;
    relay4State = LOW;
  } else if (temperature > 35) {
    // Too hot - turn ALL bulbs OFF
    relay1State = HIGH;
    relay2State = HIGH;
    relay3State = HIGH;
    relay4State = HIGH;
  } else {
    // Temperature is 30-35 degrees - keep 2 bulbs ON for maintenance
    relay1State = LOW;
    relay2State = LOW;
    relay3State = HIGH;
    relay4State = HIGH;
  }
  // Update the physical relay pins
  digitalWrite(RELAY1_PIN, relay1State);
  digitalWrite(RELAY2_PIN, relay2State);
  digitalWrite(RELAY3_PIN, relay3State);
  digitalWrite(RELAY4_PIN, relay4State);
}

void sendDataToFirebase(float temp, float hum, int mqRaw, float co2, float h2s, float ammonia, float ethylene) {
  if (Firebase.ready() && wifiConnected) {
    FirebaseJson json;
    // Add sensor data
    json.set("/sensorData/storageDays", storageDays);
    json.set("/sensorData/temperature", temp);
    json.set("/sensorData/humidity", hum);
    json.set("/sensorData/mq135Raw", mqRaw);
    json.set("/sensorData/co2_ppm", co2);
    json.set("/sensorData/h2s_ppm", h2s);
    json.set("/sensorData/ammonia_ppm", ammonia);
    json.set("/sensorData/ethylene_ppm", ethylene);

    // Add current relay states
    json.set("/relays/bulb1", relay1State == LOW ? "ON" : "OFF");
    json.set("/relays/bulb2", relay2State == LOW ? "ON" : "OFF");
    json.set("/relays/bulb3", relay3State == LOW ? "ON" : "OFF");
    json.set("/relays/bulb4", relay4State == LOW ? "ON" : "OFF");

    // Push to Firebase
    if (!Firebase.setJSON(fbdo, "/onionRack", json)) {
      Serial.printf("Firebase Send Error: %s\n", fbdo.errorReason().c_str());
    }
  }
}

void receiveCommandsFromFirebase() {
  if (Firebase.ready() && wifiConnected) {
    // Check each of the 4 bulb relays for manual commands
    for (int i = 1; i <= 4; i++) {
      String fbPath = "/relays/bulb" + String(i);
      if (Firebase.getString(fbdo, fbPath)) {
        String state = fbdo.stringData();
        bool newRelayState = (state.equalsIgnoreCase("ON")) ? LOW : HIGH;
        // Only update the relay if the state actually changed
        if (i == 1 && newRelayState != relay1State) {
          relay1State = newRelayState;
          digitalWrite(RELAY1_PIN, newRelayState);
          Serial.printf("Manual Command: Bulb 1 turned %s\n", state.c_str());
        }
        if (i == 2 && newRelayState != relay2State) {
          relay2State = newRelayState;
          digitalWrite(RELAY2_PIN, newRelayState);
          Serial.printf("Manual Command: Bulb 2 turned %s\n", state.c_str());
        }
        if (i == 3 && newRelayState != relay3State) {
          relay3State = newRelayState;
          digitalWrite(RELAY3_PIN, newRelayState);
          Serial.printf("Manual Command: Bulb 3 turned %s\n", state.c_str());
        }
        if (i == 4 && newRelayState != relay4State) {
          relay4State = newRelayState;
          digitalWrite(RELAY4_PIN, newRelayState);
          Serial.printf("Manual Command: Bulb 4 turned %s\n", state.c_str());
        }
      }
    }
  }
}

float mapFloat(float x, float in_min, float in_max, float out_min, float out_max) {
  return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min;
}
