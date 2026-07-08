"""
=============================================================================
 Monitoring Dashboard Module - Flask Web Application
=============================================================================
 This module provides a real-time web dashboard for monitoring IoT sensor
 data and disaster alerts.
 
 The dashboard uses:
 - Flask as the web server
 - Chart.js (via CDN) for real-time data visualization
 - Auto-refresh every 2 seconds to show live data
 
 In a production system, you might use Google Looker Studio or Grafana
 connected to Firestore for more advanced dashboards. This Flask-based
 dashboard demonstrates the same concept in a self-contained way that's
 perfect for lab demonstrations.
 
 ENDPOINTS:
 - GET /   → Dashboard HTML page with live charts
 - GET /api/sensor-data → JSON: latest sensor readings for all types
 - GET /api/alerts  → JSON: recent disaster alerts
 - GET /api/stats  → JSON: system statistics
=============================================================================
"""

import os
from flask import Flask, render_template, jsonify


def create_app(cloud_client, simulator=None):
 """
 Create and configure the Flask dashboard application.
 
 Args:
  cloud_client: FirestoreClient instance for data retrieval
  simulator: SensorSimulator instance for device metadata
 
 Returns:
  Flask app instance
 """
 # Set up Flask with the templates directory
 template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
 app = Flask(__name__, template_folder=template_dir)
 
 # Store the cloud client so routes can access it
 app.config["cloud_client"] = cloud_client
 
 # ── Route: Dashboard Home Page ──
 @app.route("/")
 def dashboard():
  """
  Serve the main dashboard page.
  The HTML template includes Chart.js charts that auto-refresh
  by polling the API endpoints every 2 seconds.
  """
  stats = cloud_client.get_stats()
  return render_template("dashboard.html", stats=stats)
 
 # ── Route: Sensor Data API ──
 @app.route("/api/sensor-data")
 def api_sensor_data():
  """
  Return latest sensor data as JSON for all sensor types.
  The dashboard's JavaScript fetches this endpoint every 2 seconds
  to update the charts in real-time.
  
  Response format:
  {
   "temperature": [{"value": 42.5, "timestamp": "...", ...}, ...],
   "smoke": [...],
   "water_level": [...],
   "vibration": [...]
  }
  """
  data = cloud_client.get_all_sensor_data()
  return jsonify(data)
 
 # ── Route: Alerts API ──
 @app.route("/api/alerts")
 def api_alerts():
  """
  Return recent disaster alerts as JSON.
  The dashboard's alert panel fetches this to display
  active disaster warnings.
  """
  alerts = cloud_client.get_alerts()
  return jsonify(alerts)
 
 # ── Route: System Stats API ──
 @app.route("/api/stats")
 def api_stats():
  """
  Return system statistics (total readings, alerts, etc.)
  """
  stats = cloud_client.get_stats()
  return jsonify(stats)
 
 # ── Route: Device Info API ──
 @app.route("/api/device-info")
 def api_device_info():
  """
  Return metadata for all connected IoT sensor devices.
  Includes device ID, hardware model, deployment location,
  communication protocol, and IP address.
  
  This data tells the dashboard exactly WHERE each sensor
  is located and HOW it communicates with the cloud.
  """
  if simulator:
   devices = {}
   for name, sensor in simulator.sensors.items():
    devices[name] = {
     "device_id": sensor.device_id,
     "hardware": sensor.hardware,
     "location": sensor.location,
     "protocol": sensor.protocol,
     "ip_address": sensor.ip_address,
     "sensor_type": sensor.sensor_type,
     "unit": sensor.unit,
     "status": "online"
    }
   return jsonify(devices)
  return jsonify({})
 
 return app

