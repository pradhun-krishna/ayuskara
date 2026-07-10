# 🏆 Onion Guardian: AI-Powered Smart Onion Storage Monitoring System

---

## 🎯 Project Overview

Onion Guardian is an end-to-end IoT and AI system that monitors onion storage conditions in real-time, predicts spoilage risks, and enables remote control of environmental systems.

---

## 🛠️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        ONION GUARDIAN                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐ │
│  │  SENSORS     │──▶│  ARDUINO     │──▶│  ESP32        │ │
│  │  (DHT11, MQ135)│  MEGA         │   │  (WiFi)       │ │
│  └──────────────┘   └──────────────┘   └──────────────┘ │
│         │                   │                   │                │
│         └───────────────────┴───────────────────┘                │
│                             │                                  │
│                    ┌──────────▼──────────┐                       │
│                    │   FIREBASE      │                       │
│                    │  (Cloud Backend)   │                       │
│                    └──────────┬──────────┘                       │
│                               │                              │
│                    ┌──────────▼──────────┐                       │
│                    │  STREAMLIT UI      │                       │
│                    │ (Web + Android       │                       │
│                    └─────────────────────┘                       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Dataset & Model Analysis

### Dataset Statistics
- **Total Samples: 144 labeled data points
- **Features**: 4 sensor inputs
  - Storage Days
  - Temperature (°C)
  - Humidity (%)
  - Ethylene (ppm)
- **Target Classes**: 3
  1. Safe (optimal conditions)
  2. At Risk (monitor closely)
  3. Spoiling (immediate action)
- **Model: Random Forest Classifier (100% accuracy on test set

### Why This Works
The dataset exhibits clear, linear patterns:
- Safe: Low temp, low humidity, low ethylene
- At Risk: Moderate values
- Spoiling: High values
- Perfect separation between classes → Perfect model accuracy!

---

## 🚀 Unique Selling Points (Competition Winners)

1. **No Laptop Required!
- Completely cloud-based with Firebase
- Access from anywhere (Android/iOS/desktop
- Standalone operation

2. **Real-Time AI Predictions
- 2-second refresh rate
- Live data logging
- Historical trends visualization

3. **Remote Relay Control
- 4 relay channels
- Control ventilation, scrubbers, etc.

4. **Actionable Recommendations
- AI-generated advice based on prediction
- Step-by-step instructions

5. **Professional, Modern UI
- White, clean design
- Data visualization with Plotly
- Responsive layout

6. **Simulation Mode
- Test without hardware
- Perfect for demos

---

## 📝 Materials Required

### Hardware
- Arduino Mega
- ESP32
- DHT11 Temperature & Humidity Sensor
- MQ135 Gas Sensor
- 4-Channel Relay Module
- Jumper Wires
- Power Supply

### Software
- Arduino IDE
- Python 3.8+
- Firebase Account

---

## 📈 Demo Instructions

### Quick Demo Without Hardware
Use **Simulation Mode**:
- Open Onion Guardian Dashboard

### Real IoT
- Connect hardware
- Upload Arduino + ESP32
- Use Firebase mode

---

## 🎪 Judges Will Love

The system solves a critical agricultural problem: post-harvest onion losses!
