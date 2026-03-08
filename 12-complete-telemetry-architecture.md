# Complete Telemetry System Architecture & Data Flow
## How APM2.8, Raspberry Pi, SIM800L, ArduPilot, and QGroundControl Work Together

---

## TABLE OF CONTENTS
1. [System Overview](#system-overview)
2. [Component Roles](#component-roles)
3. [Complete Data Flow](#complete-data-flow)
4. [Real-Time Timeline](#real-time-timeline)
5. [Data Processing Pipeline](#data-processing-pipeline)
6. [Two-Way Communication](#two-way-communication)

---

## SYSTEM OVERVIEW

Your telemetry system has **three independent communication paths**:

**Path 1: APM2.8 → Raspberry Pi → SIM800L → 2G Network → Ground Phone**
- Backup telemetry via SMS
- Works worldwide (GPS coordinates delivered as text)
- Low bandwidth, high reliability
- Latency: 2-10 seconds

**Path 2: APM2.8 ↔ 900MHz Radio ↔ QGroundControl (Primary)**
- Direct mission control
- High bandwidth, real-time
- Professional GCS interface
- Latency: 50-200ms
- Range: ~2km line-of-sight

**Path 3: APM2.8 → Raspberry Pi → Disk Logs (Backup)**
- Complete flight archive
- No network needed
- Used for post-flight analysis
- Stored on SD card

---

## COMPONENT ROLES

### 1. APM2.8: The Flight Brain
```
Continuous 400Hz loop:
├─ Read all sensors every 2.5ms
├─ Run control algorithms (PID loops)
├─ Output motor commands (PWM)
└─ Generate telemetry packets
   ├─ HEARTBEAT (every 1 sec)
   ├─ GPS_RAW_INT (every 1 sec)
   ├─ VFR_HUD (every 100ms)
   └─ BATTERY_STATUS (every 1 sec)

Output: Continuous MAVLink stream @ 57600 baud UART
```

### 2. Raspberry Pi: The Telemetry Gateway
```
Main function:
├─ Decode MAVLink from APM2.8
├─ Extract flight data (GPS, altitude, battery)
├─ Log to disk every second
├─ Format SMS (160 char limit) every 10 sec
└─ Send via SIM800L

Also:
├─ Listen for commands via SMS
├─ Forward commands to APM2.8
└─ Maintain reliable connection
```

### 3. SIM800L: The Wireless Modem
```
Continuous operation:
├─ Register on 2G GSM network
├─ Maintain signal (~30 sec intervals)
├─ Receive SMS from RPi (every 10 sec)
├─ Dial number + send message
└─ Return delivery status

Result: SMS arrives on ground phone 2-10 seconds later
```

### 4. ArduPilot Firmware: Flight Control
```
Telemetry management:
├─ Collect sensor data (GPS, IMU, compass, barometer)
├─ Calculate flight behavior
├─ Control motors to achieve stability
├─ Generate MAVLink messages automatically
└─ Send via UART @ 57600 baud

Failsafe logic:
├─ If no RC signal for 3 sec: RTL
├─ If battery critical: LAND
├─ If altitude limit reached: descend
└─ All pre-programmed (works without any comms)
```

### 5. QGroundControl: Professional GCS
```
Primary function:
├─ Connect via 900MHz radio
├─ Display live map with drone position
├─ Show real-time flight data
├─ Accept mission plans
├─ Send commands (RTL, mode change, etc)
└─ Record all telemetry to disk

Our SMS is backup:
├─ Runs independently
├─ Provides long-range tracking
├─ Allows recovery if radio link lost
└─ Shows GPS coordinates on phone
```

---

## COMPLETE DATA FLOW

### Scenario: 30-Second Flight

```
T=0s: Pre-Flight
────────────────
Raspberry Pi: Boots, connects to APM2.8 @ 57600 baud
APM2.8: Running ArduCopter firmware, waiting for commands
SIM800L: Powered on, registering on 2G network
QGC: Connected via 900MHz radio
Ground Phone: Ready to receive SMS

T=5s: GPS Lock Achieved
──────────────────────
APM2.8 telemetry stream now includes:
├─ Latitude: 25.123456°
├─ Longitude: 55.567890°
├─ Altitude: 15.4m (current height)
├─ Satellites: 12 (3D fix)
└─ Velocity: 0 m/s

Raspberry Pi:
├─ Receives GPS_RAW_INT message
├─ Extracts GPS coordinates
├─ Stores in memory
└─ Logs to disk

QGC:
├─ Shows drone on map at coordinates
├─ "GPS: 12 satellites" indicator
└─ Ready to arm

T=10s: System Ready
──────────────────
All components synchronized:
├─ APM2.8: Disarmed, ready to fly
├─ Raspberry Pi: Telemetry service running
├─ SIM800L: Registered on network (+CREG: 2,1)
├─ QGC: Connected, showing all data
└─ Ground Phone: Awaiting first SMS

T=15s: Pilot Arms Drone
──────────────────────
Action: Move RC stick to arm position

APM2.8 response:
├─ Motors spin up to hover throttle
├─ HEARTBEAT now: armed=True
├─ Telemetry updates continuously

Raspberry Pi detects:
├─ HEARTBEAT now shows: armed=True
├─ Updates in-memory telemetry
├─ Countdown to first SMS (5 seconds remaining)

QGC shows:
├─ "ARMED" status (red indicator)
├─ Throttle percentage (rising)

T=20s: FIRST SMS TRANSMISSION
─────────────────────────────
Raspberry Pi (scheduled SMS @ 10-second interval):
├─ Read current telemetry from memory
├─ Example data:
│  ├─ lat: 25.123456
│  ├─ lon: 55.567890
│  ├─ alt: 15.4m
│  ├─ bat: 12.05V
│  ├─ spd: 0 m/s
│  ├─ mode: "STABILIZE"
│  └─ armed: True
│
├─ Format as SMS (56 characters):
│  └─ "GPS:25.1235,55.5679 Alt:15m Bat:12.1V Arm"
│
└─ Send via SIM800L:
   ├─ AT+CMGF=1 (set text mode)
   ├─ AT+CMGS="+201234567890" (set number)
   ├─ (type SMS text)
   ├─ Ctrl+Z (send)
   └─ Wait for response (+CMGS: 1 OK)

SIM800L:
├─ Receives SMS from RPi via UART
├─ Dials network to SMSC (SMS Service Center)
├─ Sends message (binary format)
├─ Waits for confirmation
├─ Returns status to RPi

GSM Network:
├─ SIM800L → Base station (wireless, ~1km)
├─ Base station → SMSC
├─ SMSC → Carrier routing
├─ Carrier → Ground phone network

Ground Phone (at T=22-25s):
├─ SMS arrives from SIM800L
├─ Message: "GPS:25.1235,55.5679 Alt:15m Bat:12.1V Arm"
├─ Display shows: Drone arming confirmed, hovering

T=25s: Takeoff Begins
────────────────────
Pilot increases throttle on RC transmitter

APM2.8:
├─ Motors increase speed
├─ Drone accelerates upward
├─ Barometer detects pressure change
├─ Telemetry updates:
│  ├─ Altitude: 15m → 20m → 25m
│  ├─ Climb_rate: +1.5 m/s
│  └─ Throttle: 50%

Raspberry Pi:
├─ Continuously reads new MAVLink
├─ Updates memory with:
│  ├─ altitude: 25.3
│  ├─ climb_rate: 1.5
│  └─ timestamp: current time
├─ Logs to disk (one JSON line per log cycle)

QGC:
├─ Altitude meter rises (real-time)
├─ Climb rate gauge shows: +1.5 m/s
├─ Graph updates every 100ms
└─ Very responsive feedback

T=30s: SECOND SMS TRANSMISSION
──────────────────────────────
Raspberry Pi (scheduled SMS @ 30-second mark):
├─ Latest telemetry:
│  ├─ lat: 25.123456 (unchanged, hovering)
│  ├─ lon: 55.567890 (unchanged)
│  ├─ alt: 25.3m (increased from 15m)
│  ├─ bat: 12.00V (slightly lower)
│  └─ spd: 0 m/s (still hovering)
│
├─ SMS: "GPS:25.1235,55.5679 Alt:25m Bat:12.0V Arm"
├─ Send via SIM800L (same process)

Ground:
├─ QGC: Continuous real-time display (no SMS needed)
├─ Ground Phone: SMS #2 arrives (at T=32-35s)
│  └─ Shows: Drone now at 25m altitude
└─ Ground Operator: Sees climbing progress

...Continue for duration of flight (every 10 seconds new SMS)...

T=55s: Drone at 50m, Moving Forward
────────────────────────────────────
Pilot moves RC stick forward while increasing throttle

APM2.8:
├─ Tilt drone forward (pitch angle ~15°)
├─ Increase motor speeds accordingly
├─ GPS shows movement (coordinates changing)
├─ Telemetry updates:
│  ├─ latitude: 25.1235 → 25.1237 (moving north)
│  ├─ longitude: 55.5679 → 55.5681 (moving east)
│  ├─ altitude: 50.2m (maintained at 50m)
│  ├─ groundspeed: 5.2 m/s (~10 km/h)
│  ├─ heading: 45° (northeast)
│  └─ pitch: -15° (tilted forward)

Raspberry Pi:
├─ New message flow from APM2.8
├─ Updates telemetry dict with new values
├─ Prepares SMS #6 in ~5 seconds

QGC:
├─ Real-time map shows:
│  ├─ Drone icon moves on map
│  ├─ Breadcrumb trail appears (flight path)
│  ├─ Heading arrow points northeast
│  ├─ Speed gauge: 5.2 m/s
│  └─ Altitude: 50m

Ground Phone:
├─ SMS #5 (still showing previous position from T=50s)
├─ SMS #6 arrives around T=60s
│  └─ "GPS:25.1237,55.5681 Alt:50m Bat:11.85V Arm"
└─ Shows: Drone moved northeast, still at 50m

...Continue for one minute total...

T=60s: Landing
───────────────
Pilot reduces throttle

APM2.8:
├─ Motor speeds decrease
├─ Drone descends (barometer detects)
├─ Telemetry shows declining altitude
├─ Descent rate: ~1.5 m/s

T=65s: Touchdown
─────────────────
Altitude reaches 0.2m (on ground)

Pilot disarms

APM2.8:
├─ Motors shut down
├─ HEARTBEAT: armed=False
├─ Flight mode: STABILIZE (not flying)

T=70s: FINAL SMS
────────────────
SMS #7 shows landing complete:
├─ GPS: Final landing coordinates
├─ Alt: 0m
├─ Bat: 11.2V (power consumed)
├─ Mode: DISARMED

Post-Flight Analysis:
├─ Raspberry Pi: Telemetry service still running
├─ Total SMSes sent: 7 (one every ~10 seconds)
├─ Total log entries: ~60+ (one per second)
├─ Log file size: ~5-10KB
├─ Flight duration: 70 seconds
├─ Max altitude reached: 50m
├─ Max speed: 5.2 m/s
├─ Battery consumed: 1.4V (11.8V → 10.4V)
└─ Distance traveled: ~300 meters round-trip

QGC Analysis:
├─ Full flight path visible on map
├─ Can export to CSV/KML
├─ Can replay flight (animation from start to end)
├─ All telemetry preserved in internal log

Disk Logs (Raspberry Pi):
├─ File: ~/telemetry_system/logs/telemetry_20260308.log
├─ 60+ JSON entries, one per second
├─ Complete backup of all flight data
├─ Can re-process at any time
└─ Used for post-flight analysis & judges
```

---

## REAL-TIME TIMELINE

### Complete 30-Minute Flight Summary

```
Time    APM2.8              Raspberry Pi        SIM800L         Ground
────────────────────────────────────────────────────────────────────
00:00   Disarmed, warming   Service starting    Booting up      QGC ready
00:30   GPS locked          Telemetry flowing   Registered      GPS appears
01:00   ARMED               SMS #1 sent         Sending SMS     SMS #1 ✓
02:00   Climbing 50m        SMS #2 sent         Network OK      SMS #2 ✓
03:00   Hovering 100m       SMS #3 sent         3/3 OK          SMS #3 ✓
05:00   Loiter 100m         SMS #5 sent         Continuous      SMS #5 ✓
10:00   Flying 120m         SMS #10 sent        10 SMS so far   10 SMS ✓
15:00   Distance 300m       SMS #15 sent        Network stable  SMS #15 ✓
20:00   Approaching home    SMS #20 sent        Signal OK       SMS #20 ✓
25:00   Descending 10m      SMS #25 sent        In coverage     SMS #25 ✓
30:00   LANDED 10.8V        Service running     30 SMS total    Landing ✓

Battery consumed: 11.8V → 10.8V (1.0V = ~10%)
Total SMS sent: 30 (1 per minute)
Total flight time: 30 minutes
Ground redundancy: QGC + SMS + Disk logs
Failsafe armed: RTL if any link lost
```

---

## DATA PROCESSING PIPELINE

### How Telemetry Flows Through Raspberry Pi

```
Step 1: SERIAL READ (continuous)
└─ APM2.8 sends MAVLink @ 57600 baud
   └─ ~1200 bytes/sec = continuous stream
      └─ Kernel buffers to /dev/ttyAMA0
         └─ Python script reads buffer
            └─ Look for 0xFE start byte (MAVLink marker)

Step 2: MESSAGE PARSING
└─ Extract message structure [0xFE][len][seq][id][payload][CRC]
   └─ Based on msg_id, decode payload:
      ├─ HEARTBEAT: armed state, flight mode
      ├─ GPS_RAW: coordinates, altitude
      ├─ VFR_HUD: heading, throttle, climb rate
      └─ BATTERY: voltage, current, remaining %

Step 3: MEMORY STORAGE
└─ Keep latest values in RAM (telemetry dict)
   └─ Always available for quick access
      └─ Updated every 100-1000ms

Step 4: DISK LOGGING (every 1 second)
└─ Append one JSON line per second
   └─ Format: {"timestamp": "...", "lat": 25.123, ...}
      └─ File grows: ~1KB per minute
         └─ 1 hour flight = ~60KB

Step 5: SMS FORMATTING (every 10 seconds)
└─ Read latest telemetry from memory
   └─ Format: "GPS:lat,lon Alt:X Bat:Y"
      └─ Keep under 160 characters

Step 6: TRANSMISSION (every 10 seconds)
└─ Send AT commands to SIM800L via UART1
   ├─ AT+CMGF=1 (text mode)
   ├─ AT+CMGS="+2201234567890" (phone)
   ├─ (SMS text)
   └─ Ctrl+Z (send)

Step 7: NETWORK DELIVERY
└─ SIM800L sends via GSM network
   └─ ~2-10 seconds to ground phone
      └─ Ground operator reads coordinates
         └─ Navigates to recovery location
```

---

## TWO-WAY COMMUNICATION

### Sending Commands FROM Ground TO Drone

**Method 1: Via QGroundControl (Fast)**
```
Operator clicks "RTL" in QGC interface
   ↓
QGC sends MAVLink SET_MODE command
   ↓
900MHz radio transmits to APM2.8
   ↓
APM2.8 executes RTL mode (return to launch)
   ↓
Latency: ~200ms
Result: Drone immediately responds
```

**Method 2: Via SMS (Backup)**
```
Operator sends SMS: "RTL"
   ↓
SIM800L receives SMS
   ↓
Raspberry Pi decodes SMS message
   ↓
RPi sends command to APM2.8 via UART
   ↓
APM2.8 switches to RTL
   ↓
RPi sends confirmation SMS back
   ↓
Latency: ~10-15 seconds total
Result: Works anywhere with cellular coverage
```

---

## CONCLUSION

Your system provides:
- **Real-time control** via QGroundControl (900MHz primary)
- **Backup telemetry** via SMS worldwide (no range limit)
- **Complete logging** on Raspberry Pi for analysis
- **Automatic failsafe** (RTL if any link lost)
- **Professional GCS** (ArduPilot + QGroundControl)
- **Redundancy on 3 paths** for maximum reliability

Perfect for ICMTC 2026 competition! 🚁

