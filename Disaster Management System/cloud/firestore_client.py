"""
=============================================================================
 Google Cloud Communication Module - Firestore Client
=============================================================================
 This module handles all communication between the IoT simulator and
 Google Cloud Platform services.
 
 HOW DATA FLOWS TO GOOGLE CLOUD:
 ┌──────────────────┐  HTTP/MQTT  ┌──────────────────┐
 │ IoT Sensors  │ ────────────────── │ Google Cloud │
 │ (Simulated)  │      │ IoT Core  │
 └──────────────────┘      └────────┬─────────┘
             │
             
           ┌──────────────────┐
           │ Cloud Function │
           │ (Process Data) │
           └────────┬─────────┘
             │
             
           ┌──────────────────┐
           │ Firestore DB  │
           │ (Store Data)  │
           └──────────────────┘
 
 MODES:
 1. CLOUD MODE (USE_CLOUD=True): Uses real Google Cloud Firestore
  - Requires a Firebase service account key (JSON)
  - Data is stored in a real Firestore database
  - Suitable for production deployment
 
 2. LOCAL MODE (USE_CLOUD=False): Uses in-memory storage
  - No cloud credentials required
  - Perfect for lab demonstrations
  - Data is stored in Python dictionaries
=============================================================================
"""

import os
import sys
from datetime import datetime
from collections import deque

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import USE_CLOUD, SERVICE_ACCOUNT_KEY_PATH, FIRESTORE_PROJECT_ID, MAX_DATA_POINTS


class FirestoreClient:
 """
 Handles communication with Google Cloud Firestore.
 
 In a real IoT deployment:
 - The IoT device sends data to Google Cloud IoT Core via MQTT
 - IoT Core publishes the data to a Pub/Sub topic
 - A Cloud Function subscribes to the topic and writes to Firestore
 
 In this simulation, we write directly to Firestore (or local store)
 to demonstrate the data storage and retrieval pattern.
 """
 
 def __init__(self):
  self.use_cloud = USE_CLOUD
  self.db = None
  
  # In-memory storage for local mode (deque for fixed-size buffers)
  self._local_sensor_data = {
   "temperature": deque(maxlen=MAX_DATA_POINTS),
   "smoke": deque(maxlen=MAX_DATA_POINTS),
   "water_level": deque(maxlen=MAX_DATA_POINTS),
   "vibration": deque(maxlen=MAX_DATA_POINTS),
  }
  self._local_alerts = deque(maxlen=100) # Keep last 100 alerts
  
  if self.use_cloud:
   self._init_firebase()
  else:
   print("[CloudClient] Running in LOCAL MODE (in-memory storage)")
   print("[CloudClient] Set USE_CLOUD=True in config.py for real Firestore")
 
 def _init_firebase(self):
  """
  Initialize Firebase Admin SDK for Firestore access.
  
  HOW TO SET UP:
  1. Go to Firebase Console (https://console.firebase.google.com)
  2. Create a new project or select existing one
  3. Go to Project Settings → Service Accounts
  4. Click 'Generate New Private Key' to download the JSON file
  5. Save it as 'serviceAccountKey.json' in the project root
  6. Set USE_CLOUD=True in config.py
  """
  try:
   import firebase_admin
   from firebase_admin import credentials, firestore
   
   # Check if service account key file exists
   if not os.path.exists(SERVICE_ACCOUNT_KEY_PATH):
    print(f"[CloudClient] Service account key not found: {SERVICE_ACCOUNT_KEY_PATH}")
    print("[CloudClient] Falling back to LOCAL MODE")
    self.use_cloud = False
    return
   
   # Initialize Firebase with service account credentials
   # This authenticates our application with Google Cloud
   cred = credentials.Certificate(SERVICE_ACCOUNT_KEY_PATH)
   firebase_admin.initialize_app(cred, {
    'projectId': FIRESTORE_PROJECT_ID
   })
   
   # Get Firestore database client
   self.db = firestore.client()
   print("[CloudClient] Connected to Google Cloud Firestore!")
   print(f"[CloudClient] Project ID: {FIRESTORE_PROJECT_ID}")
   
  except ImportError:
   print("[CloudClient] firebase-admin not installed, using LOCAL MODE")
   print("[CloudClient] Install with: pip install firebase-admin")
   self.use_cloud = False
  except Exception as e:
   print(f"[CloudClient] Firebase init error: {e}")
   print("[CloudClient] Falling back to LOCAL MODE")
   self.use_cloud = False
 
 def store_sensor_reading(self, reading):
  """
  Store a sensor reading in the cloud database.
  
  In CLOUD MODE: Creates a new document in the 'sensor_readings'
  Firestore collection. Each document contains the sensor type,
  value, unit, timestamp, and device ID.
  
  In LOCAL MODE: Appends the reading to the in-memory deque
  for the corresponding sensor type.
  
  Args:
   reading (dict): Sensor reading from the simulator
  """
  sensor_type = reading["sensor_type"]
  
  if self.use_cloud and self.db:
   try:
    # ── FIRESTORE WRITE OPERATION ──
    # This is equivalent to what would happen when the Cloud
    # Function processes sensor data from IoT Core.
    # We store each reading as a document in the collection.
    self.db.collection("sensor_readings").add({
     "sensor_type": sensor_type,
     "value": reading["value"],
     "unit": reading["unit"],
     "timestamp": reading["timestamp"],
     "device_id": reading["device_id"],
     "created_at": datetime.now()
    })
   except Exception as e:
    print(f"[CloudClient] Firestore write error: {e}")
    # Fallback to local storage
    self._local_sensor_data[sensor_type].append(reading)
  else:
   # LOCAL MODE: Store in memory
   self._local_sensor_data[sensor_type].append(reading)
 
 def store_alert(self, alert):
  """
  Store a disaster alert in the cloud database.
  
  Alerts are stored in a separate 'disaster_alerts' collection
  in Firestore. In a real system, this would also trigger
  notifications (e.g., Firebase Cloud Messaging, email, SMS).
  
  Args:
   alert (dict): Alert object from the DisasterDetector
  """
  if self.use_cloud and self.db:
   try:
    # ── STORE ALERT IN FIRESTORE ──
    # The alert document includes all relevant information
    # for incident response and historical analysis.
    self.db.collection("disaster_alerts").add({
     "alert_id": alert["alert_id"],
     "alert_type": alert["alert_type"],
     "sensor_type": alert["sensor_type"],
     "value": alert["value"],
     "threshold": alert["threshold"],
     "severity": alert["severity"],
     "message": alert["message"],
     "device_id": alert["device_id"],
     "timestamp": alert["timestamp"],
     "created_at": datetime.now()
    })
   except Exception as e:
    print(f"[CloudClient] Alert store error: {e}")
    self._local_alerts.append(alert)
  else:
   # LOCAL MODE: Store in memory
   self._local_alerts.append(alert)
 
 def get_sensor_data(self, sensor_type, limit=50):
  """
  Retrieve recent sensor data for the dashboard.
  
  In CLOUD MODE: Queries the 'sensor_readings' Firestore collection
  filtered by sensor_type, ordered by timestamp descending.
  
  In LOCAL MODE: Returns data from the in-memory buffer.
  
  Args:
   sensor_type (str): Type of sensor to query
   limit (int): Maximum number of records to return
  
  Returns:
   list: List of sensor readings, most recent last
  """
  if self.use_cloud and self.db:
   try:
    # ── FIRESTORE QUERY ──
    # Query sensor readings filtered by type, ordered by time
    docs = (self.db.collection("sensor_readings")
      .where("sensor_type", "==", sensor_type)
      .order_by("timestamp", direction="DESCENDING")
      .limit(limit)
      .stream())
    results = [doc.to_dict() for doc in docs]
    results.reverse() # Chronological order for charts
    return results
   except Exception as e:
    print(f"[CloudClient] Query error: {e}")
    return list(self._local_sensor_data.get(sensor_type, []))
  else:
   return list(self._local_sensor_data.get(sensor_type, []))
 
 def get_all_sensor_data(self):
  """
  Retrieve recent data for ALL sensor types.
  Used by the dashboard to populate all four charts.
  
  Returns:
   dict: Dictionary with sensor types as keys and data lists as values
  """
  all_data = {}
  for sensor_type in ["temperature", "smoke", "water_level", "vibration"]:
   all_data[sensor_type] = self.get_sensor_data(sensor_type)
  return all_data
 
 def get_alerts(self, limit=20):
  """
  Retrieve recent disaster alerts for the dashboard.
  
  Returns:
   list: List of recent alerts, most recent first
  """
  if self.use_cloud and self.db:
   try:
    docs = (self.db.collection("disaster_alerts")
      .order_by("timestamp", direction="DESCENDING")
      .limit(limit)
      .stream())
    return [doc.to_dict() for doc in docs]
   except Exception as e:
    print(f"[CloudClient] Alert query error: {e}")
    return list(reversed(self._local_alerts))
  else:
   return list(reversed(self._local_alerts))
 
 def get_stats(self):
  """
  Get summary statistics for the dashboard header.
  
  Returns:
   dict: Statistics including total readings, alerts, etc.
  """
  total_readings = sum(
   len(data) for data in self._local_sensor_data.values()
  )
  return {
   "total_readings": total_readings,
   "total_alerts": len(self._local_alerts),
   "active_sensors": 4,
   "mode": "Cloud (Firestore)" if self.use_cloud else "Local (In-Memory)"
  }
