"""
=============================================================================
 Google Cloud Function - IoT Sensor Data Processor
=============================================================================
 This is a SAMPLE Google Cloud Function that demonstrates how sensor data
 would be processed in a production IoT system on Google Cloud Platform.
 
 DEPLOYMENT INSTRUCTIONS:
 1. Install Google Cloud SDK (gcloud CLI)
 2. Run: gcloud functions deploy process_sensor_data \
   --runtime python311 \
   --trigger-http \
   --allow-unauthenticated
 3. The function URL will be provided after deployment
 
 HOW IT WORKS IN PRODUCTION:
 ┌──────────────┐ HTTP POST ┌──────────────────┐ Write ┌───────────┐
 │ IoT Device │ ──────────── │ Cloud Function │ ──────── │ Firestore │
 │ (ESP32)  │    │ (This file)  │   │ Database │
 └──────────────┘    └──────────────────┘   └───────────┘
 
 The IoT device sends an HTTP POST request with sensor data as JSON.
 The Cloud Function validates the data, checks for disaster conditions,
 and stores both the reading and any alerts in Firestore.
=============================================================================
"""

import json
from datetime import datetime

# NOTE: In actual deployment, uncomment the following imports:
# from google.cloud import firestore
# db = firestore.Client()


# ── Disaster Detection Thresholds ──
THRESHOLDS = {
 "temperature": {"value": 60.0, "alert_type": "FIRE_ALERT",  "message": "High temperature detected! Possible fire."},
 "smoke":  {"value": 300, "alert_type": "GAS_LEAK_ALERT", "message": "Dangerous smoke/gas levels detected!"},
 "water_level": {"value": 80.0, "alert_type": "FLOOD_WARNING", "message": "Water level critically high! Flood risk."},
 "vibration": {"value": 7.0, "alert_type": "EARTHQUAKE_ALERT", "message": "Strong vibrations detected! Possible earthquake."},
}


def process_sensor_data(request):
 """
 Google Cloud Function entry point.
 
 This function is triggered by an HTTP POST request from the IoT device
 (or simulator). It processes the sensor data, checks for disaster
 conditions, and stores everything in Firestore.
 
 Expected JSON payload from IoT device:
 {
  "sensor_type": "temperature",
  "value": 72.5,
  "unit": "°C",
  "device_id": "SIM_TEMPERATURE_001",
  "timestamp": "2026-03-12T10:30:00"
 }
 
 Args:
  request: Flask-like request object provided by Cloud Functions
 
 Returns:
  tuple: (response_body, status_code)
 """
 # ── Step 1: Parse the incoming sensor data ──
 try:
  request_json = request.get_json(silent=True)
  if not request_json:
   return json.dumps({"error": "No JSON data provided"}), 400
 except Exception as e:
  return json.dumps({"error": f"Invalid request: {str(e)}"}), 400
 
 # ── Step 2: Validate required fields ──
 required_fields = ["sensor_type", "value", "device_id"]
 for field in required_fields:
  if field not in request_json:
   return json.dumps({"error": f"Missing required field: {field}"}), 400
 
 sensor_type = request_json["sensor_type"]
 value = float(request_json["value"])
 
 # ── Step 3: Store the sensor reading in Firestore ──
 reading_data = {
  "sensor_type": sensor_type,
  "value": value,
  "unit": request_json.get("unit", ""),
  "device_id": request_json["device_id"],
  "timestamp": request_json.get("timestamp", datetime.now().isoformat()),
  "processed_at": datetime.now().isoformat(),
 }
 
 # In production, uncomment to store in Firestore:
 # db.collection("sensor_readings").add(reading_data)
 
 response = {
  "status": "success",
  "reading_stored": True,
  "sensor_type": sensor_type,
  "value": value,
 }
 
 # ── Step 4: Check for disaster conditions ──
 if sensor_type in THRESHOLDS:
  threshold = THRESHOLDS[sensor_type]
  if value > threshold["value"]:
   # DISASTER DETECTED! Create and store alert
   alert_data = {
    "alert_type": threshold["alert_type"],
    "sensor_type": sensor_type,
    "value": value,
    "threshold": threshold["value"],
    "message": threshold["message"],
    "device_id": request_json["device_id"],
    "timestamp": datetime.now().isoformat(),
   }
   
   # In production, uncomment to store alert in Firestore:
   # db.collection("disaster_alerts").add(alert_data)
   
   response["alert_triggered"] = True
   response["alert"] = alert_data
   
   print(f" ALERT: {threshold['alert_type']} - "
     f"{sensor_type}={value} (threshold: {threshold['value']})")
 
 # ── Step 5: Return response to the IoT device ──
 return json.dumps(response), 200


def process_firestore_event(event, context):
 """
 Alternative Cloud Function triggered by Firestore document creation.
 
 This function would be deployed with a Firestore trigger instead of
 an HTTP trigger. It fires automatically when a new document is added
 to the 'sensor_readings' collection.
 
 Deploy with:
 gcloud functions deploy process_firestore_event \
  --runtime python311 \
  --trigger-event providers/cloud.firestore/eventTypes/document.create \
  --trigger-resource "projects/YOUR_PROJECT/databases/(default)/documents/sensor_readings/{docId}"
 
 Args:
  event (dict): The Firestore event data
  context: Metadata for the event
 """
 # Extract the new document data
 new_value = event.get("value", {}).get("fields", {})
 
 sensor_type = new_value.get("sensor_type", {}).get("stringValue", "")
 value = float(new_value.get("value", {}).get("doubleValue", 0))
 
 print(f"[CloudFunction] New reading: {sensor_type} = {value}")
 
 # Check thresholds and create alert if needed
 if sensor_type in THRESHOLDS:
  threshold = THRESHOLDS[sensor_type]
  if value > threshold["value"]:
   alert = {
    "alert_type": threshold["alert_type"],
    "sensor_type": sensor_type,
    "value": value,
    "threshold": threshold["value"],
    "message": threshold["message"],
    "timestamp": datetime.now().isoformat(),
   }
   # In production: db.collection("disaster_alerts").add(alert)
   print(f" ALERT GENERATED: {alert['alert_type']}")
