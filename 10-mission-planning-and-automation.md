# Mission Planning and Automation Guide

## Overview
This guide covers two autonomous drone missions using APM 2.8, Raspberry Pi, and ground station communication:
- **Mission 1**: Waypoint navigation with payload drop and return
- **Mission 2**: Waypoint scanning with camera-based flag detection and payload drop

---

## Mission 1: Waypoint Navigation with Payload Drop

### Mission Profile
1. Auto takeoff to specified altitude (e.g., 10m)
2. Navigate through 4 waypoints
3. Land at waypoint 4 to drop payload
4. Takeoff again
5. Navigate back through the same 4 waypoints in reverse
6. Land at original takeoff point

### QGroundControl Mission Setup

#### Step 1: Create Mission in QGC
1. Open QGroundControl
2. Go to **Plan View** (top toolbar)
3. Click **File > New Plan**
4. Set home position by clicking on map

#### Step 2: Add Mission Items
```
Item 1: TAKEOFF
- Altitude: 10m
- Pitch: 0°
- Yaw: 0°

Item 2: WAYPOINT 1
- Latitude: [your_lat_1]
- Longitude: [your_lon_1]
- Altitude: 10m
- Acceptance Radius: 2m

Item 3: WAYPOINT 2
- Latitude: [your_lat_2]
- Longitude: [your_lon_2]
- Altitude: 10m
- Acceptance Radius: 2m

Item 4: WAYPOINT 3
- Latitude: [your_lat_3]
- Longitude: [your_lon_3]
- Altitude: 10m
- Acceptance Radius: 2m

Item 5: WAYPOINT 4 (Drop Zone)
- Latitude: [your_lat_4]
- Longitude: [your_lon_4]
- Altitude: 10m
- Acceptance Radius: 2m

Item 6: LAND
- Latitude: [your_lat_4]
- Longitude: [your_lon_4]
- Altitude: 0m
- Abort Alt: 0m

Item 7: DO_SET_SERVO (Payload Release)
- Servo Number: 9
- PWM: 1900 (adjust for your servo)

Item 8: DELAY
- Time: 3 seconds (wait for payload drop)

Item 9: TAKEOFF
- Altitude: 10m

Item 10: WAYPOINT 3 (Return)
- Same coordinates as Item 4

Item 11: WAYPOINT 2 (Return)
- Same coordinates as Item 3

Item 12: WAYPOINT 1 (Return)
- Same coordinates as Item 2

Item 13: RETURN TO LAUNCH (RTL)
- Or use LAND at home position
```

#### Step 3: Save Mission
1. Click **File > Save Plan As**
2. Save as `mission1_waypoint_drop.plan`
3. Upload to drone: Click **Upload** button

---

## Mission 2: Camera Scanning with Flag Detection

### Mission Profile
1. Auto takeoff to scanning altitude (e.g., 15m)
2. Navigate through 4 waypoints
3. At each waypoint, trigger camera and run AI detection
4. If flag detected, land and drop payload
5. Return to launch point

### QGroundControl Mission Setup

#### Step 1: Create Scanning Mission
```
Item 1: TAKEOFF
- Altitude: 15m

Item 2: WAYPOINT 1 (Scan Point)
- Altitude: 15m
- Loiter Time: 5 seconds (for camera capture)

Item 3: DO_DIGICAM_CONTROL (Trigger Camera)
- Session: 1
- Zoom: 0
- Focus: 0
- Shoot: 1

Item 4: WAYPOINT 2 (Scan Point)
- Altitude: 15m
- Loiter Time: 5 seconds

Item 5: DO_DIGICAM_CONTROL
- Shoot: 1

Item 6: WAYPOINT 3 (Scan Point)
- Altitude: 15m
- Loiter Time: 5 seconds

Item 7: DO_DIGICAM_CONTROL
- Shoot: 1

Item 8: WAYPOINT 4 (Scan Point)
- Altitude: 15m
- Loiter Time: 5 seconds

Item 9: DO_DIGICAM_CONTROL
- Shoot: 1

Item 10: RETURN TO LAUNCH
```

### Python Script for Mission 2 with AI Detection

This script runs on the Raspberry Pi and controls the mission with real-time flag detection:

```python
#!/usr/bin/env python3
"""
Mission 2: Autonomous waypoint scanning with flag detection
Requires: dronekit, opencv-python, numpy
"""

from dronekit import connect, VehicleMode, LocationGlobalRelative, Command
from pymavlink import mavutil
import time
import cv2
import numpy as np
import threading

# Connection string for APM 2.8 via serial
CONNECTION_STRING = '/dev/ttyUSB0'  # Adjust for your setup
BAUD_RATE = 57600

# Mission parameters
TAKEOFF_ALTITUDE = 15  # meters
WAYPOINTS = [
    LocationGlobalRelative(-35.361354, 149.165218, 15),
    LocationGlobalRelative(-35.361854, 149.165218, 15),
    LocationGlobalRelative(-35.361854, 149.165718, 15),
    LocationGlobalRelative(-35.361354, 149.165718, 15)
]

# Flag detection parameters
FLAG_DETECTED = False
DETECTION_CONFIDENCE_THRESHOLD = 0.7

class FlagDetector:
    """Simple color-based flag detector (replace with your AI model)"""
    
    def __init__(self):
        self.camera = cv2.VideoCapture(0)
        # Define flag color range (example: red flag)
        self.lower_red = np.array([0, 120, 70])
        self.upper_red = np.array([10, 255, 255])
    
    def detect_flag(self):
        """Capture image and detect flag"""
        ret, frame = self.camera.read()
        if not ret:
            return False
        
        # Convert to HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create mask for red color
        mask = cv2.inRange(hsv, self.lower_red, self.upper_red)
        
        # Calculate percentage of red pixels
        red_percentage = (cv2.countNonZero(mask) / (frame.shape[0] * frame.shape[1])) * 100
        
        # If more than 5% of image is red, flag detected
        if red_percentage > 5:
            print(f"Flag detected! Red percentage: {red_percentage:.2f}%")
            return True
        
        return False
    
    def release(self):
        self.camera.release()

def connect_vehicle():
    """Connect to the drone"""
    print(f"Connecting to vehicle on {CONNECTION_STRING}")
    vehicle = connect(CONNECTION_STRING, baud=BAUD_RATE, wait_ready=True)
    print("Vehicle connected!")
    return vehicle

def arm_and_takeoff(vehicle, target_altitude):
    """Arm vehicle and takeoff to target altitude"""
    print("Pre-arm checks...")
    while not vehicle.is_armable:
        print("Waiting for vehicle to initialize...")
        time.sleep(1)
    
    print("Arming motors")
    vehicle.mode = VehicleMode("GUIDED")
    vehicle.armed = True
    
    while not vehicle.armed:
        print("Waiting for arming...")
        time.sleep(1)
    
    print("Taking off!")
    vehicle.simple_takeoff(target_altitude)
    
    # Wait to reach target altitude
    while True:
        current_altitude = vehicle.location.global_relative_frame.alt
        print(f"Altitude: {current_altitude:.1f}m")
        
        if current_altitude >= target_altitude * 0.95:
            print("Target altitude reached")
            break
        time.sleep(1)

def goto_waypoint(vehicle, location, timeout=60):
    """Navigate to waypoint"""
    print(f"Going to waypoint: {location.lat}, {location.lon}, {location.alt}m")
    vehicle.simple_goto(location)
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        current_location = vehicle.location.global_relative_frame
        distance = get_distance_metres(current_location, location)
        
        print(f"Distance to waypoint: {distance:.1f}m")
        
        if distance < 2:  # Within 2 meters
            print("Waypoint reached")
            return True
        
        time.sleep(1)
    
    print("Timeout reaching waypoint")
    return False

def get_distance_metres(location1, location2):
    """Calculate distance between two locations"""
    dlat = location2.lat - location1.lat
    dlong = location2.lon - location1.lon
    return np.sqrt((dlat*dlat) + (dlong*dlong)) * 1.113195e5

def drop_payload(vehicle):
    """Trigger servo to drop payload"""
    print("Dropping payload...")
    
    # Send MAVLink command to set servo
    msg = vehicle.message_factory.command_long_encode(
        0, 0,
        mavutil.mavlink.MAV_CMD_DO_SET_SERVO,
        0,
        9,      # Servo number
        1900,   # PWM value (adjust for your servo)
        0, 0, 0, 0, 0
    )
    vehicle.send_mavlink(msg)
    time.sleep(2)
    
    # Reset servo
    msg = vehicle.message_factory.command_long_encode(
        0, 0,
        mavutil.mavlink.MAV_CMD_DO_SET_SERVO,
        0,
        9,
        1100,
        0, 0, 0, 0, 0
    )
    vehicle.send_mavlink(msg)
    print("Payload dropped")

def land_vehicle(vehicle):
    """Land the vehicle"""
    print("Landing...")
    vehicle.mode = VehicleMode("LAND")
    
    while vehicle.armed:
        altitude = vehicle.location.global_relative_frame.alt
        print(f"Altitude: {altitude:.1f}m")
        time.sleep(1)
    
    print("Landed and disarmed")

def return_to_launch(vehicle):
    """Return to launch point"""
    print("Returning to launch...")
    vehicle.mode = VehicleMode("RTL")
    
    while vehicle.mode.name == "RTL":
        altitude = vehicle.location.global_relative_frame.alt
        print(f"Altitude: {altitude:.1f}m")
        time.sleep(2)
    
    print("Returned to launch")

def execute_mission_2():
    """Execute Mission 2: Scanning with flag detection"""
    global FLAG_DETECTED
    
    # Connect to vehicle
    vehicle = connect_vehicle()
    
    # Initialize flag detector
    detector = FlagDetector()
    
    try:
        # Takeoff
        arm_and_takeoff(vehicle, TAKEOFF_ALTITUDE)
        
        # Navigate through waypoints and scan
        for i, waypoint in enumerate(WAYPOINTS):
            print(f"\n--- Waypoint {i+1} ---")
            
            # Go to waypoint
            goto_waypoint(vehicle, waypoint)
            
            # Hover and scan
            print("Hovering for scan...")
            time.sleep(2)
            
            # Check for flag
            if detector.detect_flag():
                FLAG_DETECTED = True
                print("FLAG FOUND! Initiating landing and payload drop...")
                
                # Land at current position
                land_vehicle(vehicle)
                
                # Drop payload
                drop_payload(vehicle)
                
                # Wait a bit
                time.sleep(3)
                
                # Takeoff again
                arm_and_takeoff(vehicle, TAKEOFF_ALTITUDE)
                
                # Return to launch
                return_to_launch(vehicle)
                break
            else:
                print("No flag detected, continuing...")
        
        # If no flag found, return to launch
        if not FLAG_DETECTED:
            print("\nMission complete. No flag detected.")
            return_to_launch(vehicle)
    
    finally:
        detector.release()
        vehicle.close()
        print("Mission ended")

if __name__ == "__main__":
    execute_mission_2()
```

---

## Simulation Setup with Gazebo and QGroundControl

### Prerequisites
```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-dev
pip3 install dronekit pymavlink opencv-python numpy

# Install ArduPilot SITL
cd ~
git clone https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git submodule update --init --recursive
./Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile
```

### Launch Simulation

#### Terminal 1: Start ArduPilot SITL
```bash
cd ~/ardupilot/ArduCopter
sim_vehicle.py --map --console
```

#### Terminal 2: Start QGroundControl
```bash
./QGroundControl.AppImage
```

#### Terminal 3: Run Mission Script
```bash
python3 mission2_flag_detection.py
```

### Testing in Simulation
1. SITL will create a virtual drone at default location
2. QGroundControl will auto-connect to SITL
3. Load your mission plan in QGC
4. Run the Python script to execute autonomous mission
5. Monitor telemetry in QGC and console output

---

## Mission 1 Python Script

```python
#!/usr/bin/env python3
"""
Mission 1: Waypoint navigation with payload drop and return
"""

from dronekit import connect, VehicleMode, LocationGlobalRelative
from pymavlink import mavutil
import time
import numpy as np

CONNECTION_STRING = '/dev/ttyUSB0'
BAUD_RATE = 57600
TAKEOFF_ALTITUDE = 10

# Define waypoints
WAYPOINTS = [
    LocationGlobalRelative(-35.361354, 149.165218, 10),  # WP1
    LocationGlobalRelative(-35.361854, 149.165218, 10),  # WP2
    LocationGlobalRelative(-35.361854, 149.165718, 10),  # WP3
    LocationGlobalRelative(-35.361354, 149.165718, 10)   # WP4 (drop zone)
]

def connect_vehicle():
    print(f"Connecting to vehicle on {CONNECTION_STRING}")
    vehicle = connect(CONNECTION_STRING, baud=BAUD_RATE, wait_ready=True)
    print("Vehicle connected!")
    return vehicle

def arm_and_takeoff(vehicle, target_altitude):
    print("Pre-arm checks...")
    while not vehicle.is_armable:
        print("Waiting for vehicle to initialize...")
        time.sleep(1)
    
    print("Arming motors")
    vehicle.mode = VehicleMode("GUIDED")
    vehicle.armed = True
    
    while not vehicle.armed:
        print("Waiting for arming...")
        time.sleep(1)
    
    print("Taking off!")
    vehicle.simple_takeoff(target_altitude)
    
    while True:
        current_altitude = vehicle.location.global_relative_frame.alt
        print(f"Altitude: {current_altitude:.1f}m")
        
        if current_altitude >= target_altitude * 0.95:
            print("Target altitude reached")
            break
        time.sleep(1)

def goto_waypoint(vehicle, location):
    print(f"Going to: {location.lat}, {location.lon}, {location.alt}m")
    vehicle.simple_goto(location)
    
    while True:
        current = vehicle.location.global_relative_frame
        distance = get_distance_metres(current, location)
        print(f"Distance: {distance:.1f}m")
        
        if distance < 2:
            print("Waypoint reached")
            break
        time.sleep(1)

def get_distance_metres(loc1, loc2):
    dlat = loc2.lat - loc1.lat
    dlong = loc2.lon - loc1.lon
    return np.sqrt((dlat*dlat) + (dlong*dlong)) * 1.113195e5

def drop_payload(vehicle):
    print("Dropping payload...")
    msg = vehicle.message_factory.command_long_encode(
        0, 0, mavutil.mavlink.MAV_CMD_DO_SET_SERVO, 0,
        9, 1900, 0, 0, 0, 0, 0
    )
    vehicle.send_mavlink(msg)
    time.sleep(2)
    
    msg = vehicle.message_factory.command_long_encode(
        0, 0, mavutil.mavlink.MAV_CMD_DO_SET_SERVO, 0,
        9, 1100, 0, 0, 0, 0, 0
    )
    vehicle.send_mavlink(msg)
    print("Payload dropped")

def land_vehicle(vehicle):
    print("Landing...")
    vehicle.mode = VehicleMode("LAND")
    while vehicle.armed:
        print(f"Altitude: {vehicle.location.global_relative_frame.alt:.1f}m")
        time.sleep(1)
    print("Landed")

def execute_mission_1():
    vehicle = connect_vehicle()
    home_location = vehicle.location.global_relative_frame
    
    try:
        # Phase 1: Takeoff and navigate to waypoints
        arm_and_takeoff(vehicle, TAKEOFF_ALTITUDE)
        
        for i, wp in enumerate(WAYPOINTS):
            print(f"\n--- Waypoint {i+1} ---")
            goto_waypoint(vehicle, wp)
            time.sleep(2)
        
        # Phase 2: Land and drop payload
        print("\n--- Landing at drop zone ---")
        land_vehicle(vehicle)
        drop_payload(vehicle)
        time.sleep(3)
        
        # Phase 3: Takeoff and return through waypoints
        print("\n--- Returning through waypoints ---")
        arm_and_takeoff(vehicle, TAKEOFF_ALTITUDE)
        
        for i, wp in enumerate(reversed(WAYPOINTS[:-1])):
            print(f"\n--- Return Waypoint {i+1} ---")
            goto_waypoint(vehicle, wp)
            time.sleep(2)
        
        # Phase 4: Return to launch
        print("\n--- Returning to launch ---")
        vehicle.mode = VehicleMode("RTL")
        
        while vehicle.mode.name == "RTL":
            print(f"Altitude: {vehicle.location.global_relative_frame.alt:.1f}m")
            time.sleep(2)
        
        print("Mission complete!")
    
    finally:
        vehicle.close()

if __name__ == "__main__":
    execute_mission_1()
```

---

## Key Parameters for APM 2.8

Add these to your `params` file or set via QGroundControl:

```
# Waypoint navigation
WPNAV_SPEED = 500          # Horizontal speed (cm/s)
WPNAV_RADIUS = 200         # Waypoint radius (cm)
WPNAV_SPEED_UP = 250       # Climb speed (cm/s)
WPNAV_SPEED_DN = 150       # Descent speed (cm/s)

# Loiter
LOIT_SPEED = 1250          # Loiter speed (cm/s)

# Landing
LAND_SPEED = 50            # Landing speed (cm/s)
LAND_SPEED_HIGH = 100      # Initial descent speed (cm/s)

# Servo for payload drop
SERVO9_FUNCTION = 1        # RCPassThru
SERVO9_MIN = 1000
SERVO9_MAX = 2000
SERVO9_TRIM = 1500
```

---

## Next Steps

1. Test missions in SITL simulation first
2. Verify all waypoints are correct for your location
3. Test payload drop mechanism separately
4. For Mission 2, train/configure your flag detection AI
5. Always have manual override ready during real flights
6. Check battery levels before each mission

See the telemetry communication guide for details on Pi-to-Ground station data flow.
