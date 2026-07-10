# 🔌 Onion Guardian - Hardware Pinout Diagram (EXACT MATCH!)

## Full Connection Guide (EXACTLY YOUR PINOUT!)

---

## Arduino Mega Pinout (EXACT!)
```
ARDUINO MEGA 2560 (Sensor Hub)
═══════════════════════════════════════

┌─────────────────────────────────────────────────────────┐
│  ┌───────┐         ┌──────────┐        ┌──────────┐     │
│  │ DHT11 │         │ MQ135 │        │4-Channel│     │
│  │SENSOR │         │ SENSOR │        │ RELAY  │     │
│  └───┬───┘         └────┬───┘        │ MODULE │     │
│      │                    │            └────────┬─────────┘     │
│      │                    │             │              │
│    PIN2  ───────────────┼─────────────┼──────────→ A0       │
│                     │             │
│      │                    │        ┌─┴──┐          │
│      │                    │        │  BULBS │          │
│      │                    │        │ 1-4 │          │
│      │                    │        └─┬──┘          │
│      │                    │          │             │
│      │                    │      PINS 3-6        │
│      │                    │          │             │
│      └────────────────────┴──────────┴─────────────┘     │
│                                                       │
│  ┌──────────────────────────────────────────────┐     │
│  │  SERIAL1 CONNECTIONS TO ESP32 (OPTIONAL)   │     │
│  ├──────────────────────────────────────────────┤     │
│  │  ARDUINO TX1 (PIN 18) ────────→ ESP32 RX  │     │
│  │  ARDUINO RX1 (PIN 19) ←─────── ESP32 TX  │     │
│  └──────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────┘
```

---

## Detailed Pin Table (EXACTLY YOUR PINOUT!)

### Arduino Mega Pin Assignments
| Arduino Pin | Purpose | Connects To |
|--------------|---------|------------|
| **Pin 2** (D2) | DHT11 Data | DHT11 Data Pin |
| **Pin A0** | MQ135 Analog Out | MQ135 AO Pin |
| **Pin 3** (D3) | Bulb 1 Relay IN1 | Relay IN1 |
| **Pin 4** (D4) | Bulb 2 Relay IN2 | Relay IN2 |
| **Pin 5** (D5) | Bulb 3 Relay IN3 | Relay IN3 |
| **Pin 6** (D6) | Bulb 4 Relay IN4 | Relay IN4 |
| Pin 18 | TX1 → ESP32 RX (optional) | ESP32 GPIO16 |
| Pin 19 | RX1 ← ESP32 TX (optional) | ESP32 GPIO17 |
| GND | Ground | All GND Pins (DHT11, MQ135, Relay External GND, Arduino GND) |
| 5V | Power | DHT11 VCC, MQ135 VCC |
| **External 5V** | Relay Coil Power | Relay JD-VCC and Relay VCC (remove JD-VCC jumper!) |

### ESP32 Pin Assignments (Optional for Cloud)
| ESP32 Pin | Purpose | Connects To |
|-----------|---------|------------|
| GPIO16 | RX2 ← Arduino TX1 | Arduino Pin 18 |
| GPIO17 | TX2 → Arduino RX1 | Arduino Pin 19 |
| GND | Ground | Arduino GND |
| 3.3V or 5V | Power | ESP32 Power |

---

## Power Requirements (EXACTLY YOUR SETUP!)
- **Arduino Mega**: USB Power or 9-12V DC Adapter
- **DHT11**: 5V (Arduino 5V)
- **MQ135**: 5V (Arduino 5V)
- **Relay Module**: Remove JD-VCC jumper!
  - JD-VCC → External 5V
  - Relay VCC → External 5V
  - Relay GND → External GND
- **Bulbs**: 220V AC (connect to Relay COM and NO pins!)
