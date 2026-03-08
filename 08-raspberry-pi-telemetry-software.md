# Raspberry Pi Telemetry Software
## Python Scripts for Drone-to-Ground Communication

---

## TABLE OF CONTENTS
1. [Overview](#overview)
2. [Software Setup](#software-setup)
3. [Architecture](#architecture)
4. [Core Telemetry Module](#core-telemetry-module)
5. [APM2.8 Data Reader](#apm28-data-reader)
6. [SIM800L Transmitter](#sim800l-transmitter)
7. [Main Telemetry Service](#main-telemetry-service)
8. [Configuration](#configuration)
9. [Testing](#testing)
10. [Logging & Debugging](#logging--debugging)

---

## OVERVIEW

The Raspberry Pi runs three main software components:

```
┌─────────────────────────┐
│  APM2.8 Flight Data     │
│  (via UART0)            │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│  Telemetry Processor    │
│  (Python main script)   │
│  ├─ Read MAVLink msgs   │
│  ├─ Parse flight data   │
│  ├─ Format for TX       │
│  └─ Log to disk         │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│  SIM800L GSM Module     │
│  (via UART1)            │
│  ├─ Send SMS            │
│  ├─ Send GPRS data      │
│  └─ Receive commands    │
└─────────────────────────┘
```

**Three Python files to create:**
1. `apm28_reader.py` - Read flight data from APM2.8
2. `sim800l_sender.py` - Send data via SIM800L
3. `main_telemetry.py` - Orchestrate everything

---

## SOFTWARE SETUP

### Install Required Packages

```bash
# Update package manager
sudo apt-get update
sudo apt-get upgrade

# Install Python development tools
sudo apt-get install python3-dev python3-pip

# Create telemetry directory
mkdir -p ~/telemetry_system
cd ~/telemetry_system

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install required Python packages
pip install pyserial pymavlink
pip install numpy   # For data processing
pip install requests # For HTTP POST to ground station
```

### Verify UART Ports

```bash
# Check UART devices
ls -l /dev/ttyAMA*

# Output should show:
# /dev/ttyAMA0  ← APM2.8 connection
# /dev/ttyAMA1  ← SIM800L connection

# If not present, enable UART:
sudo raspi-config
# -> Interface Options -> Serial Port -> Enable
# Reboot: sudo reboot
```

---

## ARCHITECTURE

### Data Flow During Flight

```
Second-by-second cycle:

[Second 1]
├─ Read APM2.8 UART buffer
├─ Receive MAVLink HEARTBEAT message
├─ Extract: flight_mode, armed_state, battery
└─ Store in current_telemetry dict

[Second 2]
├─ Send previous second's data via SMS
│  └─ "GPS:25.1234,55.5678 Alt:150m Bat:11.8V"
└─ Store new data in buffer

[Second 3]
├─ Receive APM2.8 GPS_RAW_INT message
├─ Extract: lat, lon, altitude
├─ Update current_telemetry
└─ Check if time to send next SMS (every 5-10 sec)

[Second 4]
├─ Try GPRS connection (if available)
├─ Send continuous data stream
└─ Listen for incoming commands

[Error handling]
├─ No data from APM2.8 → Log error, keep trying
├─ SIM800L offline → Retry connection
├─ No network signal → Queue and retry later
└─ Battery low → Reduce transmit frequency

```

### File Organization

```
~/telemetry_system/
├── venv/                      # Virtual environment
├── config.py                  # Configuration file
├── apm28_reader.py           # APM2.8 data reader
├── sim800l_sender.py         # SIM800L communication
├── main_telemetry.py         # Main service
├── logs/                     # Flight logs directory
│   ├── 2026-03-08_flight1.log
│   └── 2026-03-08_flight2.log
└── telemetry_data.json       # Latest data (for dashboard)
```

---

## CORE TELEMETRY MODULE

Create file: `~/telemetry_system/config.py`

```python
#!/usr/bin/env python3
"""
Configuration for telemetry system
"""

# UART Ports
APM_UART = '/dev/ttyAMA0'       # APM2.8 telemetry port
APM_BAUD = 57600               # APM2.8 baud rate

SIM800L_UART = '/dev/ttyAMA1'   # SIM800L port
SIM800L_BAUD = 9600            # SIM800L baud rate

# Transmission Settings
SEND_SMS_INTERVAL = 10          # Send SMS every 10 seconds
SEND_GPRS_INTERVAL = 5          # Send GPRS every 5 seconds
SMS_ENABLE = True               # Enable SMS transmission
GPRS_ENABLE = False             # Enable GPRS transmission

# Phone Numbers & URLs
GROUND_PHONE = "+201234567890"  # Phone number to receive SMS
GROUND_URL = "http://example.com/telemetry"  # HTTP endpoint

# Data Logging
LOG_DIR = './logs/'
LOG_LEVEL = 'INFO'              # DEBUG, INFO, WARNING, ERROR

# Telemetry Data to Send
TELEMETRY_ITEMS = [
    'timestamp',
    'latitude',
    'longitude',
    'altitude',
    'groundspeed',
    'heading',
    'battery_voltage',
    'battery_current',
    'flight_mode',
    'armed',
    'gps_satcount'
]

# Data Format for SMS (160 chars max)
# Example: "GPS:25.1234,55.5678 Alt:150m Bat:11.8V Spd:10m/s"
SMS_FORMAT = "GPS:{lat},{lon} Alt:{alt}m Bat:{bat}V Spd:{gs}m/s Mod:{mode}"

# Data Format for GPRS (JSON)
GPRS_FORMAT = {
    'timestamp': 'unix_timestamp',
    'position': {'lat': 'latitude', 'lon': 'longitude'},
    'altitude': 'altitude_meters',
    'speed': 'groundspeed_mps',
    'battery': {'voltage': 'volts', 'current': 'amps'},
    'flight_mode': 'mode_name',
    'armed': 'bool'
}

# System Limits
MAX_RETRY = 3                   # Retry count for failed sends
TIMEOUT_SECONDS = 5             # Serial read timeout
BUFFER_SIZE = 100               # Number of messages to buffer

print("[CONFIG] Telemetry system configured")
```

---

## APM2.8 DATA READER

Create file: `~/telemetry_system/apm28_reader.py`

```python
#!/usr/bin/env python3
"""
Read flight telemetry data from APM2.8 via MAVLink protocol
"""

import serial
import struct
import time
import threading
import json
from datetime import datetime
from config import *

class APM28Reader:
    def __init__(self):
        self.uart = None
        self.telemetry_data = {}
        self.message_count = 0
        self.last_message_time = 0
        self.running = False
        
    def connect(self):
        """Open serial connection to APM2.8"""
        try:
            self.uart = serial.Serial(
                APM_UART,
                APM_BAUD,
                timeout=TIMEOUT_SECONDS
            )
            print(f"[APM28] Connected to {APM_UART} at {APM_BAUD} baud")
            return True
        except Exception as e:
            print(f"[APM28] Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Close serial connection"""
        if self.uart and self.uart.is_open:
            self.uart.close()
            print("[APM28] Disconnected")
    
    def read_mavlink_byte(self):
        """Read single byte from buffer"""
        try:
            byte_data = self.uart.read(1)
            if len(byte_data) > 0:
                return byte_data[0]
            return None
        except Exception as e:
            print(f"[APM28] Read error: {e}")
            return None
    
    def read_heartbeat(self):
        """Parse HEARTBEAT message (ID 1)"""
        # HEARTBEAT message: 9 bytes of payload
        payload = self.uart.read(9)
        if len(payload) >= 9:
            # Unpack: type, autopilot, base_mode, custom_mode, system_status, mavlink_version
            data = struct.unpack('<BBBIQ', payload[:9])
            
            base_mode = data[2]
            system_status = data[4]
            
            # Extract flight mode and armed state
            armed = bool(base_mode & 0x80)
            flight_mode = self._decode_flight_mode(base_mode)
            
            self.telemetry_data['armed'] = armed
            self.telemetry_data['flight_mode'] = flight_mode
            self.telemetry_data['system_status'] = system_status
            
            print(f"[APM28] HEARTBEAT: {flight_mode}, Armed={armed}")
            return True
        return False
    
    def read_gps_raw(self):
        """Parse GPS_RAW_INT message (ID 24)"""
        payload = self.uart.read(30)  # GPS_RAW_INT is 30 bytes
        if len(payload) >= 30:
            # Unpack GPS data
            data = struct.unpack('<QBbBBHHHHH', payload[:26])
            
            time_usec = data[0]
            fix_type = data[1]
            lat = data[3] / 1e7      # Convert to degrees
            lon = data[4] / 1e7
            alt = data[5] / 1000      # mm to meters
            vel = data[8] / 100       # cm/s to m/s
            satcount = data[9]
            
            self.telemetry_data['latitude'] = lat
            self.telemetry_data['longitude'] = lon
            self.telemetry_data['altitude'] = alt
            self.telemetry_data['groundspeed'] = vel
            self.telemetry_data['gps_satcount'] = satcount
            self.telemetry_data['gps_fix'] = fix_type
            
            print(f"[APM28] GPS: ({lat:.4f}, {lon:.4f}) Alt={alt:.1f}m Sats={satcount}")
            return True
        return False
    
    def read_vfr_hud(self):
        """Parse VFR_HUD message (ID 74)"""
        payload = self.uart.read(20)  # VFR_HUD is 20 bytes
        if len(payload) >= 20:
            # Unpack: airspeed, groundspeed, heading, throttle, alt, climb_rate
            data = struct.unpack('<ffffHhH', payload[:20])
            
            airspeed = data[0]
            groundspeed = data[1]
            heading = data[2]
            throttle = data[3]
            altitude = data[4]
            climb_rate = data[5]
            
            self.telemetry_data['airspeed'] = airspeed
            self.telemetry_data['groundspeed'] = groundspeed
            self.telemetry_data['heading'] = heading
            self.telemetry_data['throttle'] = throttle
            self.telemetry_data['climb_rate'] = climb_rate
            
            print(f"[APM28] VFR_HUD: Heading={heading:.0f}° Throttle={throttle:.0f}%")
            return True
        return False
    
    def read_battery_status(self):
        """Parse BATTERY_STATUS message (ID 147)"""
        payload = self.uart.read(36)  # BATTERY_STATUS is 36 bytes
        if len(payload) >= 36:
            # Unpack battery data
            data = struct.unpack('<HhHhHH', payload[:12])
            
            voltage = data[0] / 1000   # mV to V
            current = data[1] / 100    # cA to A
            remaining = data[4]         # %
            
            self.telemetry_data['battery_voltage'] = voltage
            self.telemetry_data['battery_current'] = current
            self.telemetry_data['battery_remaining'] = remaining
            
            print(f"[APM28] BATTERY: {voltage:.2f}V, {current:.1f}A, {remaining}%")
            return True
        return False
    
    def _decode_flight_mode(self, base_mode):
        """Decode flight mode from base_mode byte"""
        mode_map = {
            0: "STABILIZE",
            1: "ACRO",
            2: "ALT_HOLD",
            3: "AUTO",
            4: "GUIDED",
            5: "LOITER",
            6: "RTL",
            7: "CIRCLE",
            8: "POSITION",
            9: "LAND",
            10: "OF_LOITER",
            11: "DRIFT",
            13: "SPORT",
            14: "FLIP",
            15: "AUTOTUNE",
            16: "POSHOLD",
            17: "BRAKE",
            18: "THROW",
            19: "AVOID_ADSR",
            20: "GUIDED_NOGPS"
        }
        # Flight mode is in bits 4-7 of base_mode
        mode_id = (base_mode >> 4) & 0x0F
        return mode_map.get(mode_id, f"UNKNOWN({mode_id})")
    
    def read_telemetry(self):
        """Main telemetry read loop"""
        self.running = True
        print("[APM28] Starting telemetry read loop...")
        
        while self.running:
            try:
                byte = self.read_mavlink_byte()
                
                if byte is None:
                    continue
                
                # Look for MAVLink start byte (0xFE)
                if byte == 0xFE:
                    msg_len = self.read_mavlink_byte()
                    
                    if msg_len is None:
                        continue
                    
                    msg_seq = self.read_mavlink_byte()
                    msg_sysid = self.read_mavlink_byte()
                    msg_compid = self.read_mavlink_byte()
                    msg_id = self.read_mavlink_byte()
                    
                    if msg_id is None:
                        continue
                    
                    # Handle specific message types
                    if msg_id == 1:  # HEARTBEAT
                        self.read_heartbeat()
                    elif msg_id == 24:  # GPS_RAW_INT
                        self.read_gps_raw()
                    elif msg_id == 74:  # VFR_HUD
                        self.read_vfr_hud()
                    elif msg_id == 147:  # BATTERY_STATUS
                        self.read_battery_status()
                    else:
                        # Read and discard other message types
                        self.uart.read(msg_len + 2)  # payload + CRC
                    
                    self.message_count += 1
                    self.last_message_time = time.time()
                    self.telemetry_data['timestamp'] = datetime.now().isoformat()
                    self.telemetry_data['message_count'] = self.message_count
                    
            except Exception as e:
                print(f"[APM28] Error in read loop: {e}")
                time.sleep(0.1)
    
    def start_background(self):
        """Start telemetry reading in background thread"""
        thread = threading.Thread(target=self.read_telemetry, daemon=True)
        thread.start()
        print("[APM28] Started background telemetry reader")
        return thread
    
    def get_telemetry(self):
        """Get current telemetry data"""
        return self.telemetry_data.copy()
    
    def stop(self):
        """Stop telemetry reading"""
        self.running = False
        print("[APM28] Telemetry reader stopped")


# Example usage
if __name__ == "__main__":
    reader = APM28Reader()
    if reader.connect():
        reader.start_background()
        
        # Read for 30 seconds
        for i in range(30):
            data = reader.get_telemetry()
            print(f"\nCurrent telemetry: {json.dumps(data, indent=2)}")
            time.sleep(1)
        
        reader.stop()
        reader.disconnect()
```

---

## SIM800L TRANSMITTER

Create file: `~/telemetry_system/sim800l_sender.py`

```python
#!/usr/bin/env python3
"""
Send telemetry data via SIM800L GSM module
Supports SMS and GPRS transmission
"""

import serial
import time
import json
from config import *

class SIM800LSender:
    def __init__(self):
        self.uart = None
        self.connected = False
        self.signal_quality = 0
        self.phone_number = GROUND_PHONE
        
    def connect(self):
        """Open connection to SIM800L"""
        try:
            self.uart = serial.Serial(
                SIM800L_UART,
                SIM800L_BAUD,
                timeout=TIMEOUT_SECONDS
            )
            time.sleep(2)  # Wait for SIM800L to be ready
            
            # Test connection
            if self.send_at("AT"):
                self.connected = True
                print("[SIM800L] Connected successfully")
                return True
            else:
                self.connected = False
                print("[SIM800L] Connection test failed")
                return False
                
        except Exception as e:
            print(f"[SIM800L] Connection error: {e}")
            return False
    
    def send_at(self, command, delay=0.5):
        """Send AT command and wait for response"""
        try:
            self.uart.flushInput()
            self.uart.write((command + "\r\n").encode())
            time.sleep(delay)
            
            response = ""
            while self.uart.in_waiting:
                response += self.uart.read(self.uart.in_waiting).decode(errors='ignore')
            
            return "OK" in response or "OK" in response
        except Exception as e:
            print(f"[SIM800L] AT command error: {e}")
            return False
    
    def check_registration(self):
        """Check if registered on network"""
        try:
            self.uart.flushInput()
            self.uart.write(b"AT+CREG?\r\n")
            time.sleep(0.5)
            
            response = ""
            while self.uart.in_waiting:
                response += self.uart.read(self.uart.in_waiting).decode(errors='ignore')
            
            # Check for +CREG: 2,1 (home network) or 2,5 (roaming)
            if "+CREG: 2,1" in response or "+CREG: 2,5" in response:
                return True
            return False
        except:
            return False
    
    def check_signal(self):
        """Check signal quality"""
        try:
            self.uart.flushInput()
            self.uart.write(b"AT+CSQ\r\n")
            time.sleep(0.5)
            
            response = ""
            while self.uart.in_waiting:
                response += self.uart.read(self.uart.in_waiting).decode(errors='ignore')
            
            if "+CSQ:" in response:
                # Extract signal value
                parts = response.split("+CSQ:")[1].split(",")
                signal = int(parts[0].strip())
                self.signal_quality = signal
                print(f"[SIM800L] Signal quality: {signal}/31")
                return signal > 5
            return False
        except:
            return False
    
    def send_sms(self, phone, message):
        """Send SMS message"""
        if not self.connected:
            print("[SIM800L] Not connected")
            return False
        
        # Check if registered
        if not self.check_registration():
            print("[SIM800L] Not registered on network")
            return False
        
        try:
            # Set text mode
            self.uart.flushInput()
            self.uart.write(b"AT+CMGF=1\r\n")
            time.sleep(0.5)
            response = self.uart.read(100).decode(errors='ignore')
            
            if "OK" not in response:
                print("[SIM800L] Failed to set text mode")
                return False
            
            # Set phone number
            cmd = f'AT+CMGS="{phone}"\r\n'
            self.uart.flushInput()
            self.uart.write(cmd.encode())
            time.sleep(0.5)
            response = self.uart.read(100).decode(errors='ignore')
            
            # Send message
            self.uart.write(message.encode())
            self.uart.write(bytes([26]))  # Ctrl+Z
            time.sleep(2)
            
            response = self.uart.read(200).decode(errors='ignore')
            
            if "+CMGS:" in response:
                print(f"[SIM800L] SMS sent successfully to {phone}")
                print(f"  Message: {message}")
                return True
            else:
                print(f"[SIM800L] SMS send failed")
                return False
                
        except Exception as e:
            print(f"[SIM800L] SMS error: {e}")
            return False
    
    def format_sms(self, telemetry_data):
        """Format telemetry data for SMS (160 char limit)"""
        try:
            lat = telemetry_data.get('latitude', 0)
            lon = telemetry_data.get('longitude', 0)
            alt = telemetry_data.get('altitude', 0)
            battery = telemetry_data.get('battery_voltage', 0)
            speed = telemetry_data.get('groundspeed', 0)
            mode = telemetry_data.get('flight_mode', 'UNKNOWN')
            
            # Format within 160 characters
            message = f"GPS:{lat:.4f},{lon:.4f} Alt:{alt:.0f}m Bat:{battery:.1f}V Spd:{speed:.1f}m/s {mode}"
            
            if len(message) > 160:
                message = message[:157] + "..."
            
            return message
        except:
            return "Telemetry data unavailable"
    
    def send_gprs_data(self, telemetry_data):
        """Send telemetry data via GPRS"""
        if not self.connected:
            return False
        
        try:
            # Prepare JSON data
            data_json = json.dumps(telemetry_data)
            
            # Initialize HTTP
            self.send_at("AT+HTTPINIT")
            time.sleep(1)
            
            # Set URL
            cmd = f'AT+HTTPPARA="URL","{GROUND_URL}"'
            self.send_at(cmd)
            time.sleep(1)
            
            # Prepare data
            data_len = len(data_json)
            cmd = f"AT+HTTPDATA={data_len},10000"
            self.uart.write((cmd + "\r\n").encode())
            time.sleep(1)
            
            # Send data
            self.uart.write(data_json.encode())
            time.sleep(2)
            
            # Perform POST
            self.send_at("AT+HTTPACTION=1")  # 1 = POST
            time.sleep(3)
            
            # Terminate HTTP
            self.send_at("AT+HTTPTERM")
            
            print("[SIM800L] GPRS data sent successfully")
            return True
            
        except Exception as e:
            print(f"[SIM800L] GPRS error: {e}")
            return False
    
    def disconnect(self):
        """Close connection"""
        if self.uart and self.uart.is_open:
            self.uart.close()
            self.connected = False
            print("[SIM800L] Disconnected")


# Example usage
if __name__ == "__main__":
    sender = SIM800LSender()
    if sender.connect():
        
        # Check network status
        sender.check_signal()
        sender.check_registration()
        
        # Example telemetry data
        telemetry = {
            'latitude': 25.1234,
            'longitude': 55.5678,
            'altitude': 150.0,
            'battery_voltage': 11.8,
            'groundspeed': 10.0,
            'flight_mode': 'AUTO'
        }
        
        # Format and send SMS
        sms_msg = sender.format_sms(telemetry)
        sender.send_sms("+201234567890", sms_msg)
        
        sender.disconnect()
```

---

## MAIN TELEMETRY SERVICE

Create file: `~/telemetry_system/main_telemetry.py`

```python
#!/usr/bin/env python3
"""
Main telemetry service
Coordinates APM2.8 data reading and SIM800L transmission
"""

import time
import json
import os
from datetime import datetime
from apm28_reader import APM28Reader
from sim800l_sender import SIM800LSender
from config import *

class TelemetryService:
    def __init__(self):
        self.apm_reader = APM28Reader()
        self.sim800l = SIM800LSender()
        self.running = False
        self.last_sms_time = 0
        self.last_gprs_time = 0
        
        # Create log directory
        if not os.path.exists(LOG_DIR):
            os.makedirs(LOG_DIR)
    
    def initialize(self):
        """Initialize all components"""
        print("[TELEMETRY] Initializing telemetry service...")
        
        # Connect to APM2.8
        if not self.apm_reader.connect():
            print("[TELEMETRY] ERROR: Cannot connect to APM2.8")
            return False
        
        # Connect to SIM800L
        if not self.sim800l.connect():
            print("[TELEMETRY] WARNING: Cannot connect to SIM800L")
            # Continue anyway, SMS/GPRS will be disabled
        
        # Start APM2.8 reader thread
        self.apm_reader.start_background()
        
        print("[TELEMETRY] Initialization complete")
        return True
    
    def get_current_telemetry(self):
        """Get latest telemetry from APM2.8"""
        return self.apm_reader.get_telemetry()
    
    def save_to_log(self, telemetry_data):
        """Save telemetry to log file"""
        try:
            log_file = os.path.join(
                LOG_DIR,
                f"telemetry_{datetime.now().strftime('%Y%m%d')}.log"
            )
            
            with open(log_file, 'a') as f:
                f.write(json.dumps(telemetry_data) + "\n")
        except Exception as e:
            print(f"[TELEMETRY] Log error: {e}")
    
    def transmit_telemetry(self):
        """Transmit telemetry via SMS and/or GPRS"""
        current_time = time.time()
        telemetry = self.get_current_telemetry()
        
        if not telemetry:
            return
        
        # Send SMS
        if SMS_ENABLE and (current_time - self.last_sms_time) >= SEND_SMS_INTERVAL:
            sms_msg = self.sim800l.format_sms(telemetry)
            if self.sim800l.send_sms(GROUND_PHONE, sms_msg):
                self.last_sms_time = current_time
        
        # Send GPRS
        if GPRS_ENABLE and (current_time - self.last_gprs_time) >= SEND_GPRS_INTERVAL:
            if self.sim800l.send_gprs_data(telemetry):
                self.last_gprs_time = current_time
    
    def run(self):
        """Main telemetry service loop"""
        self.running = True
        print("[TELEMETRY] Service started")
        
        try:
            while self.running:
                # Get current telemetry
                telemetry = self.get_current_telemetry()
                
                if telemetry:
                    # Display on console
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Telemetry:")
                    print(f"  GPS: ({telemetry.get('latitude', 0):.4f}, {telemetry.get('longitude', 0):.4f})")
                    print(f"  Alt: {telemetry.get('altitude', 0):.1f}m, Speed: {telemetry.get('groundspeed', 0):.1f}m/s")
                    print(f"  Battery: {telemetry.get('battery_voltage', 0):.2f}V")
                    print(f"  Mode: {telemetry.get('flight_mode', 'UNKNOWN')}, Armed: {telemetry.get('armed', False)}")
                    
                    # Save to log
                    self.save_to_log(telemetry)
                    
                    # Transmit if enabled
                    self.transmit_telemetry()
                
                time.sleep(1)
        
        except KeyboardInterrupt:
            print("\n[TELEMETRY] Interrupted by user")
        except Exception as e:
            print(f"[TELEMETRY] Error: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """Stop telemetry service"""
        self.running = False
        self.apm_reader.stop()
        self.apm_reader.disconnect()
        self.sim800l.disconnect()
        print("[TELEMETRY] Service stopped")


# Main entry point
if __name__ == "__main__":
    service = TelemetryService()
    if service.initialize():
        service.run()
    else:
        print("[TELEMETRY] Failed to initialize")
```

---

## CONFIGURATION

Edit: `~/telemetry_system/config.py`

Set your specific values:

```python
# Your specific phone number
GROUND_PHONE = "+20123XXXXXXXX"  # Replace with your number

# Your ground station URL (where you'll receive GPRS data)
GROUND_URL = "http://your-server.com/telemetry"

# SMS every 10 seconds (adjust as needed)
SEND_SMS_INTERVAL = 10

# Enable SMS transmission
SMS_ENABLE = True

# Disable GPRS for now (requires internet setup)
GPRS_ENABLE = False
```

---

## TESTING

### Test 1: APM2.8 Connection Only

```bash
cd ~/telemetry_system
source venv/bin/activate

# Run just the APM28 reader
python3 apm28_reader.py

# Expected output:
# [APM28] Connected to /dev/ttyAMA0 at 57600 baud
# [APM28] HEARTBEAT: STABILIZE, Armed=False
# [APM28] GPS: (25.1234, 55.5678) Alt=150.5m Sats=12
```

### Test 2: SIM800L Connection Only

```bash
cd ~/telemetry_system
source venv/bin/activate

# Run just the SIM800L sender
python3 sim800l_sender.py

# Expected output:
# [SIM800L] Connected successfully
# [SIM800L] Signal quality: 20/31
# [SIM800L] SMS sent successfully
```

### Test 3: Full Service

```bash
cd ~/telemetry_system
source venv/bin/activate

# Run the complete telemetry service
python3 main_telemetry.py

# Expected output:
# [TELEMETRY] Service started
# [10:30:45] Telemetry:
#   GPS: (25.1234, 55.5678)
#   Alt: 150.1m, Speed: 10.5m/s
#   Battery: 11.85V
#   Mode: AUTO, Armed: True
```

---

## LOGGING & DEBUGGING

### View Live Logs

```bash
# Watch logs as they update
tail -f logs/telemetry_*.log

# Format:
# {"timestamp": "2026-03-08T10:30:45", "latitude": 25.1234, ...}
```

### Enable Debug Output

```python
# In config.py
LOG_LEVEL = 'DEBUG'  # Shows all messages including AT commands
```

### Save Log as JSON

```bash
# Convert raw log to formatted JSON
cat logs/telemetry_20260308.log | python3 -m json.tool > logs/formatted_20260308.json
```

---

## NEXT STEPS

1. Test all three components individually
2. Run full service with SMS enabled
3. Proceed to **09-ground-station-setup.md** for ground receiver

