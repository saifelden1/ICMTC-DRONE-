# Complete Simulation and Testing Guide

## Overview

This guide walks you through simulating your drone missions using ArduPilot SITL (Software In The Loop), Gazebo, and QGroundControl before flying with real hardware.

---

## Why Simulate First?

- Test missions without risk to hardware
- Debug scripts and logic
- Verify waypoint accuracy
- Test communication architecture
- Practice emergency procedures
- Validate AI/camera detection algorithms

---

## Simulation Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│  ArduPilot SITL │◄───────►│   MAVProxy       │◄───────►│ QGroundControl  │
│  (Virtual APM)  │  MAVLink│   (Router)       │  UDP    │  (Ground Station│
└─────────────────┘         └──────────────────┘         └─────────────────┘
        ▲                            ▲
        │                            │
        │                            ▼
        │                    ┌──────────────────┐
        │                    │  Python Scripts  │
        │                    │  (DroneKit)      │
        │                    └──────────────────┘
        │
        ▼
┌─────────────────┐
│     Gazebo      │
│  (3D Physics)   │
└─────────────────┘
```

---

## Part 1: Basic SITL Setup (No Gazebo)

### Installation on Ubuntu/Debian

```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y git python3-pip python3-dev

# Install MAVProxy
sudo pip3 install MAVProxy

# Clone ArduPilot
cd ~
git clone https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git submodule update --init --recursive

# Install prerequisites
Tools/environment_install/install-prereqs-ubuntu.sh -y

# Reload profile
. ~/.profile

# Build ArduCopter
cd ~/ardupilot/ArduCopter
make clean
```

### Starting Basic SITL

```bash
cd ~/ardupilot/ArduCopter

# Start SITL with console and map
sim_vehicle.py --map --console

# Or specify location (example: San Francisco)
sim_vehicle.py --map --console -L CMAC

# Available locations: CMAC, KSFO, KBAY, etc.
# Or custom: --home=LAT,LON,ALT,HEADING
```

### SITL Console Commands

Once SITL starts, you'll see a MAVProxy console:

```bash
# Arm the drone
arm throttle

# Set mode
mode GUIDED

# Takeoff to 10m
takeoff 10

# Go to location (relative to home)
guided FORWARD 50  # 50m forward
guided RIGHT 30    # 30m right

# Return to launch
mode RTL

# Land
mode LAND

# Disarm
disarm
```

---

## Part 2: SITL with QGroundControl

### Step 1: Install QGroundControl

```bash
# Download latest AppImage
cd ~/Downloads
wget https://d176tv9ibo4jno.cloudfront.net/latest/QGroundControl.AppImage

# Make executable
chmod +x QGroundControl.AppImage

# Run
./QGroundControl.AppImage
```

### Step 2: Start SITL for QGC

```bash
# Terminal 1: Start SITL
cd ~/ardupilot/ArduCopter
sim_vehicle.py --map --console --out=udp:127.0.0.1:14550

# The --out parameter sends MAVLink to QGC on port 14550
```

### Step 3: Connect QGroundControl

1. Launch QGroundControl
2. It should auto-connect to SITL
3. You'll see the virtual drone on the map

### Step 4: Create and Upload Mission

1. Click **Plan** view in QGC
2. Click on map to add waypoints
3. Configure each waypoint:
   - Altitude
   - Speed
   - Actions (camera trigger, servo, etc.)
4. Click **Upload** to send to SITL
5. Switch to **Fly** view
6. Arm and start mission

---

## Part 3: Testing Your Python Scripts with SITL

### Mission 1 Test Script

```python
#!/usr/bin/env python3
"""
Test Mission 1 with SITL
"""

from dronekit import connect, VehicleMode, LocationGlobalRelative
import time

# Connect to SITL
print("Connecting to SITL...")
vehicle = connect('127.0.0.1:14550', wait_ready=True)

print(f"Connected! Mode: {vehicle.mode.name}")
print(f"Location: {vehicle.location.global_relative_frame}")

# Define test waypoints (near SITL default location)
home_lat = vehicle.location.global_relative_frame.lat
home_lon = vehicle.location.global_relative_frame.lon

waypoints = [
    LocationGlobalRelative(home_lat + 0.0001, home_lon, 10),
    LocationGlobalRelative(home_lat + 0.0001, home_lon + 0.0001, 10),
    LocationGlobalRelative(home_lat, home_lon + 0.0001, 10),
    LocationGlobalRelative(home_lat, home_lon, 10)
]

def arm_and_takeoff(altitude):
    print("Arming...")
    vehicle.mode = VehicleMode("GUIDED")
    vehicle.armed = True
    
    while not vehicle.armed:
        print("Waiting for arming...")
        time.sleep(1)
    
    print("Taking off...")
    vehicle.simple_takeoff(altitude)
    
    while vehicle.location.global_relative_frame.alt < altitude * 0.95:
        print(f"Altitude: {vehicle.location.global_relative_frame.alt:.1f}m")
        time.sleep(1)

def goto_waypoint(location):
    print(f"Going to: {location.lat}, {location.lon}")
    vehicle.simple_goto(location)
    
    # Wait until close to waypoint
    while True:
        current = vehicle.location.global_relative_frame
        distance = get_distance(current, location)
        print(f"Distance: {distance:.1f}m")
        
        if distance < 2:
            break
        time.sleep(1)

def get_distance(loc1, loc2):
    import math
    dlat = loc2.lat - loc1.lat
    dlon = loc2.lon - loc1.lon
    return math.sqrt(dlat**2 + dlon**2) * 1.113195e5

# Execute mission
try:
    arm_and_takeoff(10)
    
    for i, wp in enumerate(waypoints):
        print(f"\n--- Waypoint {i+1} ---")
        goto_waypoint(wp)
        time.sleep(2)
    
    print("\nReturning to launch...")
    vehicle.mode = VehicleMode("RTL")
    
    while vehicle.mode.name == "RTL":
        print(f"Altitude: {vehicle.location.global_relative_frame.alt:.1f}m")
        time.sleep(2)
    
    print("Mission complete!")

finally:
    vehicle.close()
```

Run it:
```bash
python3 test_mission1_sitl.py
```

---

## Part 4: SITL with Gazebo (3D Visualization)

### Installation

```bash
# Install Gazebo
sudo apt-get install -y gazebo11 libgazebo11-dev

# Install ArduPilot Gazebo plugin
cd ~
git clone https://github.com/khancyr/ardupilot_gazebo
cd ardupilot_gazebo
mkdir build && cd build
cmake ..
make -j4
sudo make install

# Set environment variables
echo 'export GAZEBO_MODEL_PATH=~/ardupilot_gazebo/models:${GAZEBO_MODEL_PATH}' >> ~/.bashrc
echo 'export GAZEBO_RESOURCE_PATH=~/ardupilot_gazebo/worlds:${GAZEBO_RESOURCE_PATH}' >> ~/.bashrc
source ~/.bashrc
```

### Starting SITL with Gazebo

```bash
# Terminal 1: Start Gazebo
cd ~/ardupilot_gazebo/worlds
gazebo --verbose iris_arducopter_runway.world

# Terminal 2: Start SITL
cd ~/ardupilot/ArduCopter
sim_vehicle.py -v ArduCopter -f gazebo-iris --console --map

# Terminal 3: Start QGroundControl (optional)
./QGroundControl.AppImage
```

You should now see:
- Gazebo window with 3D drone model
- MAVProxy console
- QGroundControl (if started)

### Gazebo Controls

- Mouse: Rotate view
- Scroll: Zoom
- Shift + Mouse: Pan
- Ctrl + R: Reset world

---

## Part 5: Testing Camera and AI Detection in Simulation

### Simulated Camera Feed

Create `test_camera_simulation.py`:

```python
#!/usr/bin/env python3
"""
Simulate camera detection for Mission 2
"""

import cv2
import numpy as np
from dronekit import connect, VehicleMode, LocationGlobalRelative
import time

# Connect to SITL
vehicle = connect('127.0.0.1:14550', wait_ready=True)

class SimulatedCamera:
    """Simulates camera with flag detection"""
    
    def __init__(self):
        self.flag_locations = [
            (0.0001, 0.0001),  # Lat/Lon offsets where flags are
        ]
    
    def detect_flag(self, current_location):
        """Check if drone is near a flag location"""
        for flag_lat, flag_lon in self.flag_locations:
            # Calculate distance to flag
            dlat = abs(current_location.lat - (vehicle.home_location.lat + flag_lat))
            dlon = abs(current_location.lon - (vehicle.home_location.lon + flag_lon))
            distance = np.sqrt(dlat**2 + dlon**2) * 1.113195e5
            
            if distance < 5:  # Within 5 meters
                print(f"FLAG DETECTED at distance {distance:.1f}m!")
                return True
        
        return False

def arm_and_takeoff(altitude):
    print("Arming and taking off...")
    vehicle.mode = VehicleMode("GUIDED")
    vehicle.armed = True
    
    while not vehicle.armed:
        time.sleep(1)
    
    vehicle.simple_takeoff(altitude)
    
    while vehicle.location.global_relative_frame.alt < altitude * 0.95:
        time.sleep(1)

def scan_waypoints():
    """Scan waypoints for flag"""
    camera = SimulatedCamera()
    
    # Define scan waypoints
    home_lat = vehicle.location.global_relative_frame.lat
    home_lon = vehicle.location.global_relative_frame.lon
    
    waypoints = [
        LocationGlobalRelative(home_lat + 0.0001, home_lon, 15),
        LocationGlobalRelative(home_lat + 0.0001, home_lon + 0.0001, 15),
        LocationGlobalRelative(home_lat, home_lon + 0.0001, 15),
        LocationGlobalRelative(home_lat, home_lon, 15)
    ]
    
    for i, wp in enumerate(waypoints):
        print(f"\n--- Scanning Waypoint {i+1} ---")
        vehicle.simple_goto(wp)
        
        # Wait to reach waypoint
        while True:
            current = vehicle.location.global_relative_frame
            dlat = wp.lat - current.lat
            dlon = wp.lon - current.lon
            distance = np.sqrt(dlat**2 + dlon**2) * 1.113195e5
            
            if distance < 2:
                break
            time.sleep(1)
        
        # Hover and scan
        print("Hovering for scan...")
        time.sleep(2)
        
        # Check for flag
        if camera.detect_flag(vehicle.location.global_relative_frame):
            print("FLAG FOUND! Landing to drop payload...")
            vehicle.mode = VehicleMode("LAND")
            
            while vehicle.armed:
                time.sleep(1)
            
            print("Payload dropped!")
            time.sleep(3)
            
            # Takeoff and return
            arm_and_takeoff(15)
            vehicle.mode = VehicleMode("RTL")
            return
    
    print("No flag found. Returning to launch.")
    vehicle.mode = VehicleMode("RTL")

# Execute
try:
    arm_and_takeoff(15)
    scan_waypoints()
    
    while vehicle.mode.name == "RTL":
        time.sleep(2)
    
    print("Mission complete!")

finally:
    vehicle.close()
```

---

## Part 6: Multi-Instance SITL (Simulate Multiple Drones)

```bash
# Start first drone
cd ~/ardupilot/ArduCopter
sim_vehicle.py -I0 --out=udp:127.0.0.1:14550

# Start second drone (new terminal)
sim_vehicle.py -I1 --out=udp:127.0.0.1:14560

# Connect with DroneKit
# Drone 1: connect('127.0.0.1:14550')
# Drone 2: connect('127.0.0.1:14560')
```

---

## Part 7: Testing Telemetry Bridge in Simulation

### Simulated Raspberry Pi Bridge

```python
#!/usr/bin/env python3
"""
Test telemetry bridge with SITL
"""

from dronekit import connect
import socket
import json
import time
import threading

# Connect to SITL
vehicle = connect('127.0.0.1:14550', wait_ready=True)

# Setup UDP socket for ground station
gcs_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
GCS_IP = '127.0.0.1'
GCS_PORT = 14560

def send_telemetry():
    """Send telemetry to ground station"""
    while True:
        data = {
            'mode': vehicle.mode.name,
            'armed': vehicle.armed,
            'lat': vehicle.location.global_relative_frame.lat,
            'lon': vehicle.location.global_relative_frame.lon,
            'alt': vehicle.location.global_relative_frame.alt,
            'battery': vehicle.battery.voltage
        }
        
        json_data = json.dumps(data).encode('utf-8')
        gcs_socket.sendto(json_data, (GCS_IP, GCS_PORT))
        
        print(f"Sent: {data}")
        time.sleep(1)

# Start telemetry thread
thread = threading.Thread(target=send_telemetry)
thread.daemon = True
thread.start()

# Keep running
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    vehicle.close()
```

### Ground Station Receiver

```python
#!/usr/bin/env python3
"""
Receive telemetry from simulated bridge
"""

import socket
import json

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('0.0.0.0', 14560))

print("Listening for telemetry...")

while True:
    data, addr = sock.recvfrom(4096)
    telemetry = json.loads(data.decode('utf-8'))
    print(f"\nReceived from {addr}:")
    print(f"  Mode: {telemetry['mode']}")
    print(f"  Armed: {telemetry['armed']}")
    print(f"  Position: {telemetry['lat']:.6f}, {telemetry['lon']:.6f}, {telemetry['alt']:.1f}m")
    print(f"  Battery: {telemetry['battery']:.2f}V")
```

---

## Part 8: Automated Testing Script

Create `run_full_simulation.sh`:

```bash
#!/bin/bash

# Complete simulation test script

echo "Starting ArduPilot SITL simulation..."

# Kill any existing instances
pkill -f sim_vehicle.py
pkill -f QGroundControl

# Start SITL
cd ~/ardupilot/ArduCopter
gnome-terminal -- bash -c "sim_vehicle.py --map --console --out=udp:127.0.0.1:14550; exec bash"

# Wait for SITL to start
sleep 10

# Start QGroundControl
gnome-terminal -- bash -c "~/Downloads/QGroundControl.AppImage; exec bash"

# Wait for QGC to connect
sleep 5

# Run test mission
echo "Running test mission..."
python3 test_mission1_sitl.py

echo "Simulation complete!"
```

Make executable:
```bash
chmod +x run_full_simulation.sh
./run_full_simulation.sh
```

---

## Part 9: Debugging and Troubleshooting

### Enable Verbose Logging

```bash
# Start SITL with debug output
sim_vehicle.py --map --console -v ArduCopter --debug

# In MAVProxy console
set streamrate -1
```

### Check MAVLink Messages

```python
from dronekit import connect

vehicle = connect('127.0.0.1:14550', wait_ready=True)

# Add message listener
@vehicle.on_message('*')
def listener(self, name, message):
    print(f'{name}: {message}')

# Keep running
import time
while True:
    time.sleep(1)
```

### Common Issues

**SITL won't start:**
```bash
# Clean build
cd ~/ardupilot/ArduCopter
make clean
./waf distclean
./waf configure --board sitl
./waf copter
```

**QGC won't connect:**
```bash
# Check firewall
sudo ufw allow 14550/udp

# Test connection
nc -u 127.0.0.1 14550
```

**Python script can't connect:**
```bash
# Check port
netstat -an | grep 14550

# Try different connection string
vehicle = connect('tcp:127.0.0.1:5760', wait_ready=True)
```

---

## Part 10: Transition to Real Hardware

### Pre-Flight Checklist

1. ✓ All missions tested in SITL
2. ✓ Telemetry bridge tested
3. ✓ Ground station communication verified
4. ✓ Emergency procedures practiced
5. ✓ Battery fully charged
6. ✓ GPS lock acquired (>6 satellites)
7. ✓ Compass calibrated
8. ✓ RC transmitter ready for manual override
9. ✓ Payload mechanism tested
10. ✓ Flight area clear

### First Real Flight

1. Start with manual RC flight
2. Test GUIDED mode with simple commands
3. Upload simple mission (2-3 waypoints)
4. Monitor telemetry continuously
5. Be ready to switch to manual mode

---

## Summary

You now have a complete simulation environment to:
- Test both missions safely
- Debug Python scripts
- Verify telemetry communication
- Practice emergency procedures
- Validate AI detection logic

Always simulate first, then fly!
