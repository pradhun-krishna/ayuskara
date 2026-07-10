#include <DHT.h>

// ------------------- PIN CONFIGURATION (EXACTLY YOUR NEW PINOUT!) -------------------
#define DHTPIN 2          // DHT11 Data Pin (Pin 2)
#define DHTTYPE DHT11     // Sensor Type
#define MQ135_PIN A0      // MQ135 Analog Input (Pin A0)

// 4 Relays for Bulbs (Active LOW: HIGH=OFF, LOW=ON)
#define RELAY_BULB_1 3    // IN1 → Pin 3
#define RELAY_BULB_2 4    // IN2 → Pin 4
#define RELAY_BULB_3 5    // IN3 → Pin 5
#define RELAY_BULB_4 6    // IN4 → Pin 6

// ------------------- OBJECTS & VARIABLES -------------------
DHT dht(DHTPIN, DHTTYPE);
int storageDays = 45;  // You can adjust this or add an RTC later

void setup() {
  Serial.begin(9600);       // For debugging (USB to Computer)
  Serial1.begin(9600);      // For communication with ESP32 (TX1/RX1)
  dht.begin();

  // Set relay pins as OUTPUTS
  pinMode(RELAY_BULB_1, OUTPUT);
  pinMode(RELAY_BULB_2, OUTPUT);
  pinMode(RELAY_BULB_3, OUTPUT);
  pinMode(RELAY_BULB_4, OUTPUT);

  // Turn all bulbs OFF initially
  digitalWrite(RELAY_BULB_1, HIGH);
  digitalWrite(RELAY_BULB_2, HIGH);
  digitalWrite(RELAY_BULB_3, HIGH);
  digitalWrite(RELAY_BULB_4, HIGH);
}

// ------------------- AUTOMATIC BULB CONTROL -------------------
void controlBulbs(float temp, float humidity) {
  // Simple logic: Turn on bulbs if humidity is too high
  // Adjust these thresholds as needed for your onion storage!
  if (humidity > 85) {
    // Turn on all 4 bulbs to evaporate moisture
    digitalWrite(RELAY_BULB_1, LOW);
    digitalWrite(RELAY_BULB_2, LOW);
    digitalWrite(RELAY_BULB_3, LOW);
    digitalWrite(RELAY_BULB_4, LOW);
  } else if (humidity > 75) {
    // Turn on 2 bulbs if humidity is moderate
    digitalWrite(RELAY_BULB_1, LOW);
    digitalWrite(RELAY_BULB_2, LOW);
    digitalWrite(RELAY_BULB_3, HIGH);
    digitalWrite(RELAY_BULB_4, HIGH);
  } else {
    // Good conditions, all bulbs OFF
    digitalWrite(RELAY_BULB_1, HIGH);
    digitalWrite(RELAY_BULB_2, HIGH);
    digitalWrite(RELAY_BULB_3, HIGH);
    digitalWrite(RELAY_BULB_4, HIGH);
  }
}

void loop() {
  // ------------------- READ SENSORS -------------------
  float temperature = dht.readTemperature();
  float humidity = dht.readHumidity();
  int mq135Raw = analogRead(MQ135_PIN);

  // Validate DHT11 readings
  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("ERROR: Failed to read DHT11!");
    delay(2000);
    return;
  }

  // ------------------- CALCULATE GAS VALUES FROM MQ135 -------------------
  // Convert MQ135 raw value (0-1023) to meaningful ppm values
  float co2Ppm = map(mq135Raw, 0, 1023, 400, 700);       // 400 (fresh) to 700 (spoiling)
  float h2sPpm = map(mq135Raw, 0, 1023, 0.0, 2.0);       // 0 to 2 ppm
  float ammoniaPpm = map(mq135Raw, 0, 1023, 0.0, 6.0);   // 0 to 6 ppm

  // ------------------- AUTOMATICALLY CONTROL BULBS -------------------
  controlBulbs(temperature, humidity);

  // ------------------- SEND DATA TO ESP32 (CSV FORMAT) -------------------
  // CSV format: storageDays,temperature,humidity,co2Ppm,h2sPpm,ammoniaPpm
  Serial1.print(storageDays);
  Serial1.print(",");
  Serial1.print(temperature);
  Serial1.print(",");
  Serial1.print(humidity);
  Serial1.print(",");
  Serial1.print(co2Ppm);
  Serial1.print(",");
  Serial1.print(h2sPpm);
  Serial1.print(",");
  Serial1.println(ammoniaPpm);

  // ------------------- PRINT DEBUG INFO TO SERIAL MONITOR -------------------
  Serial.print("STORAGE DAYS: "); Serial.println(storageDays);
  Serial.print("TEMPERATURE: "); Serial.print(temperature); Serial.println("°C");
  Serial.print("HUMIDITY: "); Serial.print(humidity); Serial.println("%");
  Serial.print("CO2: "); Serial.print(co2Ppm); Serial.println(" ppm");
  Serial.print("H2S: "); Serial.print(h2sPpm); Serial.println(" ppm");
  Serial.print("AMMONIA: "); Serial.print(ammoniaPpm); Serial.println(" ppm");
  Serial.print("BULBS: ");
  Serial.print(digitalRead(RELAY_BULB_1) == LOW ? "1-ON " : "1-OFF ");
  Serial.print(digitalRead(RELAY_BULB_2) == LOW ? "2-ON " : "2-OFF ");
  Serial.print(digitalRead(RELAY_BULB_3) == LOW ? "3-ON " : "3-OFF ");
  Serial.println(digitalRead(RELAY_BULB_4) == LOW ? "4-ON" : "4-OFF");
  Serial.println("----------------------------------------");

  // ------------------- LISTEN FOR MANUAL BULB COMMANDS FROM ESP32 -------------------
  if (Serial1.available() > 0) {
    String cmd = Serial1.readStringUntil('\n');
    cmd.trim();
    // Command format: "BULB,<bulbNumber>,<ON/OFF>" e.g., "BULB,1,ON"
    if (cmd.startsWith("BULB")) {
      int comma1 = cmd.indexOf(',');
      int comma2 = cmd.indexOf(',', comma1 + 1);
      if (comma1 != -1 && comma2 != -1) {
        int bulbNum = cmd.substring(comma1 + 1, comma2).toInt();
        String stateStr = cmd.substring(comma2 + 1);

        int pin = -1;
        if (bulbNum == 1) pin = RELAY_BULB_1;
        else if (bulbNum == 2) pin = RELAY_BULB_2;
        else if (bulbNum == 3) pin = RELAY_BULB_3;
        else if (bulbNum == 4) pin = RELAY_BULB_4;

        if (pin != -1) {
          if (stateStr.equalsIgnoreCase("ON")) {
            digitalWrite(pin, LOW);
          } else {
            digitalWrite(pin, HIGH);
          }
          Serial.print("Manual command: Bulb "); Serial.print(bulbNum); Serial.print(" -> "); Serial.println(stateStr);
        }
      }
    }
  }

  delay(2000);  // Read every 2 seconds
}
