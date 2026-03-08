# APM2.8 Configuration Guide
## ArduPilot Setup for Telemetry Communication

---

## TABLE OF CONTENTS
1. [Overview](#overview)
2. [ArduPilot Firmware Installation](#ardupilot-firmware-installation)
3. [Mission Planner Connection](#mission-planner-connection)
4. [Telemetry Port Configuration](#telemetry-port-configuration)
5. [MAVLink Protocol Setup](#mavlink-protocol-setup)
6. [Sensor Calibration](#sensor-calibration)
7. [Safety Parameters](#safety-parameters)
8. [Testing Configuration](#testing-configuration)
9. [Troubleshooting](#troubleshooting)

---

## OVERVIEW

The APM2.8 runs **ArduCopter firmware** which:
- Controls the drone motors and flight behavior
- Manages sensors (GPS, IMU, Compass, Barometer)
- Communicates flight data via MAVLink protocol
- Listens for commands from Raspberry Pi

**Our goal:** Configure APM2.8 so it sends telemetry data through the Raspberry Pi to the ground station.

---

## ARDUPILOT FIRMWARE INSTALLATION

### Step 1: Download Mission Planner

1. Go to: https://ardupilot.org/planner/docs/mission-planner-installation.html
2. Download **Mission Planner** (Windows only, requires .NET Framework)
3. Install it on your ground laptop

**Why Mission Planner?**
- Flash new firmware to APM2.8
- Configure parameters
- Test communication
- Plan missions

---

### Step 2: Flash ArduCopter Firmware

**Hardware needed:**
- Laptop with Mission Planner
- USB cable (USB-A to Micro-USB or Mini-USB for APM2.8)

**Steps:**

1. **Connect APM2.8 to laptop via USB**
   - Use the USB cable (small connector on side of APM2.8)
   - LED should blink (yellow/green)

2. **Open Mission Planner**
   - Double-click Mission Planner icon
   - Wait for it to fully load

3. **Select COM Port**
   - Top right: Select COM port (e.g., "COM3")
   - Should detect APM2.8 automatically
   - Baud rate: Select "57600" (standard for APM2.8)

4. **Flash Firmware**
   - Menu: `Ctrl+Z` (or Tools → Firmware)
   - Select aircraft type: **Quadcopter X** (or your frame type)
   - Select "ArduCopter" from list
   - Click desired version (4.0 or 4.1 - stable versions)
   - Click "Install"
   - Wait 2-5 minutes while flashing
   - When done: "Done uploading" message

5. **Verify Firmware**
   - Disconnect and reconnect USB
   - Click "Connect" button top-left
   - Should see green "CONNECTED" status
   - Check firmware version in bottom left

### Firmware Version Recommendation
- **Minimum:** ArduCopter 3.6.0 (stable)
- **Recommended:** ArduCopter 4.0+ (latest stable)
- **Latest:** ArduCopter 4.1+ (newest features)

For this project: **Use ArduCopter 4.0 or 4.1**

---

## MISSION PLANNER CONNECTION

### Initial Connection Setup

1. **USB Connection (for configuration)**
   ```
   Laptop USB → APM2.8 USB connector
   Settings → Select COM port
   Baud: 57600
   Click "Connect" button
   ```

2. **Expected indicators:**
   - Green "CONNECTED" text appears
   - Default flight mode shows as "STABILIZE"
   - GPS status shows "No Fix" (normal for disarmed indoors)
   - Battery voltage displays
   - Log dropdown switches to "Disarm"

3. **If connection fails:**
   - Check USB port in Windows Device Manager
   - Try different USB port
   - Restart Mission Planner
   - Restart APM2.8 (disconnect/reconnect battery)

---

## TELEMETRY PORT CONFIGURATION

### What is Telemetry Port?

APM2.8 has a dedicated serial port for telemetry (separate from GPS):
- **Main purpose:** Send flight data to ground station/companion computer
- **Baud rate:** 57600 (industry standard)
- **Protocol:** MAVLink (lightweight, reliable)
- **Connection:** UART1 on APM2.8 (3 pins: TX, RX, GND)

### Configure Telemetry Port in Mission Planner

1. **Open Configuration**
   - Menu: `CONFIG` tab (top left)
   - Select: "Full Parameter List"
   - Search for telemetry parameters

2. **Find and Configure SERIALn Parameters**

   **Search for:** `SERIAL1`
   - SERIAL1_PROTOCOL = 1 (MAVLink)
   - SERIAL1_BAUD = 57 (57600 baud)
   - SERIAL1_SBAUD = 57 (same baud)

   ```
   SERIAL1_PROTOCOL = 1       ← Enable MAVLink on port 1
   SERIAL1_BAUD = 57          ← Baud rate 57600
   SERIAL1_SBAUD = 57         ← Secondary baud (same)
   ```

3. **Find and Configure GPS**

   **Search for:** `SERIAL2`
   - SERIAL2_PROTOCOL = 5 (GPS)
   - SERIAL2_BAUD = 38 (38400 baud)

   ```
   SERIAL2_PROTOCOL = 5       ← Enable GPS on port 2
   SERIAL2_BAUD = 38          ← Baud rate 38400
   ```

4. **Save Parameters**
   - Click "Write Params" button (bottom right)
   - Wait for "Row marked has been changed" popup
   - APM2.8 reboots automatically

### Parameter Reference Table

| Parameter | Value | Meaning |
|-----------|-------|---------|
| SERIAL1_PROTOCOL | 1 | MAVLink telemetry protocol |
| SERIAL1_BAUD | 57 | 57600 baud (5 = 50, 57 = 57600) |
| SERIAL1_SBAUD | 57 | Secondary baud rate (same as BAUD) |
| SERIAL2_PROTOCOL | 5 | GPS protocol |
| SERIAL2_BAUD | 38 | 38400 baud |
| SERIAL3_PROTOCOL | 1 | Optional serial 3 (more ports) |
| SERIAL3_BAUD | 57 | Same as telemetry |

---

## MAVLINK PROTOCOL SETUP

### What is MAVLink?

**MAVLink** = Micro Air Vehicle Link protocol

A standardized message format for communicating with drones:
```
[Start] [Length] [Seq] [SysID] [CompID] [MsgType] [Payload] [CRC]
  0xFE    1-255    0-100  1-255   0-255   0-255    0-255   16-bit
```

**Why MAVLink?**
- ✓ Lightweight (low bandwidth on slow links)
- ✓ Reliable (CRC checksum detects errors)
- ✓ Standardized (works with all ArduPilot drones)
- ✓ Fast (good for real-time data)

### Common MAVLink Messages

Your telemetry system will receive and process these messages:

```python
# Message ID and Purpose

HEARTBEAT (1)
├─ Timestamp every second
├─ Flight mode
├─ Health status
└─ Armed/disarmed state

SYSTEM_TIME (2)
├─ Unix timestamp
└─ Time since boot

GPS_RAW_INT (24)
├─ Latitude, Longitude
├─ Altitude (MSL)
├─ Velocity
└─ Number of satellites

VFR_HUD (74)
├─ Altitude (AGL - above ground level)
├─ Groundspeed
├─ Airspeed
├─ Climb rate
├─ Heading
└─ Throttle percentage

BATTERY_STATUS (147)
├─ Battery voltage
├─ Battery current
├─ Remaining capacity %
└─ Battery ID

ATTITUDE (30)
├─ Roll angle
├─ Pitch angle
├─ Yaw angle
├─ Roll rate
├─ Pitch rate
└─ Yaw rate

HOME_POSITION (242)
├─ Home GPS position
├─ Altitude at home
└─ Heading at home

EXTENDED_SYS_STATE (245)
├─ Vehicle state
├─ Motor health
└─ System warnings
```

### Enable Telemetry Messages

By default, APM2.8 sends most messages automatically on telemetry port.

To verify what's being sent:

1. Open Mission Planner
2. Connect via USB
3. Go to "Data" tab (bottom)
4. View incoming messages in real-time
5. You should see messages like:
   - HEARTBEAT
   - GPS_RAW_INT
   - VFR_HUD
   - BATTERY_STATUS

---

## SENSOR CALIBRATION

Before your drone flies, calibrate all sensors. This ensures accurate telemetry data.

### 1. Accelerometer Calibration

**In Mission Planner:**
1. Click "CONFIG" tab
2. Select "Mandatory Hardware"
3. Click "Calibrate Accel"
4. Place drone on LEVEL surface
5. Click OK
6. Place drone on each side (6 positions total)
7. Wait for beep on each position
8. When done: "Calibration complete" message

**Why?** Accelerometer tells drone if it's tilted. Bad calibration = unstable flight.

### 2. Compass Calibration

**In Mission Planner:**
1. Click "CONFIG" tab
2. Select "Mandatory Hardware"
3. Click "Compass" → "Calibrate Compass"
4. Rotate drone slowly in all directions
5. Complete at least 2-3 full rotations
6. When complete: "Calibration complete" message

**Why?** Compass tells drone which direction is North. Bad calibration = wrong heading.

### 3. Radio/RC Calibration

**In Mission Planner:**
1. Click "CONFIG" tab
2. Select "Mandatory Hardware"
3. Click "Radio Calibration"
4. Move each stick to extremes:
   - Throttle: fully up, fully down
   - Yaw: fully left, fully right
   - Pitch: fully forward, fully backward
   - Roll: fully left, fully right
5. Move all switches to both positions
6. Click "Calibrate"

**Why?** Ensures RC transmitter commands are correctly mapped.

### 4. Level Horizon

**In Mission Planner:**
1. Click "CONFIG" tab
2. Select "Mandatory Hardware"
3. Hover drone indoors or outdoors with good GPS
4. Fly in STABILIZE mode briefly to level horizon
5. Click "Calibrate Level" (if needed)

**Why?** Makes sure drone considers "level" correctly.

---

## SAFETY PARAMETERS

Critical parameters to set for safe autonomous flight:

### GPS Fence (Geofence)
```
Fence_Enable = 1           ← Turn on geofence
Fence_Type = 11            ← Cylinder (vertical)
Fence_Radius = 500         ← Max distance 500m
Fence_Alt_Max = 150        ← Max altitude 150m
Fence_Action = 1           ← Return to Launch if breached
```

### Failsafe Settings
```
FS_THR_ENABLE = 1          ← Enable throttle failsafe
FS_THR_VALUE = 800         ← Failsafe triggers below 800 (RC off)
FS_THR_ACT = 1             ← Action: RTL (return to launch)
FS_TIMEOUT = 3             ← Wait 3 sec before RTL
FS_GPS_ENABLE = 1          ← Enable GPS failsafe
```

### Battery Monitor
```
BATT_MONITOR = 4           ← Use battery voltage/current
BATT_CAPACITY = 5000       ← Battery capacity in mAh
BATT_LOW_VOLT = 10.5       ← Low battery warning at 10.5V
BATT_CRT_VOLT = 10.0       ← Critical battery at 10.0V (force land)
BATT_CRT_MAH = 1000        ← Land when 1000mAh remains
```

### RC in RC OUT
```
Min throttle = 1000        ← Lowest motor speed (% PWM)
Max throttle = 2000        ← Highest motor speed (% PWM)
RC_FEEL_RP = 25            ← Roll/pitch responsiveness
RC_FEEL_YAW = 50           ← Yaw responsiveness
```

**To set these in Mission Planner:**
1. Go to CONFIG → Full Parameter List
2. Search for parameter name
3. Change value
4. Click "Write Params"

---

## TESTING CONFIGURATION

### Test 1: USB Connection & Data Flow
```bash
# Terminal on Raspberry Pi (after wiring)
cat /dev/ttyAMA0 | hexdump -C

# You should see hex values appearing continuously
# This shows APM2.8 is sending MAVLink data
```

### Test 2: Telemetry Data Verification

**In Mission Planner:**
1. Connect via USB to APM2.8
2. Go to "Data" tab
3. Watch incoming messages
4. Should see:
   - HEARTBEAT every 1 second
   - GPS data (if GPS has lock)
   - Battery voltage
   - Flight mode status
5. Click "Save log" to record data

### Test 3: Serial Communication

**Verify UART port is working:**
1. Connect only Raspberry Pi to APM2.8 (pull USB)
2. On RPi terminal:
   ```bash
   ls -l /dev/ttyAMA*
   # Should show /dev/ttyAMA0 (UART0 for APM)
   ```

3. Run serial read test:
   ```bash
   stty -F /dev/ttyAMA0 speed 57600
   timeout 10 cat /dev/ttyAMA0 | hexdump -C
   # Should show continuous data (hex values)
   ```

---

## TROUBLESHOOTING

### Problem: No GPS Fix (GPS shows "No Fix")

**Symptoms:**
- GPS status in Mission Planner shows "No Fix"
- GPS_RAW_INT shows 0 satellites

**Solutions:**
1. Make sure you're outdoors with clear sky view
2. Wait 3-5 minutes (GPS takes time to lock)
3. Check GPS wiring:
   - GPS TX → APM RX2 (blue)
   - GPS RX → APM TX2 (yellow)
   - GND → GND (black)
4. Verify GPS baud rate is 38400:
   - SERIAL2_BAUD = 38
   - SERIAL2_PROTOCOL = 5

---

### Problem: No Telemetry Data on Serial Port

**Symptoms:**
- Can connect in Mission Planner but no data flowing
- When running `cat /dev/ttyAMA0`, nothing appears

**Solutions:**
1. Verify UART wiring:
   - APM TX1 → RPi RX (GPIO 15 / Pin 10)
   - APM RX1 → RPi TX (GPIO 14 / Pin 8)
   - APM GND → RPi GND
2. Check baud rate: SERIAL1_BAUD = 57
3. Reboot APM2.8 after parameter changes
4. Try higher timeout: `timeout 30 cat /dev/ttyAMA0`
5. Check with oscilloscope if available (should see square wave)

---

### Problem: Weird Characters in Serial Data

**Symptoms:**
- Running `cat /dev/ttyAMA0` shows weird symbols
- Python serial read shows garbage data

**Cause:**
- Baud rate mismatch

**Solution:**
1. Verify both sides are 57600:
   - APM2.8: SERIAL1_BAUD = 57
   - RPi: stty speed 57600

2. Test baud rate:
   ```bash
   # Test different rates
   for speed in 9600 19200 38400 57600 115200; do
     stty -F /dev/ttyAMA0 speed $speed
     echo "Testing $speed..."
     timeout 2 cat /dev/ttyAMA0 | head -20
   done
   ```

---

### Problem: Drone Won't Arm

**Symptoms:**
- "Pre-arm check failed" message in Mission Planner
- Red message at top of screen

**Common causes:**
1. Compass not calibrated → Recalibrate compass
2. Accelerometer not calibrated → Recalibrate accel
3. GPS "No Fix" → Get GPS lock outdoors
4. Battery voltage too low → Charge battery
5. RC calibration wrong → Recalibrate RC

**Fix:**
1. Go to "CONFIG" → "Mandatory Hardware"
2. Calibrate any failed sensors
3. Check messages in "Messages" tab
4. Fix each issue one by one
5. Try arming again

---

## NEXT STEPS

1. Flash firmware and calibrate all sensors
2. Verify telemetry data is flowing
3. Proceed to **07-sim800l-setup.md** to configure the GSM module

