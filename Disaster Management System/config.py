"""
=============================================================================
 IoT Smart Disaster Management System - Configuration
=============================================================================
 This module contains all configuration settings for the disaster management
 system, including sensor parameters, disaster thresholds, and cloud settings.
=============================================================================
"""

# ─────────────────────────────────────────────────────────────────────────────
# Google Cloud / Firebase Configuration
# ─────────────────────────────────────────────────────────────────────────────
# Set USE_CLOUD to True and provide the path to your Firebase service account
# key JSON file to enable real Firestore storage. When False, the system uses
# an in-memory store (perfect for lab demonstrations without cloud setup).

USE_CLOUD = False # Set to True to use real Google Cloud Firestore
SERVICE_ACCOUNT_KEY_PATH = "serviceAccountKey.json" # Path to Firebase credentials
FIRESTORE_PROJECT_ID = "your-project-id" # Your Google Cloud project ID

# ─────────────────────────────────────────────────────────────────────────────
# Sensor Simulation Settings
# ─────────────────────────────────────────────────────────────────────────────
# Each sensor generates data every DATA_INTERVAL seconds.
# The ranges define the min/max values for realistic random data generation.

DATA_INTERVAL = 2 # seconds between each sensor reading

SENSOR_RANGES = {
 "temperature": {"min": 20.0, "max": 85.0, "unit": "°C"},  # Normal: 20-45°C
 "smoke":  {"min": 50, "max": 500, "unit": "ppm"},  # Normal: 50-200 ppm
 "water_level": {"min": 10.0, "max": 100.0, "unit": "%"},  # Normal: 10-60%
 "vibration": {"min": 0.5, "max": 9.5, "unit": "Richter"}, # Normal: 0.5-5.0
}

# ─────────────────────────────────────────────────────────────────────────────
# Disaster Detection Thresholds
# ─────────────────────────────────────────────────────────────────────────────
# When a sensor reading exceeds these values, a disaster alert is triggered.

DISASTER_THRESHOLDS = {
 "temperature": {"value": 60.0, "alert_type": " FIRE ALERT",  "message": "High temperature detected! Possible fire."},
 "smoke":  {"value": 300, "alert_type": " GAS LEAK ALERT", "message": "Dangerous smoke/gas levels detected!"},
 "water_level": {"value": 80.0, "alert_type": " FLOOD WARNING",  "message": "Water level critically high! Flood risk."},
 "vibration": {"value": 7.0, "alert_type": " EARTHQUAKE ALERT", "message": "Strong vibrations detected! Possible earthquake."},
}

# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Settings
# ─────────────────────────────────────────────────────────────────────────────

DASHBOARD_HOST = "0.0.0.0"
DASHBOARD_PORT = 5000
MAX_DATA_POINTS = 50 # Maximum number of data points to show on charts
