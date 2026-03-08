# Final Integration & Assembly Guide
## Complete Telemetry System Integration with ArduPilot & QGroundControl

---

## TABLE OF CONTENTS
1. [System Integration Overview](#system-integration-overview)
2. [Physical Assembly](#physical-assembly)
3. [Software Integration](#software-integration)
4. [QGroundControl Integration](#qgroundcontrol-integration)
5. [Competition Setup](#competition-setup)
6. [Emergency Procedures](#emergency-procedures)
7. [Contingency Plans](#contingency-plans)

---

## SYSTEM INTEGRATION OVERVIEW

Your complete telemetry system combines:

```
┌─────────────────────────────────────────────────────────────┐
│                 DRONE (in-flight)                            │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  APM2.8 ─[UART]─→ Raspberry Pi ─[UART]─→ SIM800L            │
│    ▲                  ▲                       ▲              │
│    │ Throttle,       │ Process &              │ Send via     │
│    │ GPS, IMU        │ format data            │ cellular    │
│    │                 │                        │              │
│    └─ Sensor Data    └─ MAVLink Parser       └─ GSM/GPRS   │
│                                               ▼              │
│                                         [2G Network]        │
│                                               ▼              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│         GROUND STATION (laptop)                              │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────────┐   ┌──────────────────────┐    │
│  │   QGroundControl        │   │  SMS/GPRS Dashboard  │    │
│  │                         │   │                      │    │
│  │ • Live map              │   │ • GPS position       │    │
│  │ • Mission planning      │   │ • Battery status     │    │
│  │ • 900MHz telemetry      │   │ • Flight mode        │    │
│  │ • Video overlay         │   │ • Altitude graph     │    │
│  │ • Standard GCS          │   │ • Real-time updates  │    │
│  │                         │   │                      │    │
│  │ (Primary system)        │   │ (Backup system)      │    │
│  └─────────────────────────┘   └──────────────────────┘    │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## PHYSICAL ASSEMBLY

### Step 1: Drone Section (In-Flight)

**Install APM2.8, Raspberry Pi, SIM800L on drone:**

Installation checklist:

```
Physical Assembly:
☐ APM2.8 mounted on vibration dampeners
☐ Raspberry Pi mounted with 30mm clearance above APM
☐ SIM800L mounted on drone frame (away from compass)
☐ All three UART cables connected (checked 2x)
☐ All power connections verified

Component Check:
☐ APM2.8 LED blinking (blue/red)
☐ Raspberry Pi LED on (green)
☐ SIM800L LED blinking (indicates power)
☐ All antennas connected (GPS, SIM800L)

Wiring Verification:
☐ APM GND ↔ RPi GND (black cable)
☐ APM TX1 ↔ RPi GPIO 15 (orange cable)
☐ APM RX1 ↔ RPi GPIO 14 (yellow cable)
☐ SIM800L GND ↔ RPi GND (black cable)
☐ SIM800L TXD ↔ RPi GPIO 6 (orange cable)
☐ SIM800L RXD ↔ RPi GPIO 5 (yellow cable)
☐ SIM800L +BATT ↔ 3.8V regulator output (red cable)
```

---

### Step 2: Ground Station Section (Laptop)

**Set up ground receiving station:**

**Installation checklist:**

```
Ground Station Setup:
☐ 900MHz telemetry radio connected to APM2.8 (via drone)
  └─ USB dongle plugged into ground laptop
  └─ COM port detected in Windows Device Manager
  
☐ USB GSM modem connected to laptop (optional backup)
  └─ SIM card inserted and powered on
  └─ Antenna connected
  └─ COM port detected
  
☐ QGroundControl installed
  └─ Downloaded from http://qgroundcontrol.com
  └─ Latest stable version
  └─ Can connect to APM2.8 at 57600 baud
  
☐ SMS Receiver script ready
  └─ Python script on laptop
  └─ Configured for USB GSM modem COM port
  
☐ Internet connection available
  └─ For GPRS telemetry upload (if using)
  └─ For downloading maps in QGroundControl
```

---

## SOFTWARE INTEGRATION

### Drone-Side Integration

**File structure on Raspberry Pi:**

```
~/telemetry_system/
├── config.py                      # Main configuration
├── apm28_reader.py               # APM2.8 communication
├── sim800l_sender.py             # SIM800L communication
├── main_telemetry.py             # Main service (SELF-START)
├── requirements.txt              # Python dependencies
├── start_telemetry.sh            # Auto-start script
├── systemd/
│   └── telemetry.service         # systemd service file
├── logs/                         # Telemetry logs
└── data/
    └── latest_telemetry.json     # Latest data for dashboard
```

### Auto-Start on Raspberry Pi Boot

**Create systemd service:**

```bash
# Create service file
sudo nano /etc/systemd/system/telemetry.service
```

**Add this content:**

```ini
[Unit]
Description=Drone Telemetry Service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/telemetry_system
ExecStart=/home/pi/telemetry_system/venv/bin/python3 /home/pi/telemetry_system/main_telemetry.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable auto-start:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable telemetry.service
sudo systemctl start telemetry.service

# Check status
sudo systemctl status telemetry.service

# View logs
sudo journalctl -u telemetry.service -f
```

---

### Ground Station Integration

**File structure on Laptop:**

```
C:\telemetry_ground\
├── config.py
├── sms_receiver.py              # SMS telemetry receiver
├── gprs_receiver.py             # GPRS web server
├── dashboard.html               # Web dashboard
├── ground_dashboard.py          # Alternative dashboard
└── logs/
    └── telemetry_log.csv        # Historical data
```

---

## QGROUNDCONTROL INTEGRATION

### Setting Up Primary Telemetry Link

**For 900MHz or 433MHz telemetry radio:**

1. **Connect radio to laptop**
   ```
   Telemetry Radio USB ──→ Laptop USB port
   APM2.8 ─[UART1]─→ (wired on drone)
   ```

2. **Configure QGroundControl**
   - Launch QGroundControl
   - Click "Q" icon (top-left)
   - Select "Comm Links" or "Settings"
   - Click "Add" button
   - Type: Serial Link
   - Port: COM3 (find in Device Manager)
   - Baud Rate: 57600
   - Click "Connect"

3. **Expected result**
   - Green icon appears (connected)
   - Live map shows drone position
   - Telemetry data updates every second
   - Battery, altitude, GPS status visible

### Adding Our Backup Telemetry Link

**For SMS/GPRS backup (secondary):**

While QGroundControl handles primary telemetry, our backup works independently:

```
Real-time priority:
1. Primary: 900MHz Radio Link (QGroundControl)
   ├─ Distance: up to 2km
   ├─ Latency: 50-200ms
   ├─ Bandwidth: High
   └─ Used for: Primary mission control

2. Backup: Cellular SMS/GPRS (Our System)
   ├─ Distance: Unlimited (anywhere with coverage)
   ├─ Latency: 2-10s (SMS), 100-500ms (GPRS)
   ├─ Bandwidth: Low (SMS), Medium (GPRS)
   └─ Used for: Long-range tracking, emergency location

During flight:
├─ If 900MHz link is good: Use QGroundControl
├─ If 900MHz link lost: Fall back to SMS/GPRS
└─ If both lost: Use logs from RPi storage
```

---

## COMPETITION SETUP

### Pre-Competition Checklist (Week Before)

**System Verification:**
```
☐ Complete end-to-end test flight (2+ flights)
☐ Telemetry working for full 30-minute flight
☐ SMS working reliably in competition area
☐ QGroundControl connected and displaying data
☐ Backup SMS telemetry tracking drone accurately
☐ Battery endurance tested (15+ minutes)
☐ All calibrations current (compass, accel, radio)
```

**Data Logging:**
```
☐ Test flight logs saved to RPi
☐ Test flight logs backed up to laptop
☐ CSV export working (for judges if requested)
☐ Able to show playback of past flights
```

**Documentation:**
```
☐ System block diagram ready to explain
☐ Telemetry specs documented (range, frequency, etc.)
☐ All code commented for judges
☐ README file explaining system
☐ Troubleshooting guide for judges
```

---

### Competition Day Setup

**90 Minutes Before Flight:**

```
T-90 min: System Initialization
─────────────────────────────
☐ Assemble drone (motors, props, battery not connected)
☐ Power on Raspberry Pi (via battery connector)
☐ Verify APM2.8 boots (LED blinks)
☐ Verify SIM800L has power (LED on)
☐ Attach battery to drone
☐ Launch telemetry service
  └─ ssh pi@192.168.1.100
  └─ sudo systemctl start telemetry.service
☐ Verify service running
  └─ sudo systemctl status telemetry.service
☐ Verify logs being created
  └─ tail -f ~/telemetry_system/logs/telemetry_*.log

T-60 min: QGroundControl Setup
─────────────────────────────
☐ On laptop: Connect 900MHz telemetry radio to USB
☐ Launch QGroundControl
☐ Select proper COM port (check Device Manager)
☐ Verify connection: Green icon in QGC
☐ Check telemetry data:
  └─ GPS lock (should show coordinates)
  └─ Battery voltage (should be ~11.8-12.6V for 3S)
  └─ Flight mode (should be STABILIZE or ALT_HOLD)
  └─ Attitude (roll, pitch, yaw angles)

T-30 min: Mission Planning
──────────────────────────
☐ In QGroundControl: Load Mission 1 or Mission 2
☐ Upload waypoints to APM2.8
☐ Verify APM2.8 has waypoints stored
  └─ Should respond "Waypoints downloaded"
☐ Set home location (click home icon on map)
☐ Test Return-to-Launch (in safe area)
  └─ Should return to starting point

T-15 min: Final Checks
─────────────────────
☐ All propellers tight (try spinning by hand)
☐ Battery connector secure
☐ GPS antenna has clear sky view
☐ Telemetry antennas not bent
☐ Radio transmitter batteries fresh
☐ Phone receiving SMS regularly
  └─ Should get SMSes every 10 seconds

T-5 min: Ready to Arm
────────────────────
☐ Clear flight area (100m radius minimum)
☐ Observers in position
☐ Camera rolling (if recording)
☐ Double-check geofence settings
☐ One final telemetry check
  └─ GPS: 10+ satellites
  └─ Battery: > 11V
  └─ Flight mode: Ready for selected mode
```

---

## EMERGENCY PROCEDURES

### Loss of 900MHz Radio Link

**If QGroundControl shows "No Connection" but drone is flying:**

1. **Immediate action:**
   - Switch to STABILIZE mode manually (if RC works)
   - Or monitor SMS telemetry for drone location
   - Check if radio is powered on

2. **Recovery:**
   ```bash
   # On ground laptop
   
   # Try reconnecting QGC
   Comm Links → Try different COM port
   
   # Check radio LED on drone
   Should be blinking (green)
   
   # If still disconnected
   Switch to SMS-only monitoring
   ```

3. **Continue flight with SMS:**
   - Drone has automatic failsafe
   - Will RTL after 3 seconds if no signal
   - Monitor drone location via SMS
   - Can land manually if needed

### Loss of Cellular Network

**If SIM800L loses network signal:**

1. **System behavior:**
   - Main telemetry continues (APM2.8 data still flowing)
   - SMS transmission stops (no network)
   - QGroundControl still works (900MHz is independent)
   - Logs still saved to Raspberry Pi

2. **Recovery:**
   - Move to location with better coverage
   - Drone will auto-reconnect when signal returns
   - Queued messages may resend when connected

3. **Failover:**
   - Rely entirely on QGroundControl (900MHz)
   - Continue mission as planned
   - Log will be synced when SMS comes back online

---

## CONTINGENCY PLANS

### Plan A: Primary Everything Works (Ideal)

```
During Flight:
├─ QGroundControl shows live data
├─ SMS arrives every 10 seconds
├─ Telemetry logs to Raspberry Pi
├─ All three channels (900MHz, SMS, logs) in sync
└─ Perfect knowledge of drone state

Action: Continue mission normally
```

---

### Plan B: 900MHz Radio Fails (Moderate)

```
During Flight:
├─ QGroundControl loses connection ✓ FAIL
├─ SMS arrives every 10 seconds ✓ WORKS
├─ RPi logs telemetry to disk ✓ WORKS
└─ Two secondary sources confirm drone state

Actions:
1. Land drone using manual RC or RTL command (pre-programmed)
2. Check drone GPS position from SMS
3. Fly to drone location and recover
4. Analyze logs later to diagnose radio failure
```

---

### Plan C: SIM800L Fails (Minor)

```
During Flight:
├─ QGroundControl shows live data ✓ WORKS
├─ SMS not arriving ✓ FAIL
├─ RPi logs telemetry to disk ✓ WORKS
└─ Primary link is strong enough

Actions:
1. Continue mission using QGroundControl (primary)
2. No immediate action needed (backup is redundant)
3. After landing, can analyze logs from Raspberry Pi
```

---

### Plan D: Both Comms Fail (Worst Case)

```
During Flight:
├─ QGroundControl ✓ FAIL (900MHz lost)
├─ SMS ✓ FAIL (No network)
├─ RPi logs still recording ✓ WORKS
└─ Autopilot failsafe activates

Actions:
1. Drone has 256KB memory on APM2.8
2. Failsafe (RTL) already programmed
3. Drone returns to home automatically
4. Lands at home location
5. You walk to find drone (GPS known from last known position)

Recovery:
├─ Download logs from Raspberry Pi
├─ Analyze flight path in post-mission review
├─ Identify communication failure cause
└─ Fix for next flight
```

---

## NEXT STEPS FOR COMPETITION

1. Complete all integration steps
2. Run full system tests (all 8 unit tests pass)
3. Do 2-3 practice flights with telemetry
4. Create competition-day checklist
5. Brief team on telemetry data (what to monitor)
6. Document any unique findings in your setup
7. **Launch with confidence!**

Your telemetry system is now complete and integrated with ArduPilot + QGroundControl!

