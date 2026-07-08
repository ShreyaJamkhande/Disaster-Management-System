# Disaster-Management-System
A Python-based simulation of an IoT disaster management system for Cloud Computing laboratory demonstrations. The system simulates IoT sensors, processes data through disaster detection rules, stores results in Google Cloud Firestore, and visualizes everything on a real-time web dashboard — all without physical hardware.


# IoT Smart Disaster Management System

A Python-based simulation of an IoT disaster management system for Cloud Computing laboratory demonstrations. The system simulates IoT sensors, processes data through disaster detection rules, stores results in Google Cloud Firestore, and visualizes everything on a real-time web dashboard — **all without physical hardware**.

---

## System Architecture

```
┌───────────────────┐  ┌───────────────────┐  ┌──────────────────┐
│ Simulated IoT │  │ Python IoT  │  │ Google Cloud │
│ Sensors   │────│ Simulator   │────│ Platform  │
│ (Temp, Smoke, │  │ (Data Processing │  │ (Firestore DB) │
│ Water, Vibration)│  │ & Alert Rules) │  │     │
└───────────────────┘  └───────────────────┘  └────────┬─────────┘
                │
       ┌───────────────────┐  ┌─────────────────┐
       │ Disaster Alerts │────│ Dashboard  │
       │ (Console + Web) │  │ (Flask+Chart.js)│
       └───────────────────┘  └──────────────────┘
```

**Data Flow:** `Simulated Sensors → Python IoT Simulator → Google Cloud Platform → Cloud Database → Dashboard Visualization → Disaster Alerts`

---

## Project Structure

```
cc project/
├── main.py     # Entry point - orchestrates all modules
├── config.py     # Configuration (thresholds, cloud settings)
├── requirements.txt   # Python dependencies
├── README.md     # This file
│
├── sensors/     # Module 1: Sensor Simulation
│ ├── __init__.py
│ └── simulator.py   # Simulated IoT sensors (Temp, Smoke, Water, Vibration)
│
├── processing/    # Module 2: Data Processing
│ ├── __init__.py
│ └── detector.py   # Disaster detection rules & alert generation
│
├── cloud/      # Module 3: Google Cloud Communication
│ ├── __init__.py
│ └── firestore_client.py # Firestore integration + local fallback
│
├── cloud_function/   # Sample Google Cloud Function
│ └── main.py    # HTTP-triggered function for sensor data processing
│
└── dashboard/     # Module 4: Monitoring Dashboard
 ├── __init__.py
 ├── app.py     # Flask web application with REST API
 └── templates/
  └── dashboard.html  # Real-time charts (Chart.js) with dark theme
```

---

## How to Run

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Quick Start (Local Mode — No Cloud Setup Required)

```bash
# 1. Navigate to the project directory
cd "cc project"

# 2. Install dependencies
pip install flask

# 3. Run the system
python main.py

# 4. Open your browser
# Visit: http://localhost:5000
```

The system will start generating sensor data every 2 seconds and display it on the dashboard.

### Cloud Mode (With Google Cloud Firestore)

```bash
# 1. Install all dependencies
pip install -r requirements.txt

# 2. Set up Firebase:
# a. Go to https://console.firebase.google.com
# b. Create a project → Go to Project Settings → Service Accounts
# c. Click "Generate New Private Key" → Save as serviceAccountKey.json

# 3. Edit config.py:
# - Set USE_CLOUD = True
# - Set FIRESTORE_PROJECT_ID = "your-project-id"

# 4. Run the system
python main.py
```

---

## Disaster Detection Rules

| Sensor | Threshold | Alert Type | Description |
|--------|-----------|------------|-------------|
| Temperature | > 60°C | Fire Alert | High temperature indicating possible fire |
| Smoke/Gas | > 300 PPM | Gas Leak Alert | Dangerous smoke or gas concentration |
| Water Level | > 80% | Flood Warning | Critically high water level |
| Vibration | > 7.0 Richter | Earthquake Alert | Strong seismic activity detected |

---

## Module Descriptions

### Module 1: Sensor Simulation (`sensors/simulator.py`)
Simulates four IoT sensors using Python's `random` module. Uses a random-walk algorithm for realistic data variation with occasional spikes to trigger disaster alerts. Each sensor generates readings every 2 seconds with timestamps.

### Module 2: Data Processing (`processing/detector.py`)
Implements disaster detection logic by comparing sensor values against configurable thresholds. Calculates alert severity (HIGH, CRITICAL, EXTREME) based on how much the value exceeds the threshold. In production, this logic would run as a Google Cloud Function.

### Module 3: Cloud Communication (`cloud/firestore_client.py`)
Handles data storage with two modes:
- **Cloud Mode**: Stores in Google Cloud Firestore using Firebase Admin SDK
- **Local Mode**: Uses in-memory Python dictionaries (default for demos)

### Module 4: Dashboard (`dashboard/`)
Flask-based web dashboard with:
- Four real-time Chart.js line charts (one per sensor)
- Live sensor value cards
- Disaster alerts panel with severity indicators
- Architecture flow visualization
- Auto-refresh every 2 seconds

### Cloud Function (`cloud_function/main.py`)
Sample Google Cloud Function showing how sensor data would be processed in production. Includes both HTTP-trigger and Firestore-trigger variants with deployment instructions.

---

## Google Cloud Services Used

| Service | Purpose | In This Project |
|---------|---------|-----------------|
| **Cloud Firestore** | NoSQL database for sensor data and alerts | Stores readings & alerts (or local fallback) |
| **Cloud Functions** | Serverless compute for data processing | Sample function provided (`cloud_function/main.py`) |
| **Firebase Admin SDK** | Server-side Firebase access | Used in `cloud/firestore_client.py` |
| **Dashboard (Looker Studio alternative)** | Data visualization | Flask + Chart.js web dashboard |

---

## Dashboard Features

- **Real-time Charts**: Four live-updating graphs for each sensor type
- **Threshold Lines**: Visual reference showing danger thresholds on each chart
- **Status Badges**: NORMAL/ALERT indicators on each chart
- **Live Values**: Current sensor readings displayed as stat cards
- **Alerts Panel**: Scrollable list of recent disaster alerts with severity
- **Architecture Flow**: Visual representation of the system pipeline
- **Dark Theme**: Modern, professional dark UI design
- **Responsive**: Works on desktop, tablet, and mobile screens

---

## Notes for Lab Demonstration

1. **No hardware required** — everything is simulated in Python
2. **No cloud account required** for basic demo — uses local storage by default
3. **Sensor spikes are automatic** — the simulator triggers alerts periodically (~10% chance per reading)
4. **All data has timestamps** — stored with ISO 8601 format
5. **Code is fully commented** — explains how each component maps to real IoT concepts
6. **Modular design** — each module can be discussed independently

---

*Cloud Computing Laboratory Mini-Project 2026*
