# ICMTC 2026 UAV Competition - Complete System Guide
## Everything You Need to Know About the System Architecture

---

## TABLE OF CONTENTS
1. [System Overview](#system-overview)
2. [Hardware Components](#hardware-components)
3. [Software Architecture](#software-architecture)
4. [Data Flow & Communication](#data-flow--communication)
5. [Flight Modes](#flight-modes)
6. [Mission Strategies](#mission-strategies)

---

## SYSTEM OVERVIEW

### Complete System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    DRONE SYSTEM (IN FLIGHT)                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  FLIGHT CONTROLLER (Pixhawk/Cube Orange)              │    │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │    │
│  │  THE MAIN BRAIN - Controls Everything                  │    │
│  │                                                         │    │
│  │  Built-in Sensors:                                     │    │
│  │  • GPS Module (knows position)                         │    │
│  │  • Compass (knows direction)                           │    │
│  │  • IMU (gyro + accelerometer)                          │    │
│  │  • Barometer (altitude)                                │    │
│  │                                                         │    │
│  │  Capabilities:                                         │    │
│  │  ✓ Stores waypoint missions internally                │    │
│  │  ✓ Autonomous navigation (GPS waypoints)              │    │
│  │  ✓ Stabilization (keeps drone level)                  │    │
│  │  ✓ Auto takeoff and landing                           │    │
│  │  ✓ Controls 4-8 motors directly (PWM signals)         │    │
│  │  ✓ Failsafe / Flight Termination System              │    │
│  │  ✓ Multiple flight modes (MANUAL, AUTO, GUIDED, RTL)  │    │
│  │                                                         │    │
│  │  Firmware: ArduPilot Copter 4.x                       │    │
│  └────────────────────────────────────────────────────────┘    │
│                          ↕                                       │
│                    USB Connection                                │
│                          ↕                                       │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  COMPANION COMPUTER (Raspberry Pi 4 - 4GB RAM)        │    │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │    │
│  │  OPTIONAL HELPER - Only for Mission 2                 │    │
│  │                                                         │    │
│  │  Responsibilities:                                     │    │
│  │  • Computer vision (flag detection)                    │    │
│  │  • Calculate GPS of detected flags                     │    │
│  │  • Send navigation commands to Pixhawk                 │    │
│  │  • Trigger payload release                             │    │
│  │  • Data logging                                        │    │
│  │                                                         │    │
│  │  Software: Python 3.9+                                 │    │
│  │  Libraries: DroneKit, OpenCV, NumPy, PyMAVLink         │    │
│  └────────────────────────────────────────────────────────┘    │
│                          ↕                                       │
│                    USB/CSI Connection                            │
│                          ↕                                       │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  CAMERA (USB or Pi Camera Module)                      │    │
│  │  • 1080p resolution minimum                            │    │
│  │  • Wide angle lens (60-90° FOV)                        │    │
│  │  • Only used in Mission 2                              │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                   │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  PAYLOAD RELEASE MECHANISM                             │    │
│  │  • Servo motor (controlled by Pixhawk GPIO)            │    │
│  │  • Simple mechanical hook/latch                        │    │
│  │  • Triggered by Pixhawk or RPi command                 │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                   │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  PAYLOAD (Dumb Weight)                                 │    │
│  │  • Target: 2-3 kg                                      │    │
│  │  • NO electronics needed                               │    │
│  │  • NO programming required                             │    │
│  │  • Just a weighted object for scoring                  │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
                          ↕
                  Telemetry Radio (900MHz/433MHz)
                          ↕
┌─────────────────────────────────────────────────────────────────┐
│              GROUND CONTROL STATION (Laptop)                     │
├─────────────────────────────────────────────────────────────────┤
│  Software: Mission Planner (Windows) or QGroundControl          │
│                                                                   │
│  Functions:                                                      │
│  • Upload waypoint missions to Pixhawk (before flight)          │
│  • Monitor telemetry (GPS, altitude, battery, speed)            │
│  • Display drone position on map (REQUIRED by competition)      │
│  • View flight logs                                             │
│  • Send commands during flight (optional)                       │
└─────────────────────────────────────────────────────────────────┘
                          ↕
                  RC Radio Link (2.4GHz)
                          ↕
┌─────────────────────────────────────────────────────────────────┐
│                   RC TRANSMITTER (Manual Control)                │
├─────────────────────────────────────────────────────────────────┤
│  • Safety pilot holds this                                      │
│  • Can switch flight modes (3-position switch)                  │
│  • Can trigger Flight Termination System (REQUIRED)             │
│  • Manual control backup                                        │
│  • Payload release button (Mission 1)                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## HARDWARE COMPONENTS

### 1. Flight Controller System

**Recommended: Pixhawk 4 or Cube Orange**
- 32-bit ARM processor
- Built-in IMU (gyro + accelerometer + magnetometer)
- Built-in barometer
- Multiple I/O ports
- Redundant sensors
- Cost: $200-300

**Required Accessories:**
- GPS module with compass (M8N or better)
- Telemetry radio (915MHz for US, 433MHz for Europe/Asia)
- Power module (voltage/current sensor)
- Safety switch
- Buzzer

### 2. Multirotor Airframe

**Configuration Options:**
- Quadcopter (4 motors) - Simplest, recommended for beginners
- Hexacopter (6 motors) - More payload capacity, redundancy
- Octocopter (8 motors) - Maximum payload, expensive

**Recommended: Quadcopter X configuration**

**Frame Components:**
- Carbon fiber or aluminum frame
- 450-550mm wheelbase (motor to motor distance)
- Weight: 500-800g
- Cost: $50-150

**Motors:**
- Brushless motors (4-8 depending on configuration)
- 900-1100 KV rating
- 2212 or 2216 size
- Cost: $15-25 each

**ESCs (Electronic Speed Controllers):**
- 30-40A rating
- BLHeli firmware
- One per motor
- Cost: $10-20 each

**Propellers:**
- 10-12 inch diameter
- Carbon fiber or plastic
- Multiple spare sets
- Cost: $5-15 per set

**Landing Gear:**
- Retractable or fixed
- Shock absorption
- Stable base
- Cost: $20-50

### 3. Power System

**Battery:**
- LiPo 4S (14.8V) or 6S (22.2V)
- 5000-10000 mAh capacity
- 30C discharge rate minimum
- MUST be commercial (competition requirement)
- Cost: $50-100 each
- Need: 3-4 batteries

**Power Distribution:**
- Power distribution board (PDB)
- Or integrated in frame
- Voltage regulators for 5V devices
- Cost: $10-30

### 4. Companion Computer (Mission 2 Only)

**Recommended: Raspberry Pi 4 (4GB RAM)**
- Quad-core ARM processor
- 4GB RAM
- USB 3.0 ports
- GPIO pins
- Cost: $55

**Alternatives:**
- Jetson Nano (better for AI, more expensive)
- Raspberry Pi 5 (newer, more powerful)

**Accessories:**
- MicroSD card (32GB minimum, Class 10)
- USB-C power cable
- Heat sinks
- Case (optional)

### 5. Camera System (Mission 2 Only)

**Option 1: USB Camera (Recommended)**
- Logitech C920 or similar
- 1080p resolution
- Wide angle lens
- Easy to use
- Cost: $50-80

**Option 2: Raspberry Pi Camera Module**
- Pi Camera V2 or HQ
- 1080p resolution
- CSI connection
- Lighter weight
- Cost: $25-50

**Optional: Gimbal**
- 2-axis or 3-axis stabilization
- Keeps camera level
- Better image quality
- Cost: $50-150

### 6. Payload Release Mechanism

**Components:**
- Servo motor (standard size, metal gear)
- Mechanical hook or latch
- Mounting bracket
- Servo extension cable
- Cost: $10-30

**Design:**
- Simple hook that opens when servo rotates
- Payload hangs from hook
- Servo rotates 90°, hook opens, payload drops
- Spring returns hook to closed position

### 7. RC Transmitter & Receiver

**Transmitter:**
- Minimum 8 channels
- 2.4GHz frequency
- Spread Spectrum (required by competition)
- Examples: FrSky Taranis, RadioMaster TX16S
- Cost: $100-200

**Receiver:**
- Compatible with transmitter
- Minimum 8 channels
- Telemetry capable
- Cost: $20-40

### 8. Ground Control Station

**Laptop Requirements:**
- Windows 10/11 or Linux
- 8GB RAM minimum
- USB port for telemetry radio
- WiFi for internet (mission planning)

**Software (Free):**
- Mission Planner (Windows) - Recommended
- QGroundControl (Cross-platform)
- APM Planner 2 (Alternative)

### 9. Telemetry System

**Telemetry Radio:**
- 915MHz (US) or 433MHz (Europe/Asia)
- 1km+ range
- USB connection to laptop
- Examples: SiK Radio, RFD900
- Cost: $50-100 (pair)

### 10. Safety & Accessories

**Required:**
- Bright colored tape/stickers (25% of surface area)
- Buzzer (for location finding)
- LED lights (for visibility)
- Propeller guards (optional but recommended)

**Tools & Spares:**
- Spare propellers (multiple sets)
- Spare motors (1-2)
- Spare ESCs (1-2)
- Spare batteries
- Soldering iron
- Multimeter
- Hex keys
- Screwdrivers
- Zip ties
- Velcro straps

### Complete Bill of Materials (Estimated)

| Component | Quantity | Unit Cost | Total |
|-----------|----------|-----------|-------|
| Flight Controller (Pixhawk) | 1 | $250 | $250 |
| GPS Module | 1 | $40 | $40 |
| Telemetry Radio (pair) | 1 | $80 | $80 |
| Frame | 1 | $100 | $100 |
| Motors | 4 | $20 | $80 |
| ESCs | 4 | $15 | $60 |
| Propellers | 5 sets | $10 | $50 |
| Batteries (4S 8000mAh) | 3 | $80 | $240 |
| Power Module | 1 | $20 | $20 |
| RC Transmitter | 1 | $150 | $150 |
| RC Receiver | 1 | $30 | $30 |
| Raspberry Pi 4 (4GB) | 1 | $55 | $55 |
| Camera | 1 | $60 | $60 |
| MicroSD Card | 1 | $15 | $15 |
| Servo (payload release) | 1 | $15 | $15 |
| Landing Gear | 1 | $30 | $30 |
| Miscellaneous | - | - | $100 |
| **TOTAL** | | | **$1,375** |

*Note: Prices are estimates and may vary by region and supplier*

---

## SOFTWARE ARCHITECTURE

### Technology Stack

```
┌─────────────────────────────────────────────────────────┐
│ LAYER 1: FLIGHT CONTROL (Pixhawk)                      │
├─────────────────────────────────────────────────────────┤
│ Firmware: ArduPilot Copter 4.x                          │
│ Language: C++ (pre-compiled, no programming needed)     │
│ Your Role: Configuration only (parameters)              │
│                                                          │
│ Handles:                                                │
│ • Motor control (PWM signals to ESCs)                   │
│ • Sensor fusion (GPS, IMU, barometer)                   │
│ • Stabilization algorithms                              │
│ • Waypoint navigation                                   │
│ • Failsafe logic                                        │
└─────────────────────────────────────────────────────────┘
                          ↕ MAVLink Protocol
┌─────────────────────────────────────────────────────────┐
│ LAYER 2: MISSION CONTROL (Raspberry Pi)                │
├─────────────────────────────────────────────────────────┤
│ Language: Python 3.9+                                   │
│ Your Role: Write mission scripts (~1000 lines)          │
│                                                          │
│ Libraries:                                              │
│ • DroneKit - High-level drone control                   │
│ • PyMAVLink - Low-level MAVLink communication           │
│ • OpenCV - Computer vision                              │
│ • NumPy - Math operations                               │
│                                                          │
│ Handles:                                                │
│ • Mission logic & state machine                         │
│ • Computer vision (flag detection)                      │
│ • GPS calculations                                      │
│ • High-level commands to Pixhawk                        │
└─────────────────────────────────────────────────────────┘
                          ↕ USB/Network
┌─────────────────────────────────────────────────────────┐
│ LAYER 3: GROUND CONTROL (Laptop)                       │
├─────────────────────────────────────────────────────────┤
│ Software: Mission Planner / QGroundControl              │
│ Your Role: Use existing software (no programming)       │
│                                                          │
│ Handles:                                                │
│ • Mission planning (waypoint upload)                    │
│ • Telemetry monitoring                                  │
│ • Parameter configuration                               │
│ • Flight log analysis                                   │
└─────────────────────────────────────────────────────────┘
```

### What You Need to Program

**YOU DON'T NEED TO PROGRAM:**
- ❌ Flight control algorithms (ArduPilot handles this)
- ❌ Motor control (Pixhawk does this)
- ❌ Sensor fusion (built into firmware)
- ❌ GPS navigation basics (ArduPilot has this)
- ❌ Stabilization (automatic)

**YOU DO NEED TO PROGRAM:**
- ✅ Mission logic (Python - beginner level) ~500 lines
- ✅ Computer vision for flags (Python - intermediate) ~300 lines
- ✅ GPS coordinate calculations (Python - intermediate) ~200 lines
- ✅ Payload release trigger (Python - easy) ~50 lines

**Total Programming: ~1000 lines of Python**

### Software Installation

**On Raspberry Pi:**
```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install Python and pip
sudo apt-get install python3-pip python3-dev -y

# Install required libraries
pip3 install pymavlink
pip3 install dronekit
pip3 install opencv-python
pip3 install numpy
pip3 install picamera  # If using Pi Camera
```

**On Laptop (Ground Control Station):**
1. Download Mission Planner: https://ardupilot.org/planner/
2. Install (Windows only, or use QGroundControl for Mac/Linux)
3. Connect telemetry radio via USB
4. Configure COM port and baud rate (57600 or 921600)

---

## DATA FLOW & COMMUNICATION

### Communication Protocols

**MAVLink Protocol:**
- Standard protocol for drone communication
- Used between Pixhawk ↔ RPi ↔ Ground Station
- Binary protocol (efficient)
- Supports commands, telemetry, missions

**Connection Types:**
```
Pixhawk ↔ Raspberry Pi: USB cable (MAVLink over serial)
Pixhawk ↔ Ground Station: Telemetry radio (MAVLink over radio)
Pixhawk ↔ RC Transmitter: 2.4GHz RC protocol (SBUS/PPM)
Raspberry Pi ↔ Camera: USB or CSI cable
```

### Data Flow Diagrams

**Mission 1 (Semi-Manual):**
```
┌──────────────┐
│ Ground Unit  │ (BEFORE FLIGHT)
│  (Laptop)    │ Uploads simple mission (takeoff/land waypoints)
└──────┬───────┘
       │ Telemetry Radio
       ↓
┌──────────────┐
│   Pixhawk    │ Stores waypoints
└──────┬───────┘
       │
       ↓ (DURING FLIGHT)
┌──────────────┐
│ RC Transmit  │ Pilot sends manual control inputs
└──────┬───────┘
       │ 2.4GHz Radio
       ↓
┌──────────────┐
│   Pixhawk    │ Receives RC inputs, controls motors
│              │ (Manual flight mode)
└──────┬───────┘
       ↓ PWM signals
┌──────────────┐
│   Motors     │ Spin at commanded speed
└──────────────┘
```

**Mission 2 (Autonomous with Vision):**
```
┌──────────────┐
│   Camera     │ Captures video
└──────┬───────┘
       ↓ USB
┌──────────────┐
│ Raspberry Pi │ Detects flags
│              │ ↓
│              │ Calculates GPS of flags
│              │ ↓
│              │ Sends "goto GPS X,Y" command
└──────┬───────┘
       ↓ USB (MAVLink)
┌──────────────┐
│   Pixhawk    │ Receives command
│              │ ↓
│              │ Navigates to GPS X,Y
│              │ ↓
│              │ Controls motors
└──────┬───────┘
       ↓ PWM signals
┌──────────────┐
│   Motors     │ Spin at commanded speed
└──────────────┘
```

---

## FLIGHT MODES

### Available Modes (Built into ArduPilot)

**1. STABILIZE (Manual Flight)**
- Pilot controls drone with RC transmitter
- Pixhawk only stabilizes (keeps level)
- Pilot controls: throttle, pitch, roll, yaw
- **Use for:** Manual flying, Mission 1

**2. ALT_HOLD (Altitude Hold)**
- Pilot controls horizontal movement
- Pixhawk maintains altitude automatically
- Easier than STABILIZE
- **Use for:** Semi-manual flight, Mission 1

**3. LOITER (Position Hold)**
- Drone holds position using GPS
- Pilot can move it with stick inputs
- Returns to position when sticks centered
- **Use for:** Hovering, payload drop

**4. AUTO (Autonomous Mission)**
- Drone follows pre-programmed waypoints
- Completely autonomous
- No pilot input needed
- **Use for:** Waypoint navigation, search patterns

**5. GUIDED (Guided Mode)**
- Drone accepts commands from companion computer (RPi)
- Used for vision-based navigation
- RPi sends "go to GPS X,Y" commands
- **Use for:** Mission 2 (flag detection)

**6. RTL (Return to Launch)**
- Drone automatically returns to takeoff point
- Climbs to safe altitude, flies home, lands
- **Use for:** Emergency return, end of mission

**7. LAND (Auto Land)**
- Drone lands at current position
- Descends vertically
- **Use for:** Controlled landing

### Mode Switching Methods

**Method 1: RC Transmitter (Primary)**
```
Configure 3-position switch on RC:
Position 1: STABILIZE
Position 2: ALT_HOLD
Position 3: LOITER

Configure 2-position switch:
Position 1: GUIDED
Position 2: AUTO

Configure button:
Press: RTL (emergency)
```

**Method 2: Raspberry Pi (Programmatic)**
```python
from dronekit import VehicleMode

# Switch to AUTO mode
vehicle.mode = VehicleMode("AUTO")

# Switch to GUIDED mode
vehicle.mode = VehicleMode("GUIDED")

# Switch to RTL mode
vehicle.mode = VehicleMode("RTL")
```

**Method 3: Ground Control Station (Backup)**
```
In Mission Planner:
1. Click "Actions" tab
2. Select mode from dropdown
3. Click "Set Mode"
```

---

## MISSION STRATEGIES

### Mission 1: SEMI-MANUAL APPROACH

**Strategy:** Reliability over maximum autonomy

**Execution:**
1. **Auto Takeoff** (GUIDED mode) - 0 penalty
2. **Manual Navigation** (STABILIZE/ALT_HOLD) - 10 points penalty
3. **Manual Payload Drop** (pilot button) - 10 points penalty
4. **Manual Second Lap** - already counted
5. **Auto Landing** (LAND mode) - 0 penalty

**Expected Score:** 170-180 / 200 points

**Why This Works:**
- ✓ Higher reliability
- ✓ Pilot has full control
- ✓ Easy obstacle avoidance
- ✓ Less complex programming
- ✓ Still competitive score

### Mission 2: FULL AUTONOMOUS APPROACH

**Strategy:** Demonstrate technical capability

**Execution:**
1. **Auto Takeoff** (GUIDED mode)
2. **Auto Search Pattern** (AUTO mode with waypoints)
3. **Vision Flag Detection** (RPi + camera)
4. **Auto Navigate to Target** (GUIDED mode)
5. **Auto Payload Drop** (RPi command)
6. **Auto Return to Launch** (RTL mode)

**Expected Score:** 180-200 / 200 points

**Why This Works:**
- ✓ Full autonomy points (+20)
- ✓ Vision capability demonstrated
- ✓ Maximum competitive score
- ✓ No penalties

---

## KEY TAKEAWAYS

### System Capabilities

**Pixhawk CAN Do (Built-in):**
- ✓ Store and execute waypoint missions
- ✓ Autonomous takeoff and landing
- ✓ GPS navigation
- ✓ Altitude and position hold
- ✓ Return to launch
- ✓ Geofence enforcement
- ✓ Failsafe (Flight Termination System)
- ✓ Control servos (payload release)
- ✓ Switch between flight modes

**Raspberry Pi ADDS (Optional):**
- ✓ Computer vision (flag detection)
- ✓ GPS calculation from images
- ✓ High-level mission logic
- ✓ Dynamic waypoint generation

**You DON'T Need:**
- ❌ Ground vehicle programming (it's just a weight)
- ❌ Complex AI/ML training
- ❌ ROS (too complex)
- ❌ Real-time obstacle avoidance sensors
- ❌ Custom flight control algorithms

### Development Timeline

**Week 1-4:** Manual flight mastery
**Week 5-8:** Autonomous basics
**Week 9-10:** Vision system integration
**Week 11-12:** Full mission practice

**Total:** 12 weeks from zero to competition-ready

### Expected Competition Results

- Mission 1: 170-180 points
- Mission 2: 180-200 points
- Design Reports: 100 points
- Flight Readiness: 150 points
- **Total: 600-630 / 650 points** - Very competitive!

---

**Your strategy is excellent! This guide covers everything you need to understand the system architecture. Next, refer to the implementation guide for actual code and execution details.**
