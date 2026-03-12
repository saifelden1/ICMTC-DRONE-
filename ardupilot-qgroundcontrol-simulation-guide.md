# ArduPilot with QGroundControl: Simulation Guide

## Overview
This guide provides step-by-step instructions to simulate a drone using ArduPilot and QGroundControl on a Linux system. It covers the simplest setup for simulation, sending commands to the drone, and configuring QGroundControl.

---

## Prerequisites

1. **Linux System**: Ensure you are running a Linux distribution (e.g., Ubuntu).
2. **Install ArduPilot SITL (Software In The Loop)**:
   - Open a terminal and run:
     ```bash
     sudo apt update
     sudo apt install -y git python3 python3-pip
     pip install --user pymavlink mavproxy
     ```
   - Clone the ArduPilot repository:
     ```bash
     git clone https://github.com/ArduPilot/ardupilot.git
     cd ardupilot
     git submodule update --init --recursive
     ```
   - Install SITL dependencies:
     ```bash
     Tools/environment_install/install-prereqs-ubuntu.sh -y
     . ~/.profile
     ```
   - Build SITL:
     ```bash
     ./waf configure --board sitl
     ./waf build
     ```
3. **Install QGroundControl**:
   - Download the AppImage from the official website: [QGroundControl Downloads](http://qgroundcontrol.com/)
   - Make the file executable:
     ```bash
     chmod +x ./QGroundControl.AppImage
     ```
   - Run QGroundControl:
     ```bash
     ./QGroundControl.AppImage
     ```

---

## Step 1: Start ArduPilot SITL Simulation

1. Navigate to the ArduPilot directory:
   ```bash
   cd ardupilot/ArduCopter
   ```
2. Start SITL with a basic quadcopter model:
   ```bash
   ../Tools/autotest/sim_vehicle.py -v ArduCopter -f quad --console --map
   ```
   - This will launch the SITL console and a map interface.

---

## Step 2: Connect QGroundControl to SITL

1. Open QGroundControl.
2. Ensure your computer and SITL are on the same network.
3. QGroundControl should automatically detect the SITL instance via MAVLink.
4. If not, manually add the connection:
   - Go to **Application Settings** > **Comm Links**.
   - Add a new UDP connection:
     - **Protocol**: UDP
     - **Port**: 14550
   - Save and connect.

---

## Step 3: Configure QGroundControl

1. **Vehicle Setup**:
   - Go to the **Vehicle Setup** tab.
   - Configure the following:
     - **Frame Type**: Select "Quadcopter".
     - **Sensors**: Calibrate accelerometer, gyroscope, and compass (if required).
     - **Radio**: Calibrate RC transmitter (if connected).
2. **Mission Planning**:
   - Go to the **Plan** tab.
   - Add waypoints by clicking on the map.
   - Set altitude and actions for each waypoint.
   - Upload the mission to the drone.
3. **Failsafe Settings**:
   - Configure Return-to-Launch (RTL) and geofencing options.

---

## Step 4: Sending Commands to the Drone

### Using QGroundControl:
- Use the **Fly** tab to arm, take off, start a mission, land, or RTL.

### Using MAVProxy (Full Command Reference):

Connect to SITL:
```bash
mavproxy.py --master=udp:127.0.0.1:14550
```

---

#### 🔐 Arming / Disarming
```bash
arm throttle          # Arm motors (required before takeoff)
arm throttle force    # Force arm even if pre-arm checks fail (simulation only)
disarm                # Disarm motors
disarm force          # Force disarm immediately
```

---

#### ✈️ Flight Modes
```bash
mode GUIDED           # Guided mode — accept commands from script/GCS
mode STABILIZE        # Manual stabilized flight
mode LOITER           # Hold position (GPS required)
mode AUTO             # Execute uploaded mission
mode RTL              # Return to launch point and land
mode LAND             # Land at current position
mode ALT_HOLD         # Hold altitude, manual horizontal control
mode POSHOLD          # Full position hold
mode BRAKE            # Stop and hold position immediately
mode ACRO             # Full manual acrobatic mode
```

---

#### 🚀 Takeoff & Landing
```bash
takeoff 10            # Takeoff to 10 meters altitude
mode LAND             # Land at current position
mode RTL              # Return to home and land
```

---

#### 📍 Navigation (GUIDED mode only)
```bash
# Fly to GPS coordinates (lat, lon, alt)
guided -35.363261 149.165230 20

# Fly relative direction
guided FORWARD 50     # Fly 50m forward
guided BACK 30        # Fly 30m backward
guided LEFT 20        # Fly 20m left
guided RIGHT 20       # Fly 20m right
guided UP 5           # Climb 5m
guided DOWN 5         # Descend 5m
```

---

#### 📋 Mission Commands (AUTO mode)
```bash
wp list               # List all uploaded waypoints
wp load mission.txt   # Load waypoints from a file
wp save mission.txt   # Save current waypoints to a file
wp clear              # Clear all waypoints
wp set 3              # Jump to waypoint number 3
wp loop               # Toggle mission looping on/off
mode AUTO             # Start executing the mission
mission resume        # Resume a paused mission
```

---

#### 📡 Telemetry & Status
```bash
status                # Show full vehicle status
status EKF            # Show EKF (GPS/IMU fusion) status
bat                   # Show battery voltage and current
gps                   # Show GPS status and fix type
attitude              # Show roll, pitch, yaw
groundspeed           # Show current ground speed
airspeed              # Show current airspeed
```

---

#### ⚙️ Parameter Management
```bash
param show             # List all parameters
param show ARMING*     # Show all arming-related parameters
param set ARMING_CHECK 0        # Disable pre-arm checks (simulation)
param set PILOT_SPEED_UP 250    # Set max climb speed (cm/s)
param set WPNAV_SPEED 500       # Set waypoint nav speed (cm/s)
param set RTL_ALT 1500          # Set RTL altitude (cm) = 15m
param fetch                     # Re-fetch all params from vehicle
param save params_backup.parm   # Save params to file
param load params_backup.parm   # Load params from file
```

---

#### 🔧 Servo / Payload Control
```bash
# Trigger a servo (e.g., payload drop mechanism)
# servo set <channel> <PWM_value>
servo set 9 1900      # Move servo on channel 9 to 1900 (open/release)
servo set 9 1100      # Move servo on channel 9 to 1100 (close/retract)

# Set RC channel override
rc 1 1500             # Set roll to center (1500 = neutral)
rc 3 1000             # Set throttle to min
```

---

#### 📷 Camera / Gimbal
```bash
# Trigger camera
do_digicam_control 1

# Set gimbal angle (degrees)
# mount_control <pitch> <roll> <yaw>
mount_control -90 0 0     # Point camera straight down
mount_control 0 0 0       # Point camera forward
```

---

#### 🛠️ Useful Utilities
```bash
log list              # List onboard logs
log download 1        # Download log file #1
log erase             # Erase all logs

reboot                # Reboot the flight controller
help                  # Show all available commands
exit                  # Exit MAVProxy

# Set data stream rate (messages per second)
set streamrate 10

# Show incoming MAVLink messages
link                  # Show link status
message ATTITUDE      # Print ATTITUDE messages as they arrive
```

---

#### 🧪 Simulation-Specific
```bash
# Simulate RC failsafe
param set FS_THR_ENABLE 1
param set FS_THR_VALUE 975

# Speed up simulation
set speedup 2         # Run simulation at 2x speed
set speedup 1         # Back to realtime

# Set home location
set home -35.363261 149.165230 584   # lat lon alt
```

---

### Quick Mission Test Sequence (copy-paste into MAVProxy):
```bash
mode GUIDED
arm throttle
takeoff 15
guided -35.3630 149.1652 15
guided -35.3628 149.1655 15
guided -35.3625 149.1658 15
guided -35.3627 149.1660 15
mode RTL
```

---

## Step 5: Viewing GUIs

1. **QGroundControl**:
   - Provides a graphical interface for mission planning, telemetry, and vehicle control.
2. **SITL Console**:
   - Displays real-time logs and status updates.
3. **Map Interface**:
   - Visualizes the drone's position and mission progress.

---

## Additional Notes
- Ensure all software is up-to-date.
- For advanced configurations, refer to the [ArduPilot Documentation](https://ardupilot.org/) and [QGroundControl User Guide](https://docs.qgroundcontrol.com/).
- Always test in simulation before deploying to a real drone.
