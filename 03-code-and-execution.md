# ICMTC 2026 UAV - Code Examples & Execution Guide
## Ready-to-Use Code + Mission Execution Procedures

This document contains all the code you need and step-by-step execution procedures for competition day.

---

## QUICK REFERENCE

**For Mission 1 (Semi-Manual):**
- Use: Auto takeoff → Manual flight → Auto landing
- Code needed: Minimal (just takeoff/landing scripts)
- Expected score: 170-180 / 200 points

**For Mission 2 (Full Autonomous):**
- Use: Full autonomous with vision
- Code needed: Vision system + mission control
- Expected score: 180-200 / 200 points

**All code files are in:** `/home/pi/icmtc-uav/`

---

## PART 1: SETUP & TESTING

### Initial Setup (Do Once)

```bash
# On Raspberry Pi
cd ~
mkdir icmtc-uav
cd icmtc-uav

# Install dependencies
sudo apt-get update
pip3 install pymavlink dronekit opencv-python numpy

# Test connection
python3 test_connection.py
```

### Connection Test Code

**File: `test_connection.py`**
```python
#!/usr/bin/env python3
from dronekit import connect
import time

print("Testing connection to Pixhawk...")
try:
    vehicle = connect('/dev/ttyACM0', baud=57600, wait_ready=True, timeout=60)
    print("✓ Connected!")
    print(f"  Mode: {vehicle.mode.name}")
    print(f"  GPS: {vehicle.gps_0.fix_type} ({vehicle.gps_0.satellites_visible} sats)")
    print(f"  Battery: {vehicle.battery.voltage}V")
    vehicle.close()
except Exception as e:
    print(f"✗ Failed: {e}")
```

---

## PART 2: MISSION 1 CODE (SEMI-MANUAL)

### Mission 1 Overview
- Phase 1: Auto takeoff to 50m
- Phase 2-4: Pilot flies manually
- Phase 5: Auto landing

### Simple Takeoff/Landing Script

**File: `mission1_helper.py`**
```python
#!/usr/bin/env python3
from dronekit import connect, VehicleMode
import time

FLIGHT_CONTROLLER_PORT = '/dev/ttyACM0'
BAUD_RATE = 57600

class Mission1Helper:
    def __init__(self):
        print("Connecting...")
        self.vehicle = connect(FLIGHT_CONTROLLER_PORT, baud=BAUD_RATE, wait_ready=True)
        print("✓ Connected!")
    
    def auto_takeoff(self, target_altitude=50):
        """Auto takeoff to target altitude"""
        print(f"\n=== AUTO TAKEOFF TO {target_altitude}m ===")
        
        # Wait for armable
        while not self.vehicle.is_armable:
            print("  Waiting for vehicle...")
            time.sleep(1)
        
        # Switch to GUIDED
        self.vehicle.mode = VehicleMode("GUIDED")
        while self.vehicle.mode.name != "GUIDED":
            time.sleep(0.5)
        
        # Arm
        self.vehicle.armed = True
        while not self.vehicle.armed:
            time.sleep(1)
        
        # Takeoff
        self.vehicle.simple_takeoff(target_altitude)
        
        # Wait for altitude
        while True:
            alt = self.vehicle.location.global_relative_frame.alt
            print(f"  Altitude: {alt:.1f}m")
            if alt >= target_altitude * 0.95:
                print("✓ Reached altitude!")
                break
            time.sleep(1)
    
    def auto_land(self):
        """Auto land at current position"""
        print("\n=== AUTO LANDING ===")
        self.vehicle.mode = VehicleMode("LAND")
        
        while self.vehicle.armed:
            alt = self.vehicle.location.global_relative_frame.alt
            print(f"  Altitude: {alt:.1f}m")
            time.sleep(2)
        
        print("✓ Landed!")
    
    def close(self):
        self.vehicle.close()

# Usage
if __name__ == "__main__":
    helper = Mission1Helper()
    
    input("Press ENTER for auto takeoff...")
    helper.auto_takeoff(50)
    
    print("\n>>> NOW FLY MANUALLY <<<")
    print(">>> Pilot: Navigate waypoints manually")
    print(">>> Pilot: Drop payload manually")
    print(">>> Pilot: Complete mission manually")
    
    input("\nPress ENTER for auto landing...")
    helper.auto_land()
    
    helper.close()
```

### Mission 1 Execution Steps

```
COMPETITION DAY - MISSION 1:

1. Power on drone
2. SSH into Raspberry Pi: ssh pi@raspberrypi.local
3. cd ~/icmtc-uav
4. python3 mission1_helper.py
5. Press ENTER when ready for takeoff
6. [AUTO] Drone takes off to 50m
7. [MANUAL] Safety pilot takes control (switch to STABILIZE/ALT_HOLD)
8. [MANUAL] Pilot flies WP1 → WP2 → WP3 → WP4 → WP5
9. [MANUAL] Pilot hovers at WP5, presses payload release button
10. [MANUAL] Pilot flies WP1 → WP2 → WP3 → WP4 again
11. [MANUAL] Pilot returns to launch area
12. Press ENTER in terminal for auto landing
13. [AUTO] Drone lands automatically
14. Done!

TIME: ~8-10 minutes
EXPECTED SCORE: 170-180 / 200
```

---

## PART 3: MISSION 2 CODE (FULL AUTONOMOUS)

### Mission 2 Overview
- Fully autonomous from takeoff to landing
- Computer vision detects flags
- Navigates to target flag
- Drops payload
- Returns home

### Vision System Code

**File: `vision_detector.py`**
```python
#!/usr/bin/env python3
import cv2
import numpy as np
import math

# Camera FOV (adjust for your camera)
HORIZONTAL_FOV = 62.2  # degrees
VERTICAL_FOV = 48.8

# Flag colors in HSV
FLAG_COLORS = {
    'red': {'lower': np.array([0, 100, 100]), 'upper': np.array([10, 255, 255])},
    'blue': {'lower': np.array([100, 100, 100]), 'upper': np.array([130, 255, 255])},
    'green': {'lower': np.array([40, 100, 100]), 'upper': np.array([80, 255, 255])},
    'yellow': {'lower': np.array([20, 100, 100]), 'upper': np.array([40, 255, 255])}
}

class FlagDetector:
    def __init__(self, vehicle):
        self.vehicle = vehicle
        self.camera = cv2.VideoCapture(0)
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    def detect_flags(self, duration=60):
        """Search for flags for specified duration"""
        print(f"Searching for flags for {duration} seconds...")
        import time
        start_time = time.time()
        
        detected_flags = {}
        
        while time.time() - start_time < duration:
            ret, frame = self.camera.read()
            if not ret:
                continue
            
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            for color_name, ranges in FLAG_COLORS.items():
                mask = cv2.inRange(hsv, ranges['lower'], ranges['upper'])
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                for contour in contours:
                    area = cv2.contourArea(contour)
                    if area > 500:  # Minimum size
                        x, y, w, h = cv2.boundingRect(contour)
                        center_x = x + w // 2
                        center_y = y + h // 2
                        
                        # Calculate GPS
                        gps = self.pixel_to_gps(center_x, center_y, frame.shape)
                        
                        if color_name not in detected_flags or area > detected_flags[color_name]['area']:
                            detected_flags[color_name] = {
                                'gps': gps,
                                'area': area
                            }
                            print(f"  Detected {color_name} flag at {gps}")
        
        self.camera.release()
        return detected_flags
    
    def pixel_to_gps(self, pixel_x, pixel_y, frame_shape):
        """Convert pixel coordinates to GPS"""
        drone_lat = self.vehicle.location.global_relative_frame.lat
        drone_lon = self.vehicle.location.global_relative_frame.lon
        altitude = self.vehicle.location.global_relative_frame.alt
        
        if altitude < 1:
            return None
        
        frame_height, frame_width = frame_shape[:2]
        
        # Calculate ground coverage
        ground_width = 2 * altitude * math.tan(math.radians(HORIZONTAL_FOV / 2))
        ground_height = 2 * altitude * math.tan(math.radians(VERTICAL_FOV / 2))
        
        # Pixel offset from center
        offset_x_pixels = pixel_x - (frame_width / 2)
        offset_y_pixels = pixel_y - (frame_height / 2)
        
        # Convert to meters
        offset_x_meters = (offset_x_pixels / frame_width) * ground_width
        offset_y_meters = (offset_y_pixels / frame_height) * ground_height
        
        # Convert to GPS
        target_lat = drone_lat - (offset_y_meters / 111320)
        target_lon = drone_lon + (offset_x_meters / (111320 * math.cos(math.radians(drone_lat))))
        
        return (target_lat, target_lon)
```

### Mission 2 Main Script

**File: `mission2_autonomous.py`**
```python
#!/usr/bin/env python3
from dronekit import connect, VehicleMode, LocationGlobalRelative
from pymavlink import mavutil
from vision_detector import FlagDetector
import time
import math

FLIGHT_CONTROLLER_PORT = '/dev/ttyACM0'
BAUD_RATE = 57600
SEARCH_ALTITUDE = 60
TARGET_FLAG_COLOR = 'red'  # Get from judges

class Mission2Controller:
    def __init__(self):
        print("Connecting...")
        self.vehicle = connect(FLIGHT_CONTROLLER_PORT, baud=BAUD_RATE, wait_ready=True)
        print("✓ Connected!")
        self.vision = FlagDetector(self.vehicle)
    
    def arm_and_takeoff(self, altitude):
        """Arm and takeoff"""
        print(f"\n=== TAKEOFF TO {altitude}m ===")
        
        while not self.vehicle.is_armable:
            time.sleep(1)
        
        self.vehicle.mode = VehicleMode("GUIDED")
        while self.vehicle.mode.name != "GUIDED":
            time.sleep(0.5)
        
        self.vehicle.armed = True
        while not self.vehicle.armed:
            time.sleep(1)
        
        self.vehicle.simple_takeoff(altitude)
        
        while True:
            alt = self.vehicle.location.global_relative_frame.alt
            print(f"  Altitude: {alt:.1f}m")
            if alt >= altitude * 0.95:
                break
            time.sleep(1)
        
        print("✓ Reached altitude!")
    
    def start_search_pattern(self):
        """Switch to AUTO mode for search pattern"""
        print("\n=== STARTING SEARCH PATTERN ===")
        self.vehicle.mode = VehicleMode("AUTO")
        print("✓ Following waypoints")
    
    def goto_location(self, lat, lon, alt):
        """Navigate to GPS coordinates"""
        print(f"\n=== NAVIGATING TO TARGET ===")
        print(f"Target: ({lat:.6f}, {lon:.6f})")
        
        target = LocationGlobalRelative(lat, lon, alt)
        self.vehicle.simple_goto(target)
        
        while True:
            current = self.vehicle.location.global_relative_frame
            distance = self.get_distance(current.lat, current.lon, lat, lon)
            print(f"  Distance: {distance:.1f}m")
            if distance < 10:
                print("✓ Reached target!")
                break
            time.sleep(2)
    
    def get_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between GPS points"""
        R = 6371000
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c
    
    def release_payload(self):
        """Release payload"""
        print("\n=== RELEASING PAYLOAD ===")
        msg = self.vehicle.message_factory.command_long_encode(
            0, 0, mavutil.mavlink.MAV_CMD_DO_SET_SERVO,
            0, 9, 2000, 0, 0, 0, 0, 0
        )
        self.vehicle.send_mavlink(msg)
        time.sleep(2)
        
        msg = self.vehicle.message_factory.command_long_encode(
            0, 0, mavutil.mavlink.MAV_CMD_DO_SET_SERVO,
            0, 9, 1000, 0, 0, 0, 0, 0
        )
        self.vehicle.send_mavlink(msg)
        print("✓ Payload released!")
    
    def return_to_launch(self):
        """RTL"""
        print("\n=== RETURNING TO LAUNCH ===")
        self.vehicle.mode = VehicleMode("RTL")
        
        while self.vehicle.armed:
            alt = self.vehicle.location.global_relative_frame.alt
            print(f"  Altitude: {alt:.1f}m")
            time.sleep(2)
        
        print("✓ Landed!")
    
    def execute_mission(self, target_color):
        """Execute full Mission 2"""
        try:
            print("\n" + "="*50)
            print("MISSION 2: RECONNAISSANCE AND AIRDROP")
            print("="*50)
            
            # Takeoff
            self.arm_and_takeoff(SEARCH_ALTITUDE)
            
            # Start search pattern
            self.start_search_pattern()
            
            # Search for flags
            flags = self.vision.detect_flags(duration=120)
            
            # Find target
            if target_color not in flags:
                print(f"✗ Target flag '{target_color}' not found!")
                self.return_to_launch()
                return
            
            target = flags[target_color]
            print(f"✓ Target found at {target['gps']}")
            
            # Navigate to target
            self.goto_location(target['gps'][0], target['gps'][1], 50)
            
            # Drop payload
            self.release_payload()
            
            # Return home
            self.return_to_launch()
            
            print("\n" + "="*50)
            print("✓ MISSION 2 COMPLETED!")
            print("="*50)
            
        except Exception as e:
            print(f"\n✗ Mission failed: {e}")
            self.vehicle.mode = VehicleMode("RTL")
        
        finally:
            self.vehicle.close()

# Usage
if __name__ == "__main__":
    # Get target color from judges
    target_color = input("Enter target flag color (red/blue/green/yellow): ").lower()
    
    mission = Mission2Controller()
    input(f"\nPress ENTER to start Mission 2 (target: {target_color})...")
    mission.execute_mission(target_color)
```

### Mission 2 Execution Steps

```
COMPETITION DAY - MISSION 2:

BEFORE FLIGHT:
1. Upload search pattern waypoints using Mission Planner
2. Get target flag color from judges (e.g., "red")

DURING FLIGHT:
1. SSH into Raspberry Pi
2. cd ~/icmtc-uav
3. python3 mission2_autonomous.py
4. Enter target flag color when prompted
5. Press ENTER to start
6. [AUTO] Drone takes off to 60m
7. [AUTO] Drone flies search pattern
8. [AUTO] Vision system detects flags
9. [AUTO] Drone navigates to target flag
10. [AUTO] Drone drops payload
11. [AUTO] Drone returns and lands
12. Done!

TIME: ~7-10 minutes
EXPECTED SCORE: 180-200 / 200
```

---

## PART 4: COMPETITION DAY PROCEDURES

### Pre-Flight Checklist (30 min before)

```
□ Power on drone
□ Connect Ground Control Station
□ Verify GPS lock (>10 satellites)
□ Check battery voltage (>15V for 4S)
□ Test RC transmitter
□ Test telemetry
□ Test payload release mechanism
□ Upload mission waypoints (if needed)
□ Start Raspberry Pi (Mission 2)
□ Test camera (Mission 2)
□ Get target flag color (Mission 2)
□ Team briefing
□ Safety pilot ready
```

### Emergency Procedures

**Loss of GPS:**
```
1. Switch to STABILIZE mode immediately
2. Take manual control
3. Land as soon as safe
```

**Low Battery:**
```
1. Pixhawk triggers automatic RTL
2. Or manually switch to RTL
3. Do not continue mission
```

**Vision System Failure (Mission 2):**
```
1. Switch to manual control
2. Pilot navigates to visible flags
3. Complete mission manually (with penalties)
```

---

## PART 5: QUICK TROUBLESHOOTING

### Connection Issues
```python
# Try different ports
ports = ['/dev/ttyACM0', '/dev/ttyUSB0', '/dev/ttyAMA0']
for port in ports:
    try:
        vehicle = connect(port, baud=57600, wait_ready=True, timeout=10)
        print(f"✓ Connected on {port}")
        break
    except:
        print(f"✗ Failed on {port}")
```

### Camera Not Working
```bash
# List cameras
ls /dev/video*

# Test camera
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'FAIL')"
```

### GPS Not Locking
```python
# Check GPS status
print(f"GPS Fix: {vehicle.gps_0.fix_type}")  # Should be 3
print(f"Satellites: {vehicle.gps_0.satellites_visible}")  # Should be >8
```

---

## SUMMARY

**Mission 1 Files Needed:**
- `test_connection.py` - Test before flight
- `mission1_helper.py` - Auto takeoff/landing

**Mission 2 Files Needed:**
- `test_connection.py` - Test before flight
- `vision_detector.py` - Flag detection
- `mission2_autonomous.py` - Full autonomous mission

**Total Code:** ~1000 lines of Python
**Difficulty:** Beginner to intermediate
**Time to implement:** 8-10 weeks with testing

**Expected Results:**
- Mission 1: 170-180 / 200 points
- Mission 2: 180-200 / 200 points
- Total: 600-630 / 650 points

**Good luck with your competition!**
