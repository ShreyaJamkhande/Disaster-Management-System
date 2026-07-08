"""
=============================================================================
 Sensor Simulation Module
=============================================================================
 This module simulates IoT sensors without any physical hardware.
 
 HOW IT WORKS:
 In a real IoT system, physical sensors (e.g., DHT11 temperature sensor,
 MQ-2 smoke sensor) would be connected to microcontrollers (Arduino/ESP32)
 and send data via MQTT or HTTP to the cloud.
 
 In this simulation, we use Python's `random` module to generate realistic
 sensor data at regular intervals, mimicking the behavior of real sensors.
 Each sensor class generates values within realistic ranges and adds some
 noise/variation to make the data look natural.
=============================================================================
"""

import random
import time
from datetime import datetime


class BaseSensor:
 """
 Base class for all simulated IoT sensors.
 
 In a real system, this would interface with hardware via GPIO pins
 or serial communication. Here, it provides the framework for
 generating simulated readings with timestamps.
 """
 
 def __init__(self, sensor_type, min_val, max_val, unit,
     device_id=None, hardware=None, location=None,
     protocol=None, ip_address=None):
  self.sensor_type = sensor_type
  self.min_val = min_val
  self.max_val = max_val
  self.unit = unit
  self.last_value = (min_val + max_val) / 2 # Start at midpoint
  
  # ── Device Metadata ──
  # In a real IoT deployment, each physical sensor has a unique ID,
  # a known hardware model, a deployment location, and communicates
  # via a specific protocol (MQTT, HTTP, etc.) from a known IP.
  self.device_id = device_id or f"SIM_{sensor_type.upper()}_001"
  self.hardware = hardware or "Generic Sensor"
  self.location = location or "Unknown"
  self.protocol = protocol or "MQTT"
  self.ip_address = ip_address or "192.168.1.100"
 
 def _generate_value(self):
  """
  Generate a realistic sensor value with smooth transitions.
  Instead of pure random values, we use a 'random walk' approach
  where each new value is close to the previous one, creating
  more realistic sensor behavior.
  """
  # Random walk: new value is previous value + small random change
  change = random.uniform(-3, 3)
  new_value = self.last_value + change
  
  # Occasionally generate spike values to trigger disaster alerts
  # This simulates sudden environmental changes (10% chance)
  if random.random() < 0.10:
   # Generate a value in the upper range (potential disaster zone)
   new_value = random.uniform(self.max_val * 0.7, self.max_val)
  
  # Clamp value within valid range
  new_value = max(self.min_val, min(self.max_val, new_value))
  self.last_value = new_value
  return round(new_value, 2)
 
 def read(self):
  """
  Simulate reading data from the IoT sensor.
  
  Returns a dictionary with the sensor reading and full device
  metadata, similar to the JSON payload a real IoT device would
  send to Google Cloud via HTTP POST or MQTT publish.
  
  The payload includes:
  - sensor_type: What is being measured
  - value / unit: The measurement
  - timestamp: When the reading was taken
  - device_id: Unique identifier of the sensor hardware
  - hardware: Physical sensor model (e.g., DHT22, MQ-2)
  - location: Where the sensor is deployed
  - protocol: Communication protocol used (MQTT, HTTP, etc.)
  - ip_address: Network address of the IoT device
  """
  value = self._generate_value()
  reading = {
   "sensor_type": self.sensor_type,
   "value": value,
   "unit": self.unit,
   "timestamp": datetime.now().isoformat(),
   "device_id": self.device_id,
   "hardware": self.hardware,
   "location": self.location,
   "protocol": self.protocol,
   "ip_address": self.ip_address,
  }
  return reading


class TemperatureSensor(BaseSensor):
 """
 Simulates a temperature sensor (like DHT11/DHT22).
 
 In real IoT: A DHT11 sensor connected to an ESP32 microcontroller
 reads ambient temperature and sends data to Google Cloud IoT Core.
 
 In simulation: Generates temperature values between 20°C and 85°C.
 Normal range: 20-45°C. Fire alert triggered above 60°C.
 """
 
 def __init__(self, min_val=20.0, max_val=85.0):
  super().__init__(
   sensor_type="temperature",
   min_val=min_val, max_val=max_val, unit="°C",
   device_id="TEMP-SEN-4A7B",
   hardware="DHT22 Digital Temperature Sensor",
   location="Building A - Server Room, Floor 2",
   protocol="MQTT over TLS",
   ip_address="192.168.1.101"
  )


class SmokeSensor(BaseSensor):
 """
 Simulates a smoke/gas sensor (like MQ-2/MQ-135).
 
 In real IoT: An MQ-2 gas sensor detects smoke, LPG, and CO levels.
 It outputs analog values proportional to gas concentration in PPM.
 
 In simulation: Generates smoke levels between 50 and 500 PPM.
 Normal range: 50-200 PPM. Gas leak alert triggered above 300 PPM.
 """
 
 def __init__(self, min_val=50, max_val=500):
  super().__init__(
   sensor_type="smoke",
   min_val=min_val, max_val=max_val, unit="ppm",
   device_id="SMKE-SEN-9C3D",
   hardware="MQ-2 Smoke & Gas Sensor",
   location="Building A - Kitchen & Lab Area, Floor 1",
   protocol="HTTP REST API",
   ip_address="192.168.1.102"
  )
 
 def _generate_value(self):
  """Smoke sensor values are integers (PPM)."""
  change = random.uniform(-10, 10)
  new_value = self.last_value + change
  
  # 10% chance of smoke spike (simulates fire/gas leak event)
  if random.random() < 0.10:
   new_value = random.uniform(self.max_val * 0.6, self.max_val)
  
  new_value = max(self.min_val, min(self.max_val, new_value))
  self.last_value = new_value
  return int(round(new_value))


class WaterLevelSensor(BaseSensor):
 """
 Simulates a water level sensor (like HC-SR04 ultrasonic sensor).
 
 In real IoT: An ultrasonic sensor measures the distance to the water
 surface and calculates the water level as a percentage of capacity.
 
 In simulation: Generates water level between 10% and 100%.
 Normal range: 10-60%. Flood warning triggered above 80%.
 """
 
 def __init__(self, min_val=10.0, max_val=100.0):
  super().__init__(
   sensor_type="water_level",
   min_val=min_val, max_val=max_val, unit="%",
   device_id="WLVL-SEN-2E8F",
   hardware="HC-SR04 Ultrasonic Water Level Sensor",
   location="River Bank Station - Monitoring Point 3",
   protocol="MQTT over TLS",
   ip_address="192.168.1.103"
  )
 
 def _generate_value(self):
  """Water level changes slowly, so use smaller increments."""
  change = random.uniform(-2, 2)
  new_value = self.last_value + change
  
  # 8% chance of sudden water level rise (simulates heavy rain)
  if random.random() < 0.08:
   new_value = random.uniform(self.max_val * 0.75, self.max_val)
  
  new_value = max(self.min_val, min(self.max_val, new_value))
  self.last_value = new_value
  return round(new_value, 1)


class VibrationSensor(BaseSensor):
 """
 Simulates a vibration/seismic sensor (like ADXL345 accelerometer).
 
 In real IoT: An accelerometer detects ground vibrations and reports
 intensity on a scale similar to the Richter scale.
 
 In simulation: Generates vibration values between 0.5 and 9.5 Richter.
 Normal range: 0.5-5.0. Earthquake alert triggered above 7.0.
 """
 
 def __init__(self, min_val=0.5, max_val=9.5):
  super().__init__(
   sensor_type="vibration",
   min_val=min_val, max_val=max_val, unit="Richter",
   device_id="VIBR-SEN-6F1A",
   hardware="ADXL345 3-Axis Accelerometer",
   location="Seismic Station - Underground Vault B",
   protocol="WebSocket",
   ip_address="192.168.1.104"
  )
 
 def _generate_value(self):
  """
  Vibrations are normally low with occasional spikes.
  Most values stay in the 0.5-4.0 range (normal seismic activity).
  """
  # Vibrations are mostly low, with rare spikes
  if random.random() < 0.08:
   # 8% chance of strong vibration (earthquake simulation)
   new_value = random.uniform(6.0, self.max_val)
  else:
   # Normal: small vibrations with random walk
   change = random.uniform(-0.5, 0.5)
   new_value = self.last_value + change
   # Tend towards low values during normal operation
   if new_value > 4.0:
    new_value -= random.uniform(0.5, 1.5)
  
  new_value = max(self.min_val, min(self.max_val, new_value))
  self.last_value = new_value
  return round(new_value, 1)


class SensorSimulator:
 """
 Main simulator that manages all IoT sensors.
 
 This class acts as the 'IoT Gateway' — in a real system, this would
 be the microcontroller or edge device that collects data from multiple
 sensors and sends it to the cloud. Here, it coordinates all simulated
 sensors to generate readings simultaneously.
 """
 
 def __init__(self):
  # Initialize all four simulated IoT sensors
  self.sensors = {
   "temperature": TemperatureSensor(),
   "smoke": SmokeSensor(),
   "water_level": WaterLevelSensor(),
   "vibration": VibrationSensor(),
  }
  print("[SensorSimulator] All IoT sensors initialized (simulated mode)")
 
 def read_all_sensors(self):
  """
  Read data from all sensors simultaneously.
  
  In a real IoT system, this would poll each physical sensor
  connected to the microcontroller's GPIO pins. The collected
  data would then be packaged as a JSON payload and sent to
  Google Cloud via MQTT or HTTP POST.
  
  Returns:
   dict: A dictionary containing readings from all sensors.
  """
  readings = {}
  for sensor_name, sensor in self.sensors.items():
   readings[sensor_name] = sensor.read()
  return readings
 
 def get_sensor_names(self):
  """Return list of all sensor types being simulated."""
  return list(self.sensors.keys())
