# Ground Station Setup
## Receive & Display Telemetry on Laptop Dashboard

---

## TABLE OF CONTENTS
1. [Overview](#overview)
2. [Ground Hardware Setup](#ground-hardware-setup)
3. [SMS Receiver Setup](#sms-receiver-setup)
4. [GPRS Receiver Setup](#gprs-receiver-setup)
5. [Web Dashboard](#web-dashboard)
6. [Data Logging](#data-logging)
7. [Integration with QGroundControl](#integration-with-qgroundcontrol)
8. [Troubleshooting](#troubleshooting)

---

## OVERVIEW

Your ground station laptop will receive telemetry data in two ways:

```
┌─────────────────────────────────────────────────────────────┐
│                    GROUND STATION                            │
│                                                               │
│  ┌────────────────────────────────────────────────────┐     │
│  │              OPTION 1: SMS Receiver                │     │
│  │                                                     │     │
│  │  USB GSM Modem (connected to laptop)               │     │
│  │     ↓                                               │     │
│  │  Python script reads incoming SMS                  │     │
│  │     ↓                                               │     │
│  │  Extract telemetry from SMS text                   │     │
│  │     ↓                                               │     │
│  │  Display on web dashboard / map                    │     │
│  └────────────────────────────────────────────────────┘     │
│                                                               │
│  ┌────────────────────────────────────────────────────┐     │
│  │              OPTION 2: GPRS Receiver               │     │
│  │                                                     │     │
│  │  Laptop connected to internet (WiFi/Ethernet)     │     │
│  │     ↓                                               │     │
│  │  Drone connects via GPRS data (2G network)        │     │
│  │     ↓                                               │     │
│  │  Python server receives HTTP POST                 │     │
│  │     ↓                                               │     │
│  │  Display on real-time dashboard                   │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

---

## GROUND HARDWARE SETUP

### Option 1: USB GSM Modem (For SMS)

**Hardware needed:**
- USB GSM/GPRS modem (easiest: buy second SIM800L breakout)
- USB cable
- SIM card (same as drone)
- External antenna

**Advantages:**
- Simple setup
- One USB connection
- Works anywhere with cellular coverage
- Low bandwidth

**Setup steps:**

1. **Insert SIM card into USB modem**
   - Same steps as drone SIM800L
   - Disable PIN on SIM card first
   - Insert and push until click

2. **Connect to laptop via USB**
   - Plug into USB-A port
   - Windows should detect device
   - May need to install CH340 driver

3. **Verify in Device Manager**
   - Right-click "Start" → Device Manager
   - Look for "COM port" entry
   - Note the COM port number (e.g., COM3)

4. **Configure baud rate to 9600**
   - Right-click COM port → Properties
   - Baud rate: 9600
   - Data bits: 8
   - Stop bits: 1
   - Parity: None
   - Flow control: None

---

### Option 2: WiFi/Internet Connection (For GPRS)

**Hardware needed:**
- Laptop with internet connection (WiFi or Ethernet)
- Python with Flask installed

**Advantages:**
- Fast data transmission (real-time)
- Unlimited bandwidth
- Can display continuous data
- Best for video overlay

**Setup:**

1. **Check laptop internet**
   ```bash
   # Windows PowerShell
   Test-NetConnection google.com
   ```

2. **Note laptop IP on local network**
   ```bash
   ipconfig
   # Look for IPv4 Address (usually 192.168.x.x)
   ```

3. **Configure firewall**
   - Allow Python app through Windows Firewall
   - Or open specific port (8080, 8081, etc.)

---

## SMS RECEIVER SETUP

### SMS Receiver Script

Create: `ground_station/sms_receiver.py`

```python
#!/usr/bin/env python3
"""
Receive and process SMS telemetry from drone
Requires USB GSM modem connected to laptop
"""

import serial
import time
import json
from datetime import datetime
import re

class SMSReceiver:
    def __init__(self, com_port="COM3", baud=9600):
        self.uart = None
        self.com_port = com_port
        self.baud = baud
        self.telemetry_log = []
        
    def connect(self):
        """Connect to USB GSM modem"""
        try:
            self.uart = serial.Serial(
                self.com_port,
                self.baud,
                timeout=1
            )
            time.sleep(2)
            
            # Test connection
            self.uart.write(b"AT\r\n")
            time.sleep(0.5)
            response = self.uart.read(100)
            
            if b"OK" in response:
                print(f"[SMS] Connected to {self.com_port}")
                self._configure_sms()
                return True
            else:
                print(f"[SMS] Connection failed")
                return False
        except Exception as e:
            print(f"[SMS] Error: {e}")
            return False
    
    def _configure_sms(self):
        """Configure SMS parameters"""
        # Set text mode
        self.uart.write(b"AT+CMGF=1\r\n")
        time.sleep(0.5)
        self.uart.read(100)
        
        # Enable unsolicited SMS notifications
        self.uart.write(b"AT+CNMI=2,1,0,1\r\n")
        time.sleep(0.5)
        self.uart.read(100)
        
        print("[SMS] Configured for SMS reception")
    
    def parse_sms_content(self, message):
        """Extract telemetry from SMS text"""
        telemetry = {}
        
        # Example format: "GPS:25.1234,55.5678 Alt:150m Bat:11.8V Spd:10m/s AUTO"
        
        # Parse GPS
        gps_match = re.search(r'GPS:([-\d.]+),([-\d.]+)', message)
        if gps_match:
            telemetry['latitude'] = float(gps_match.group(1))
            telemetry['longitude'] = float(gps_match.group(2))
        
        # Parse Altitude
        alt_match = re.search(r'Alt:([\d.]+)', message)
        if alt_match:
            telemetry['altitude'] = float(alt_match.group(1))
        
        # Parse Battery
        bat_match = re.search(r'Bat:([\d.]+)V', message)
        if bat_match:
            telemetry['battery_voltage'] = float(bat_match.group(1))
        
        # Parse Speed
        spd_match = re.search(r'Spd:([\d.]+)', message)
        if spd_match:
            telemetry['groundspeed'] = float(spd_match.group(1))
        
        # Parse Flight Mode
        mode_match = re.search(r'(STABILIZE|AUTO|GUIDED|RTL|LOITER|ACRO|ALT_HOLD|LAND)', message)
        if mode_match:
            telemetry['flight_mode'] = mode_match.group(1)
        
        telemetry['timestamp'] = datetime.now().isoformat()
        telemetry['raw_message'] = message
        
        return telemetry
    
    def read_sms(self):
        """Listen and read incoming SMS"""
        print("[SMS] Listening for incoming messages...")
        
        while True:
            try:
                if self.uart.in_waiting > 0:
                    line = self.uart.readline().decode(errors='ignore').strip()
                    
                    # Check for SMS notification
                    if line.startswith('+CMT:'):
                        # Next line is the message content
                        time.sleep(0.5)
                        message = self.uart.readline().decode(errors='ignore').strip()
                        
                        print(f"\n[SMS] Received: {message}")
                        
                        # Parse telemetry
                        telemetry = self.parse_sms_content(message)
                        self.telemetry_log.append(telemetry)
                        
                        print(f"  GPS: ({telemetry.get('latitude', 0):.4f}, {telemetry.get('longitude', 0):.4f})")
                        print(f"  Alt: {telemetry.get('altitude', 0):.0f}m, Battery: {telemetry.get('battery_voltage', 0):.1f}V")
                        print(f"  Mode: {telemetry.get('flight_mode', 'UNKNOWN')}")
                        
                        # Save to JSON file
                        self.save_telemetry(telemetry)
                
                time.sleep(1)
            
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[SMS] Error: {e}")
                time.sleep(1)
    
    def save_telemetry(self, telemetry):
        """Save telemetry to JSON file"""
        try:
            with open('telemetry_data.json', 'w') as f:
                json.dump(telemetry, f, indent=2)
        except Exception as e:
            print(f"[SMS] Save error: {e}")
    
    def disconnect(self):
        """Close connection"""
        if self.uart and self.uart.is_open:
            self.uart.close()
            print("[SMS] Disconnected")


# Usage
if __name__ == "__main__":
    receiver = SMSReceiver(com_port="COM3")  # Change COM port as needed
    if receiver.connect():
        receiver.read_sms()
    receiver.disconnect()
```

---

## GPRS RECEIVER SETUP

### Web Server for GPRS Data

Create: `ground_station/gprs_receiver.py`

```python
#!/usr/bin/env python3
"""
Receive telemetry data via GPRS (HTTP POST)
Requires: Flask framework
pip install flask
"""

from flask import Flask, request, jsonify
import json
from datetime import datetime
import threading

app = Flask(__name__)

# Store latest telemetry
current_telemetry = {}
telemetry_history = []

@app.route('/telemetry', methods=['POST'])
def receive_telemetry():
    """Receive telemetry from drone via GPRS"""
    global current_telemetry
    
    try:
        # Get JSON data from POST
        data = request.get_json()
        
        # Add timestamp if not present
        if 'timestamp' not in data:
            data['timestamp'] = datetime.now().isoformat()
        
        # Store current and history
        current_telemetry = data
        telemetry_history.append(data)
        
        # Keep only last 1000 entries
        if len(telemetry_history) > 1000:
            telemetry_history.pop(0)
        
        print(f"[GPRS] Received telemetry: {data}")
        
        # Save to JSON file
        with open('telemetry_data.json', 'w') as f:
            json.dump(data, f, indent=2)
        
        return jsonify({'status': 'OK'}), 200
    
    except Exception as e:
        print(f"[GPRS] Error: {e}")
        return jsonify({'status': 'ERROR', 'message': str(e)}), 400

@app.route('/telemetry', methods=['GET'])
def get_telemetry():
    """Return latest telemetry (for dashboard)"""
    return jsonify(current_telemetry)

@app.route('/telemetry/history', methods=['GET'])
def get_history():
    """Return telemetry history (for graphs)"""
    return jsonify(telemetry_history)

@app.route('/dashboard')
def dashboard():
    """Simple HTML dashboard"""
    html = """
    <html>
    <head>
        <title>Drone Telemetry Dashboard</title>
        <script>
            function updateDashboard() {
                fetch('/telemetry')
                    .then(r => r.json())
                    .then(data => {
                        document.getElementById('gps').innerHTML = 
                            `GPS: (${data.latitude}, ${data.longitude})`;
                        document.getElementById('alt').innerHTML = 
                            `Altitude: ${data.altitude}m`;
                        document.getElementById('battery').innerHTML = 
                            `Battery: ${data.battery_voltage}V`;
                        document.getElementById('mode').innerHTML = 
                            `Mode: ${data.flight_mode}`;
                    });
            }
            setInterval(updateDashboard, 1000);
        </script>
        <style>
            body { font-family: Arial; margin: 20px; }
            .value { font-size: 24px; color: #0066cc; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>Drone Telemetry Dashboard</h1>
        <div class="value" id="gps">GPS: Loading...</div>
        <div class="value" id="alt">Altitude: Loading...</div>
        <div class="value" id="battery">Battery: Loading...</div>
        <div class="value" id="mode">Mode: Loading...</div>
    </body>
    </html>
    """
    return html

if __name__ == '__main__':
    print("[GPRS] Starting telemetry server...")
    print("[GPRS] Dashboard: http://localhost:5000/dashboard")
    app.run(host='0.0.0.0', port=5000, threaded=True)
```

---

## WEB DASHBOARD

### Advanced HTML Dashboard

Create: `ground_station/dashboard.html`

```html
<!DOCTYPE html>
<html>
<head>
    <title>Drone Telemetry Dashboard</title>
    <script src="https://maps.google.com/maps/api/js?key=YOUR_API_KEY"></script>
    <style>
        body {
            font-family: 'Segoe UI', sans-serif;
            margin: 0;
            padding: 10px;
            background: #f0f0f0;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        h1 {
            color: #333;
            text-align: center;
        }
        
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .card {
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .card h2 {
            margin: 0 0 10px 0;
            color: #0066cc;
            font-size: 16px;
        }
        
        .card .value {
            font-size: 32px;
            font-weight: bold;
            color: #333;
        }
        
        .card .unit {
            font-size: 14px;
            color: #666;
            margin-left: 10px;
        }
        
        #map {
            width: 100%;
            height: 400px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .status {
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
            font-weight: bold;
        }
        
        .status.armed { background: #ffcccc; color: #cc0000; }
        .status.disarmed { background: #ccffcc; color: #00cc00; }
        .status.online { background: #ccffcc; color: #00cc00; }
        .status.offline { background: #ffcccc; color: #cc0000; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚁 Drone Telemetry Dashboard</h1>
        
        <div id="statusBar" class="status disarmed">Status: Disarmed</div>
        
        <div id="map"></div>
        
        <div class="grid">
            <div class="card">
                <h2>GPS Position</h2>
                <div id="gps" class="value">-</div>
                <small id="satcount">Satellites: -</small>
            </div>
            
            <div class="card">
                <h2>Altitude</h2>
                <div class="value">
                    <span id="altitude">-</span>
                    <span class="unit">m</span>
                </div>
            </div>
            
            <div class="card">
                <h2>Ground Speed</h2>
                <div class="value">
                    <span id="groundspeed">-</span>
                    <span class="unit">m/s</span>
                </div>
            </div>
            
            <div class="card">
                <h2>Battery Voltage</h2>
                <div class="value">
                    <span id="battery">-</span>
                    <span class="unit">V</span>
                </div>
            </div>
            
            <div class="card">
                <h2>Flight Mode</h2>
                <div id="flightmode" class="value" style="font-size: 20px;">-</div>
            </div>
            
            <div class="card">
                <h2>Heading</h2>
                <div class="value">
                    <span id="heading">-</span>
                    <span class="unit">°</span>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let map = null;
        let droneMarker = null;
        
        function initMap() {
            map = new google.maps.Map(document.getElementById('map'), {
                zoom: 18,
                center: { lat: 25.1234, lng: 55.5678 }
            });
            
            droneMarker = new google.maps.Marker({
                position: { lat: 25.1234, lng: 55.5678 },
                map: map,
                title: 'Drone Position'
            });
        }
        
        function updateDashboard() {
            fetch('/telemetry')
                .then(r => r.json())
                .then(data => {
                    // Update values
                    document.getElementById('gps').textContent = 
                        `${data.latitude?.toFixed(4)}, ${data.longitude?.toFixed(4)}`;
                    document.getElementById('altitude').textContent = 
                        data.altitude?.toFixed(1);
                    document.getElementById('groundspeed').textContent = 
                        data.groundspeed?.toFixed(1);
                    document.getElementById('battery').textContent = 
                        data.battery_voltage?.toFixed(2);
                    document.getElementById('flightmode').textContent = 
                        data.flight_mode;
                    document.getElementById('heading').textContent = 
                        data.heading?.toFixed(0);
                    document.getElementById('satcount').textContent = 
                        `Satellites: ${data.gps_satcount}`;
                    
                    // Update status
                    const statusBar = document.getElementById('statusBar');
                    if (data.armed) {
                        statusBar.className = 'status armed';
                        statusBar.textContent = 'Status: ARMED - Flying';
                    } else {
                        statusBar.className = 'status disarmed';
                        statusBar.textContent = 'Status: DISARMED - Ground';
                    }
                    
                    // Update map
                    if (data.latitude && data.longitude) {
                        const pos = { lat: data.latitude, lng: data.longitude };
                        map.setCenter(pos);
                        droneMarker.setPosition(pos);
                    }
                })
                .catch(e => console.error('Update error:', e));
        }
        
        // Initialize
        initMap();
        setInterval(updateDashboard, 1000);
        updateDashboard();
    </script>
</body>
</html>
```

---

## DATA LOGGING

### Log Telemetry History

```python
import json
import csv
from datetime import datetime

def save_telemetry_csv(telemetry):
    """Save telemetry to CSV for analysis"""
    try:
        with open('telemetry_log.csv', 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().isoformat(),
                telemetry.get('latitude', 0),
                telemetry.get('longitude', 0),
                telemetry.get('altitude', 0),
                telemetry.get('groundspeed', 0),
                telemetry.get('battery_voltage', 0),
                telemetry.get('flight_mode', ''),
            ])
    except Exception as e:
        print(f"CSV error: {e}")

# Example: After receiving telemetry
if __name__ == '__main__':
    sample_data = {
        'latitude': 25.1234,
        'longitude': 55.5678,
        'altitude': 150.0,
        'groundspeed': 10.5,
        'battery_voltage': 11.8,
        'flight_mode': 'AUTO'
    }
    save_telemetry_csv(sample_data)
```

---

## INTEGRATION WITH QGROUNDCONTROL

### QGroundControl as Primary Station

**Why integrate QGroundControl?**
- Industry standard GCS
- Built-in mission planning
- Real-time video telemetry
- Integrates with ArduPilot

**Steps:**

1. **Install QGroundControl**
   - Download from: http://qgroundcontrol.com
   - Install on your laptop

2. **Connect Primary Telemetry Radio (900MHz or 433MHz)**
   - This is your primary telemetry link (short range)
   - Connected to APM2.8
   - Used for mission control

3. **Optional: Add Secondary Telemetry Link**
   - Use our SIM800L + SMS/GPRS as backup
   - Longer range, lower bandwidth

**QGroundControl will:**
- Display drone location on map
- Show flight data (altitude, speed, battery)
- Allow mission editing in flight
- Display camera video (if connected)
- Use our telemetry as fallback

---

## TROUBLESHOOTING

### Problem: No SMS Received

**Solutions:**
1. Check modem is recognized: Device Manager
2. Check COM port is correct in script
3. Verify baud rate: 9600
4. Check SIM card has SMS credit
5. Run with debug output enabled

---

### Problem: GPRS Server Not Receiving Data

**Solutions:**
1. Check laptop firewall allows Python
2. Verify laptop IP: `ipconfig`
3. Test server is running: `http://localhost:5000/dashboard`
4. Check drone can reach ground station IP
5. Check router port forwarding (if over internet)

---

### Problem: Map Not Showing

**Solutions:**
1. Get Google Maps API key from console.cloud.google.com
2. Insert API key in HTML file
3. Check internet connection on laptop
4. Verify GPS coordinates are valid

---

## NEXT STEPS

1. Set up SMS receiver OR GPRS receiver (start with SMS)
2. Test with simulated data from Raspberry Pi
3. Proceed to **10-testing-and-debugging.md** for full system test

