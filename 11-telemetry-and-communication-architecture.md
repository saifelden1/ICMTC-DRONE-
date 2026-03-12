# Telemetry and Communication Architecture

## System Overview

This guide explains the complete data flow between your drone (APM 2.8), Raspberry Pi (middleware), and Ground Station (laptop).

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│   APM 2.8       │◄───────►│  Raspberry Pi    │◄───────►│  Ground Station │
│  (Flight        │  Serial │  (Middleware)    │  WiFi/  │  (Laptop with   │
│   Controller)   │  UART   │  - MAVLink Proxy │  4G/5G  │   QGroundControl│
└─────────────────┘         │  - Data Logger   │         └─────────────────┘
                            │  - Camera/AI     │
                            └──────────────────┘
```

---

## Communication Architecture

### Data Flow Diagram

```
DRONE → PI → GROUND STATION
========================

1. Telemetry Data (APM → Pi → Ground):
   - GPS position, altitude, attitude
   - Battery voltage, current
   - Flight mode, armed status
   - Sensor data (IMU, compass, barometer)

2. Commands (Ground → Pi → APM):
   - Mission waypoints
   - Mode changes
   - Arm/disarm commands
   - Parameter updates

3. Camera/AI Data (Pi → Ground):
   - Camera images
   - AI detection results
   - Processing status

4. Status Updates (Pi → Ground):
   - System health
   - Connection status
   - Log files
```

---

## Hardware Connections

### APM 2.8 to Raspberry Pi

#### Connection Method: Serial UART

**APM 2.8 Telemetry Port Pinout:**
```
Pin 1: GND    (Black)
Pin 2: CTS    (Not used)
Pin 3: VCC    (Red) - 5V output
Pin 4: TX     (Green) - APM transmits
Pin 5: RX     (Yellow) - APM receives
Pin 6: RTS    (Not used)
```

**Raspberry Pi GPIO Pins:**
```
Pin 6:  GND
Pin 8:  GPIO14 (TXD) - Pi transmits → APM RX
Pin 10: GPIO15 (RXD) - Pi receives ← APM TX
```

**Wiring:**
```
APM 2.8          Raspberry Pi
-------          ------------
Pin 1 (GND)  →   Pin 6 (GND)
Pin 4 (TX)   →   Pin 10 (GPIO15/RXD)
Pin 5 (RX)   →   Pin 8 (GPIO14/TXD)
Pin 3 (VCC)  →   DO NOT CONNECT (different voltage levels)
```

**Important Notes:**
- APM 2.8 uses 5V logic, Raspberry Pi uses 3.3V logic
- Use a logic level converter for RX/TX lines to prevent damage
- Alternatively, APM TX (5V) can usually be connected directly to Pi RX (3.3V tolerant)
- But Pi TX (3.3V) to APM RX may need level shifting

#### Recommended: USB-to-Serial Adapter
For simplicity, use a USB-to-TTL serial adapter:
```
APM Telemetry → USB Serial Adapter → Raspberry Pi USB Port
```

This avoids voltage level issues and appears as `/dev/ttyUSB0` on the Pi.

---

## Software Architecture

### Raspberry Pi Setup

#### 1. Install Required Software

```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install Python and dependencies
sudo apt-get install -y python3-pip python3-dev
sudo apt-get install -y screen git

# Install MAVProxy (MAVLink proxy/router)
sudo pip3 install MAVProxy

# Install DroneKit for Python scripting
sudo pip3 install dronekit dronekit-sitl pymavlink

# Install camera and AI libraries
sudo apt-get install -y python3-opencv
sudo pip3 install opencv-python numpy pillow

# Install networking tools
sudo apt-get install -y socat netcat
```

#### 2. Enable Serial Port on Raspberry Pi

```bash
# Disable serial console (if using GPIO serial)
sudo raspi-config
# Navigate to: Interface Options → Serial Port
# "Would you like a login shell accessible over serial?" → No
# "Would you like the serial port hardware enabled?" → Yes

# Reboot
sudo reboot
```

#### 3. Test Serial Connection

```bash
# Check if APM is connected
ls -l /dev/ttyUSB0  # or /dev/ttyAMA0 for GPIO serial

# Test with MAVProxy
mavproxy.py --master=/dev/ttyUSB0 --baudrate=57600
```

---

## MAVLink Communication Setup

### What is MAVLink?

MAVLink is the communication protocol used by ArduPilot, PX4, and QGroundControl. It defines messages for:
- Telemetry data (position, attitude, sensors)
- Commands (waypoints, mode changes)
- Parameters (configuration settings)

### MAVProxy: The Communication Hub

MAVProxy acts as a router that:
1. Receives MAVLink data from APM 2.8
2. Forwards it to multiple outputs (Ground Station, logging, scripts)
3. Routes commands from Ground Station back to APM

#### Basic MAVProxy Configuration

Create a startup script: `/home/pi/start_mavproxy.sh`

```bash
#!/bin/bash

# MAVProxy startup script for drone telemetry relay

# Configuration
APM_PORT="/dev/ttyUSB0"
APM_BAUD="57600"
GCS_IP="192.168.1.100"  # Your laptop IP address
GCS_PORT="14550"
LOCAL_PORT="14551"

# Start MAVProxy
mavproxy.py \
    --master=${APM_PORT} \
    --baudrate=${APM_BAUD} \
    --out=udp:${GCS_IP}:${GCS_PORT} \
    --out=udp:127.0.0.1:${LOCAL_PORT} \
    --aircraft=drone_logs \
    --daemon
```

Make it executable:
```bash
chmod +x /home/pi/start_mavproxy.sh
```

#### Advanced MAVProxy Script with Logging

```bash
#!/bin/bash

# Advanced MAVProxy with multiple outputs and logging

APM_PORT="/dev/ttyUSB0"
APM_BAUD="57600"
GCS_IP="192.168.1.100"
LOG_DIR="/home/pi/drone_logs"

# Create log directory
mkdir -p ${LOG_DIR}

# Start MAVProxy with multiple outputs
mavproxy.py \
    --master=${APM_PORT} \
    --baudrate=${APM_BAUD} \
    --out=udp:${GCS_IP}:14550 \
    --out=udp:127.0.0.1:14551 \
    --out=udp:127.0.0.1:14552 \
    --aircraft=${LOG_DIR} \
    --console \
    --map \
    --load-module=log \
    --load-module=terrain \
    --load-module=rally \
    --load-module=fence
```

---

## Ground Station Setup

### QGroundControl Configuration

#### 1. Install QGroundControl on Laptop

```bash
# Download from https://qgroundcontrol.com
chmod +x QGroundControl.AppImage
./QGroundControl.AppImage
```

#### 2. Configure Communication Link

In QGroundControl:
1. Click **Q icon** (top left) → **Application Settings**
2. Go to **Comm Links** tab
3. Click **Add** to create new link

**UDP Connection Settings:**
```
Name: Drone via Pi
Type: UDP
Listening Port: 14550
Target Hosts: (leave empty for listening mode)
High Latency: Unchecked
```

4. Click **OK** and **Connect**

#### 3. Alternative: Serial Connection (Direct)

If connecting laptop directly to APM via USB:
```
Name: Direct APM
Type: Serial
Serial Port: /dev/ttyUSB0 (Linux) or COM3 (Windows)
Baud Rate: 57600
```

---

## Complete Python Telemetry System

### Raspberry Pi Telemetry Bridge Script

Save as `/home/pi/telemetry_bridge.py`:

```python
#!/usr/bin/env python3
"""
Complete telemetry bridge for APM 2.8 → Raspberry Pi → Ground Station
Handles bidirectional communication and data logging
"""

from dronekit import connect, VehicleMode, LocationGlobalRelative
from pymavlink import mavutil
import socket
import time
import json
import threading
import logging
from datetime import datetime

# Configuration
APM_CONNECTION = '/dev/ttyUSB0'
APM_BAUD = 57600
GCS_IP = '192.168.1.100'  # Ground station IP
GCS_PORT = 14550
LOCAL_PORT = 14551
LOG_FILE = '/home/pi/drone_logs/telemetry.log'

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

class TelemetryBridge:
    def __init__(self):
        self.vehicle = None
        self.gcs_socket = None
        self.running = False
        self.telemetry_data = {}
        
    def connect_vehicle(self):
        """Connect to APM 2.8"""
        try:
            logging.info(f"Connecting to vehicle on {APM_CONNECTION}")
            self.vehicle = connect(APM_CONNECTION, baud=APM_BAUD, wait_ready=True)
            logging.info("Vehicle connected successfully")
            return True
        except Exception as e:
            logging.error(f"Failed to connect to vehicle: {e}")
            return False
    
    def setup_gcs_socket(self):
        """Setup UDP socket for ground station communication"""
        try:
            self.gcs_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.gcs_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.gcs_socket.bind(('0.0.0.0', LOCAL_PORT))
            self.gcs_socket.settimeout(1.0)
            logging.info(f"GCS socket listening on port {LOCAL_PORT}")
            return True
        except Exception as e:
            logging.error(f"Failed to setup GCS socket: {e}")
            return False
    
    def collect_telemetry(self):
        """Collect telemetry data from vehicle"""
        if not self.vehicle:
            return None
        
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'mode': self.vehicle.mode.name,
                'armed': self.vehicle.armed,
                'location': {
                    'lat': self.vehicle.location.global_relative_frame.lat,
                    'lon': self.vehicle.location.global_relative_frame.lon,
                    'alt': self.vehicle.location.global_relative_frame.alt
                },
                'attitude': {
                    'roll': self.vehicle.attitude.roll,
                    'pitch': self.vehicle.attitude.pitch,
                    'yaw': self.vehicle.attitude.yaw
                },
                'velocity': {
                    'vx': self.vehicle.velocity[0] if self.vehicle.velocity else 0,
                    'vy': self.vehicle.velocity[1] if self.vehicle.velocity else 0,
                    'vz': self.vehicle.velocity[2] if self.vehicle.velocity else 0
                },
                'battery': {
                    'voltage': self.vehicle.battery.voltage,
                    'current': self.vehicle.battery.current,
                    'level': self.vehicle.battery.level
                },
                'gps': {
                    'fix_type': self.vehicle.gps_0.fix_type,
                    'satellites': self.vehicle.gps_0.satellites_visible
                },
                'groundspeed': self.vehicle.groundspeed,
                'airspeed': self.vehicle.airspeed,
                'heading': self.vehicle.heading
            }
            
            self.telemetry_data = data
            return data
            
        except Exception as e:
            logging.error(f"Error collecting telemetry: {e}")
            return None
    
    def send_to_gcs(self, data):
        """Send telemetry data to ground station"""
        if not self.gcs_socket or not data:
            return
        
        try:
            json_data = json.dumps(data).encode('utf-8')
            self.gcs_socket.sendto(json_data, (GCS_IP, GCS_PORT))
        except Exception as e:
            logging.error(f"Error sending to GCS: {e}")
    
    def receive_from_gcs(self):
        """Receive commands from ground station"""
        if not self.gcs_socket:
            return None
        
        try:
            data, addr = self.gcs_socket.recvfrom(4096)
            command = json.loads(data.decode('utf-8'))
            logging.info(f"Received command from GCS: {command}")
            return command
        except socket.timeout:
            return None
        except Exception as e:
            logging.error(f"Error receiving from GCS: {e}")
            return None
    
    def process_command(self, command):
        """Process command from ground station"""
        if not self.vehicle or not command:
            return
        
        try:
            cmd_type = command.get('type')
            
            if cmd_type == 'mode_change':
                mode = command.get('mode')
                logging.info(f"Changing mode to {mode}")
                self.vehicle.mode = VehicleMode(mode)
            
            elif cmd_type == 'arm':
                logging.info("Arming vehicle")
                self.vehicle.armed = True
            
            elif cmd_type == 'disarm':
                logging.info("Disarming vehicle")
                self.vehicle.armed = False
            
            elif cmd_type == 'goto':
                lat = command.get('lat')
                lon = command.get('lon')
                alt = command.get('alt', 10)
                logging.info(f"Going to: {lat}, {lon}, {alt}m")
                location = LocationGlobalRelative(lat, lon, alt)
                self.vehicle.simple_goto(location)
            
            elif cmd_type == 'rtl':
                logging.info("Return to launch")
                self.vehicle.mode = VehicleMode("RTL")
            
            else:
                logging.warning(f"Unknown command type: {cmd_type}")
                
        except Exception as e:
            logging.error(f"Error processing command: {e}")
    
    def telemetry_loop(self):
        """Main telemetry loop"""
        logging.info("Starting telemetry loop")
        
        while self.running:
            # Collect and send telemetry
            data = self.collect_telemetry()
            if data:
                self.send_to_gcs(data)
            
            # Check for commands
            command = self.receive_from_gcs()
            if command:
                self.process_command(command)
            
            time.sleep(0.1)  # 10 Hz update rate
    
    def start(self):
        """Start the telemetry bridge"""
        if not self.connect_vehicle():
            return False
        
        if not self.setup_gcs_socket():
            return False
        
        self.running = True
        
        # Start telemetry loop in separate thread
        telemetry_thread = threading.Thread(target=self.telemetry_loop)
        telemetry_thread.daemon = True
        telemetry_thread.start()
        
        logging.info("Telemetry bridge started")
        return True
    
    def stop(self):
        """Stop the telemetry bridge"""
        logging.info("Stopping telemetry bridge")
        self.running = False
        
        if self.vehicle:
            self.vehicle.close()
        
        if self.gcs_socket:
            self.gcs_socket.close()

def main():
    bridge = TelemetryBridge()
    
    try:
        if bridge.start():
            logging.info("Telemetry bridge running. Press Ctrl+C to stop.")
            while True:
                time.sleep(1)
        else:
            logging.error("Failed to start telemetry bridge")
    
    except KeyboardInterrupt:
        logging.info("Keyboard interrupt received")
    
    finally:
        bridge.stop()
        logging.info("Telemetry bridge stopped")

if __name__ == "__main__":
    main()
```

---

## Ground Station Python Client

Save on your laptop as `ground_station_client.py`:

```python
#!/usr/bin/env python3
"""
Ground station client for receiving telemetry and sending commands
"""

import socket
import json
import threading
import time
from datetime import datetime

# Configuration
PI_IP = '192.168.1.50'  # Raspberry Pi IP
PI_PORT = 14551
LOCAL_PORT = 14550

class GroundStationClient:
    def __init__(self):
        self.socket = None
        self.running = False
        self.latest_telemetry = {}
    
    def setup_socket(self):
        """Setup UDP socket"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind(('0.0.0.0', LOCAL_PORT))
            self.socket.settimeout(1.0)
            print(f"Listening on port {LOCAL_PORT}")
            return True
        except Exception as e:
            print(f"Socket setup failed: {e}")
            return False
    
    def receive_telemetry(self):
        """Receive telemetry from Pi"""
        while self.running:
            try:
                data, addr = self.socket.recvfrom(4096)
                telemetry = json.loads(data.decode('utf-8'))
                self.latest_telemetry = telemetry
                self.display_telemetry(telemetry)
            except socket.timeout:
                continue
            except Exception as e:
                print(f"Error receiving: {e}")
    
    def display_telemetry(self, data):
        """Display telemetry data"""
        print("\n" + "="*50)
        print(f"Time: {data.get('timestamp')}")
        print(f"Mode: {data.get('mode')} | Armed: {data.get('armed')}")
        
        loc = data.get('location', {})
        print(f"Position: {loc.get('lat'):.6f}, {loc.get('lon'):.6f}, {loc.get('alt'):.1f}m")
        
        att = data.get('attitude', {})
        print(f"Attitude: R:{att.get('roll'):.2f} P:{att.get('pitch'):.2f} Y:{att.get('yaw'):.2f}")
        
        batt = data.get('battery', {})
        print(f"Battery: {batt.get('voltage'):.2f}V, {batt.get('level')}%")
        
        gps = data.get('gps', {})
        print(f"GPS: Fix:{gps.get('fix_type')} Sats:{gps.get('satellites')}")
        print("="*50)
    
    def send_command(self, command):
        """Send command to Pi"""
        try:
            json_data = json.dumps(command).encode('utf-8')
            self.socket.sendto(json_data, (PI_IP, PI_PORT))
            print(f"Command sent: {command}")
        except Exception as e:
            print(f"Error sending command: {e}")
    
    def command_interface(self):
        """Interactive command interface"""
        print("\nAvailable commands:")
        print("1. arm - Arm the drone")
        print("2. disarm - Disarm the drone")
        print("3. mode <MODE> - Change flight mode")
        print("4. goto <lat> <lon> <alt> - Go to location")
        print("5. rtl - Return to launch")
        print("6. quit - Exit")
        
        while self.running:
            try:
                cmd_input = input("\nEnter command: ").strip().split()
                
                if not cmd_input:
                    continue
                
                cmd = cmd_input[0].lower()
                
                if cmd == 'quit':
                    self.running = False
                    break
                
                elif cmd == 'arm':
                    self.send_command({'type': 'arm'})
                
                elif cmd == 'disarm':
                    self.send_command({'type': 'disarm'})
                
                elif cmd == 'mode' and len(cmd_input) > 1:
                    self.send_command({'type': 'mode_change', 'mode': cmd_input[1].upper()})
                
                elif cmd == 'goto' and len(cmd_input) >= 4:
                    self.send_command({
                        'type': 'goto',
                        'lat': float(cmd_input[1]),
                        'lon': float(cmd_input[2]),
                        'alt': float(cmd_input[3])
                    })
                
                elif cmd == 'rtl':
                    self.send_command({'type': 'rtl'})
                
                else:
                    print("Invalid command")
            
            except KeyboardInterrupt:
                self.running = False
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def start(self):
        """Start ground station client"""
        if not self.setup_socket():
            return False
        
        self.running = True
        
        # Start telemetry receiver thread
        rx_thread = threading.Thread(target=self.receive_telemetry)
        rx_thread.daemon = True
        rx_thread.start()
        
        # Start command interface
        self.command_interface()
        
        return True
    
    def stop(self):
        """Stop client"""
        self.running = False
        if self.socket:
            self.socket.close()

def main():
    client = GroundStationClient()
    
    try:
        client.start()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        client.stop()

if __name__ == "__main__":
    main()
```

---

## Auto-Start on Boot

### Systemd Service for Raspberry Pi

Create `/etc/systemd/system/drone-telemetry.service`:

```ini
[Unit]
Description=Drone Telemetry Bridge
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi
ExecStart=/usr/bin/python3 /home/pi/telemetry_bridge.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable drone-telemetry.service
sudo systemctl start drone-telemetry.service
sudo systemctl status drone-telemetry.service
```

---

## Network Configuration

### WiFi Hotspot on Raspberry Pi

For field operations, configure Pi as WiFi access point:

```bash
sudo apt-get install -y hostapd dnsmasq

# Configure hostapd
sudo nano /etc/hostapd/hostapd.conf
```

Add:
```
interface=wlan0
driver=nl80211
ssid=DroneControl
hw_mode=g
channel=7
wmm_enabled=0
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_passphrase=YourPassword123
wpa_key_mgmt=WPA-PSK
wpa_pairwise=TKIP
rsn_pairwise=CCMP
```

### 4G/5G Connection (Optional)

For long-range operations, use USB 4G modem on Pi:

```bash
sudo apt-get install -y ppp usb-modeswitch

# Configure PPP connection
# Follow your modem manufacturer's instructions
```

---

## Testing the Complete System

### Step 1: Test on Bench
1. Connect APM to Pi via serial
2. Power on both devices
3. Run telemetry bridge on Pi
4. Run ground station client on laptop
5. Verify data flow in both directions

### Step 2: Test in Simulation
1. Use SITL instead of real APM
2. Verify all commands work
3. Test mission scripts

### Step 3: Field Test
1. Start with short-range WiFi
2. Monitor telemetry continuously
3. Test manual commands before autonomous missions
4. Always have RC transmitter ready for manual override

---

## Troubleshooting

### No Data from APM
```bash
# Check serial connection
ls -l /dev/ttyUSB0
sudo chmod 666 /dev/ttyUSB0

# Test with screen
screen /dev/ttyUSB0 57600

# Check MAVLink traffic
mavproxy.py --master=/dev/ttyUSB0 --baudrate=57600
```

### No Connection to Ground Station
```bash
# Check network
ping 192.168.1.100

# Check firewall
sudo ufw allow 14550/udp
sudo ufw allow 14551/udp

# Test UDP
nc -u 192.168.1.100 14550
```

### High Latency
- Reduce telemetry rate in APM parameters
- Use wired connection for testing
- Check WiFi signal strength

---

## Summary

You now have a complete bidirectional telemetry system:
- APM 2.8 sends telemetry to Pi via serial
- Pi forwards to Ground Station via UDP
- Ground Station sends commands back through Pi to APM
- All data is logged for analysis
- System auto-starts on boot

This architecture supports both autonomous missions and manual control from the ground station.
