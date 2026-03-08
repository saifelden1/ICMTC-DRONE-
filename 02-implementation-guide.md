# ICMTC 2026 UAV - Implementation Guide
## Step-by-Step Development & Testing Guide

---

## TABLE OF CONTENTS
1. [Development Timeline](#development-timeline)
2. [Hardware Assembly](#hardware-assembly)
3. [Software Setup](#software-setup)
4. [Testing Procedures](#testing-procedures)
5. [Tuning & Optimization](#tuning--optimization)
6. [Practice Schedule](#practice-schedule)

---

## DEVELOPMENT TIMELINE

### Week 1-2: Basic Setup & Ground Testing
**Goals:**
- Assemble drone hardware
- Flash ArduPilot firmware
- Install Mission Planner
- Calibrate sensors
- Test RC transmitter

**Tasks:**
- [ ] Assemble frame and mount motors
- [ ] Install flight controller
- [ ] Connect ESCs and power system
- [ ] Flash ArduPilot firmware
- [ ] Install Mission Planner on laptop
- [ ] Calibrate accelerometer
- [ ] Calibrate compass
- [ ] Calibrate RC transmitter
- [ ] Test motor directions
- [ ] Test payload release mechanism

**Deliverables:**
- Assembled drone (not flight-ready yet)
- Calibrated flight controller
- Working RC transmitter connection

---

### Week 3-4: First Flights (Manual)
**Goals:**
- First hover test
- Master STABILIZE mode
- Master ALT_HOLD mode
- Build pilot confidence

**Tasks:**
- [ ] Pre-flight safety checks
- [ ] First hover test (1m altitude, 30 seconds)
- [ ] Practice STABILIZE mode (5+ flights)
- [ ] Practice ALT_HOLD mode (5+ flights)
- [ ] Practice takeoff and landing
- [ ] Test battery endurance
- [ ] Tune PID parameters if needed

**Deliverables:**
- Pilot comfortable with manual flight
- 10+ successful flights logged
- Battery endurance measured (~15-20 min)

---

### Week 5-6: Autonomous Basics
**Goals:**
- Test AUTO mode
- Test RTL mode
- Test geofence
- Practice mode switching

**Tasks:**
- [ ] Upload simple 3-waypoint mission
- [ ] Test AUTO mode (circle pattern)
- [ ] Test RTL mode (return to launch)
- [ ] Configure geofence (500m radius, 100m altitude)
- [ ] Test geofence breach (intentional)
- [ ] Test failsafe (turn off RC transmitter)
- [ ] Practice switching between modes in flight

**Deliverables:**
- Successful AUTO mode flights
- Working geofence
- Tested failsafe system

---

### Week 7-8: Companion Computer Integration
**Goals:**
- Connect Raspberry Pi to Pixhawk
- Test DroneKit communication
- Test payload release from RPi
- Basic mission scripts working

**Tasks:**
- [ ] Install Raspberry Pi on drone
- [ ] Connect RPi to Pixhawk via USB
- [ ] Install Python libraries on RPi
- [ ] Test connection script
- [ ] Test mode switching from RPi
- [ ] Test payload release from RPi
- [ ] Write basic mission script
- [ ] Test mission script on ground
- [ ] Test mission script in flight

**Deliverables:**
- Working RPi-Pixhawk communication
- Payload release working from RPi
- Basic mission scripts tested

---

### Week 9-10: Computer Vision System
**Goals:**
- Camera working on RPi
- Flag detection working on ground
- GPS calculation accurate
- Vision system tested in flight

**Tasks:**
- [ ] Mount camera on drone
- [ ] Test camera capture on RPi
- [ ] Write color detection script
- [ ] Test flag detection on ground (printed flags)
- [ ] Calibrate camera FOV
- [ ] Test GPS calculation accuracy
- [ ] Test vision system in flight (low altitude)
- [ ] Test vision system in flight (60m altitude)
- [ ] Optimize detection parameters

**Deliverables:**
- Working vision system
- Accurate flag detection (>90% success rate)
- GPS calculation within 5m accuracy

---

### Week 11-12: Full Mission Practice
**Goals:**
- Practice Mission 1 complete sequence
- Practice Mission 2 complete sequence
- Optimize timing
- Test backup procedures

**Tasks:**
- [ ] Practice Mission 1 (5+ times)
- [ ] Practice Mission 2 (5+ times)
- [ ] Measure mission times
- [ ] Optimize flight paths
- [ ] Test emergency procedures
- [ ] Prepare spare parts kit
- [ ] Create pre-flight checklist
- [ ] Create competition day procedures
- [ ] Final system check

**Deliverables:**
- Mission 1 success rate >80%
- Mission 2 success rate >70%
- Mission times within limits
- Competition-ready system

---

## HARDWARE ASSEMBLY

### Step 1: Frame Assembly
```
1. Lay out all frame parts
2. Attach motor arms to center plate
3. Install landing gear
4. Check all screws are tight
5. Verify frame is square and level
```

### Step 2: Motor Installation
```
1. Mount motors to arms (check rotation direction)
2. Connect motor wires to ESCs
3. Secure ESCs to arms with zip ties
4. Route wires neatly
5. Test motor directions (without props!)
```

### Step 3: Flight Controller Installation
```
1. Mount flight controller on vibration dampeners
2. Arrow pointing forward
3. Connect GPS module (mount away from power wires)
4. Connect compass (external, away from motors)
5. Connect power module
6. Connect RC receiver
7. Connect telemetry radio
8. Connect buzzer and safety switch
```

### Step 4: Power System
```
1. Install power distribution board
2. Connect ESCs to PDB
3. Connect flight controller to PDB
4. Connect battery connector
5. Add voltage/current sensor
6. Test with multimeter (no props!)
```

### Step 5: Payload System
```
1. Mount servo for payload release
2. Connect servo to Pixhawk AUX output
3. Create mechanical hook/latch
4. Test release mechanism (100+ times)
5. Adjust servo travel if needed
```

### Step 6: Companion Computer (Mission 2)
```
1. Mount Raspberry Pi on drone
2. Connect RPi to Pixhawk via USB
3. Power RPi from 5V BEC or separate battery
4. Mount camera
5. Connect camera to RPi
6. Secure all cables
```

---

## SOFTWARE SETUP

### Pixhawk Configuration

**Step 1: Flash Firmware**
```
1. Download Mission Planner
2. Connect Pixhawk via USB
3. Go to "Initial Setup" → "Install Firmware"
4. Select "Copter" (quadcopter icon)
5. Wait for download and flash
6. Disconnect and reconnect
```

**Step 2: Frame Configuration**
```
1. Go to "Initial Setup" → "Mandatory Hardware" → "Frame Type"
2. Select "X" configuration for quadcopter
3. Click "Write Params"
```

**Step 3: Accelerometer Calibration**
```
1. Go to "Initial Setup" → "Accel Calibration"
2. Follow on-screen instructions
3. Place drone in each orientation
4. Click "Calibrate Accel"
```

**Step 4: Compass Calibration**
```
1. Go to "Initial Setup" → "Compass"
2. Check "Enable compasses"
3. Click "Start" for calibration
4. Rotate drone in all directions
5. Complete calibration
```

**Step 5: RC Calibration**
```
1. Go to "Initial Setup" → "Radio Calibration"
2. Turn on RC transmitter
3. Click "Calibrate Radio"
4. Move all sticks to extremes
5. Click "Click when Done"
```

**Step 6: Flight Modes**
```
1. Go to "Initial Setup" → "Flight Modes"
2. Configure 6 flight modes:
   - Mode 1: STABILIZE
   - Mode 2: ALT_HOLD
   - Mode 3: LOITER
   - Mode 4: AUTO
   - Mode 5: GUIDED
   - Mode 6: RTL
3. Assign to RC channel 5 (3-position switch)
```

**Step 7: Failsafe Configuration**
```
1. Go to "Config/Tuning" → "Standard Params"
2. Set:
   FS_GCS_ENABLE = 1 (Enable GCS failsafe)
   FS_THR_ENABLE = 1 (Enable RC failsafe)
   FS_BATT_ENABLE = 1 (Enable battery failsafe)
   FS_BATT_VOLTAGE = 14.0 (4S LiPo)
3. Click "Write Params"
```

**Step 8: Geofence Configuration**
```
1. Go to "Config/Tuning" → "GeoFence"
2. Enable geofence
3. Set:
   FENCE_RADIUS = 500 (meters)
   FENCE_ALT_MAX = 100 (meters)
   FENCE_ACTION = 1 (RTL on breach)
4. Click "Write Params"
```

### Raspberry Pi Setup

**Step 1: Install OS**
```bash
# Download Raspberry Pi OS Lite
# Flash to microSD card using Raspberry Pi Imager
# Insert card and boot RPi
```

**Step 2: Initial Configuration**
```bash
# SSH into RPi (default password: raspberry)
ssh pi@raspberrypi.local

# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Change password
passwd

# Enable camera (if using Pi Camera)
sudo raspi-config
# Select "Interface Options" → "Camera" → "Enable"
```

**Step 3: Install Python Libraries**
```bash
# Install pip
sudo apt-get install python3-pip python3-dev -y

# Install drone libraries
pip3 install pymavlink
pip3 install dronekit

# Install vision libraries
pip3 install opencv-python
pip3 install numpy

# Install camera library (if using Pi Camera)
pip3 install picamera
```

**Step 4: Test Connection**
```bash
# Create test script
nano test_connection.py

# Paste connection test code (from 03-code-and-execution.md)
# Save and exit (Ctrl+X, Y, Enter)

# Run test
python3 test_connection.py
```

---

## TESTING PROCEDURES

### Ground Testing (No Flight)

**Test 1: Motor Direction Test**
```
1. Remove all propellers
2. Connect battery
3. Arm drone (in STABILIZE mode)
4. Slowly increase throttle
5. Verify all motors spin
6. Verify correct rotation direction:
   - Front-right: Clockwise
   - Front-left: Counter-clockwise
   - Rear-right: Counter-clockwise
   - Rear-left: Clockwise
7. Disarm
```

**Test 2: RC Control Test**
```
1. Power on drone (no props)
2. Turn on RC transmitter
3. Check RC connection in Mission Planner
4. Move sticks, verify response
5. Test mode switch
6. Test failsafe (turn off transmitter)
```

**Test 3: GPS Lock Test**
```
1. Power on drone
2. Place outside with clear sky view
3. Wait for GPS lock (LED solid)
4. Check in Mission Planner:
   - GPS fix type = 3 (3D fix)
   - Satellites > 10
5. Verify position on map
```

**Test 4: Payload Release Test**
```
1. Load payload
2. Test release mechanism 100 times
3. Verify reliable release
4. Adjust servo travel if needed
5. Test from RC transmitter
6. Test from RPi script
```

### Flight Testing Progression

**Flight Test 1: Hover Test**
```
Location: Open field, no obstacles
Weather: Calm (<5 m/s wind)
Duration: 30 seconds
Altitude: 1 meter

Procedure:
1. Pre-flight checks
2. Arm in STABILIZE mode
3. Slowly increase throttle
4. Hover at 1m for 30 seconds
5. Land gently
6. Disarm

Success Criteria:
- Stable hover
- Responsive controls
- No oscillations
```

**Flight Test 2: Manual Flight**
```
Location: Open field
Weather: Calm
Duration: 5 minutes
Altitude: 10 meters

Procedure:
1. Takeoff in STABILIZE mode
2. Climb to 10m
3. Fly forward, backward, left, right
4. Practice turns
5. Land

Success Criteria:
- Smooth control
- Stable flight
- Confident pilot
```

**Flight Test 3: ALT_HOLD Mode**
```
Location: Open field
Duration: 5 minutes
Altitude: 20 meters

Procedure:
1. Takeoff in STABILIZE
2. Climb to 20m
3. Switch to ALT_HOLD
4. Release throttle stick
5. Verify altitude holds
6. Fly horizontally
7. Land

Success Criteria:
- Altitude maintained
- Easy to control
```

**Flight Test 4: AUTO Mode (Simple)**
```
Location: Open field
Duration: 5 minutes
Mission: 3 waypoints in triangle

Procedure:
1. Upload 3-waypoint mission
2. Takeoff in GUIDED mode
3. Switch to AUTO mode
4. Observe autonomous flight
5. Switch to RTL when complete

Success Criteria:
- Follows waypoints
- Smooth transitions
- Accurate navigation
```

**Flight Test 5: Payload Drop**
```
Location: Open field
Duration: 5 minutes
Altitude: 50 meters

Procedure:
1. Load payload
2. Takeoff to 50m
3. Hover over target
4. Trigger payload release
5. Observe drop
6. Land

Success Criteria:
- Clean release
- Payload lands near target
- Drone stable after release
```

**Flight Test 6: Mission 1 Practice**
```
Location: Competition-like area
Duration: 10 minutes
Full Mission 1 sequence

Procedure:
1. Auto takeoff
2. Manual waypoint navigation
3. Payload drop at WP5
4. Second lap
5. Auto landing

Success Criteria:
- Complete mission <10 minutes
- Payload delivered accurately
- No geofence breaches
```

**Flight Test 7: Vision System**
```
Location: Open field with flags
Duration: 10 minutes
Altitude: 60 meters

Procedure:
1. Place colored flags on ground
2. Takeoff to 60m
3. Start vision system
4. Fly over flags
5. Verify detection
6. Land

Success Criteria:
- All flags detected
- GPS coordinates accurate
- No false positives
```

**Flight Test 8: Mission 2 Practice**
```
Location: Competition-like area
Duration: 10 minutes
Full Mission 2 sequence

Procedure:
1. Auto takeoff
2. Auto search pattern
3. Vision detection
4. Auto navigate to target
5. Auto payload drop
6. Auto RTL

Success Criteria:
- Complete mission <10 minutes
- Target flag identified
- Payload delivered accurately
```

---

## TUNING & OPTIMIZATION

### PID Tuning (If Needed)

**When to Tune:**
- Drone oscillates in hover
- Sluggish response
- Overshoots commands

**How to Tune:**
```
1. Go to Mission Planner → Config/Tuning → Extended Tuning
2. Start with default values
3. Adjust in small increments (5-10%)
4. Test after each change
5. Common parameters:
   - RATE_RLL_P (roll rate P gain)
   - RATE_PIT_P (pitch rate P gain)
   - RATE_YAW_P (yaw rate P gain)
```

### Battery Optimization

**Measure Endurance:**
```
1. Fully charge battery
2. Fly at cruise speed (5 m/s)
3. Land at 14V (4S) or 21V (6S)
4. Note flight time
5. Target: 15-20 minutes
```

**Optimize for Endurance:**
- Use larger propellers (lower RPM)
- Reduce weight where possible
- Fly at optimal speed (5-7 m/s)
- Avoid aggressive maneuvers

### Vision System Optimization

**Improve Detection Accuracy:**
```
1. Adjust HSV color ranges
2. Tune minimum area threshold
3. Add morphological operations
4. Test in various lighting conditions
5. Calibrate camera FOV accurately
```

**Improve GPS Accuracy:**
```
1. Verify camera FOV values
2. Test at multiple altitudes
3. Compare calculated GPS with actual
4. Adjust calculations if needed
```

---

## PRACTICE SCHEDULE

### Month 1: Foundation
- Week 1: Assembly and ground testing
- Week 2: Sensor calibration and RC setup
- Week 3: First flights (manual)
- Week 4: Manual flight mastery

### Month 2: Autonomy
- Week 5: AUTO mode basics
- Week 6: Geofence and failsafe
- Week 7: RPi integration
- Week 8: Mission scripts

### Month 3: Competition Prep
- Week 9: Vision system development
- Week 10: Vision system testing
- Week 11: Full mission practice
- Week 12: Final optimization

### Daily Practice (Weeks 9-12)
```
Monday: Ground testing, code development
Tuesday: Flight testing (1-2 flights)
Wednesday: Code optimization, analysis
Thursday: Flight testing (2-3 flights)
Friday: Full mission practice
Saturday: Competition simulation
Sunday: Rest, maintenance, planning
```

---

## PRE-FLIGHT CHECKLIST

### Every Flight
```
□ Battery fully charged
□ Propellers secure and undamaged
□ All screws tight
□ GPS lock (>10 satellites)
□ RC transmitter on and connected
□ Telemetry connected
□ Flight mode switch working
□ Payload release tested
□ Geofence enabled
□ Failsafe configured
□ Weather acceptable (<8 m/s wind)
□ Airspace clear
□ Safety pilot ready
□ Fire extinguisher nearby
```

---

## POST-FLIGHT PROCEDURES

### After Every Flight
```
1. Download flight logs from Pixhawk
2. Review logs in Mission Planner
3. Check for errors or warnings
4. Inspect drone for damage
5. Check propellers for cracks
6. Check motor temperatures
7. Check battery voltage
8. Recharge batteries
9. Log flight time and notes
10. Plan next flight
```

---

## TROUBLESHOOTING GUIDE

### Problem: Motors won't arm
**Solutions:**
- Check GPS lock
- Check RC calibration
- Check battery voltage
- Check pre-arm checks in Mission Planner

### Problem: Drone drifts in LOITER
**Solutions:**
- Recalibrate compass
- Check GPS accuracy
- Tune LOITER parameters
- Check for magnetic interference

### Problem: Vision system not detecting flags
**Solutions:**
- Check camera connection
- Adjust HSV color ranges
- Increase lighting
- Lower altitude for testing
- Check minimum area threshold

### Problem: GPS coordinates inaccurate
**Solutions:**
- Verify camera FOV values
- Recalibrate camera
- Test at known locations
- Check altitude reading

---

**This implementation guide provides a structured path from zero to competition-ready. Follow the timeline, complete all tests, and practice extensively. Good luck!**
