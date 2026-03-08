# Complete Simulation & Testing Plan
## Virtual + Hardware Testing Without Flying

---

## TABLE OF CONTENTS
1. [Overview](#overview)
2. [Environment Setup](#environment-setup)
3. [Phase 1: Simulation Only](#phase-1-simulation-only)
4. [Phase 2: Hardware Integration](#phase-2-hardware-integration)
5. [Phase 3: End-to-End Testing](#phase-3-end-to-end-testing)
6. [Phase 4: Server Integration](#phase-4-server-integration)
7. [Pre-Flight Validation](#pre-flight-validation)

---

## OVERVIEW

```
Testing Strategy:
┌──────────────────────────────────────────────────┐
│                                                  │
│  Phase 1: Simulation (Virtual)                  │
│  ├─ APM2.8 SITL (Software In The Loop)         │
│  ├─ Virtual drone flying                        │
│  └─ No hardware needed yet                      │
│                                                  │
│  Phase 2: Hardware (Non-Flying)                 │
│  ├─ Connect real APM2.8 (no props)             │
│  ├─ Connect real Raspberry Pi                   │
│  ├─ Connect real SIM800L (no flight)           │
│  └─ Test all hardware individually              │
│                                                  │
│  Phase 3: Integration (Bench Testing)           │
│  ├─ APM2.8 + RPi communication                 │
│  ├─ RPi + SIM800L communication                │
│  ├─ Complete data flow on workbench            │
│  └─ NO drone assembly yet                       │
│                                                  │
│  Phase 4: Server & Dashboard                    │
│  ├─ ThingSpeak account setup                   │
│  ├─ Telemetry data upload test                 │
│  ├─ Dashboard visualization                    │
│  └─ Ground station integration                 │
│                                                  │
│  Phase 5: Pre-Flight Checklist                  │
│  ├─ Final integration test                     │
│  ├─ All systems go/no-go                       │
│  └─ Ready for actual flight                    │
│                                                  │
└──────────────────────────────────────────────────┘
```

**Total Time: 2-3 days of testing (no flying)**

---

## ENVIRONMENT SETUP

### Requirements

**Windows/Mac/Linux Laptop:**
```
├─ ArduPilot SITL (Simulation)
├─ Mission Planner or QGroundControl
├─ Python 3.7+ with pymavlink
├─ Git (for ArduPilot source)
└─ Virtual machine (optional - Ubuntu 20.04)
```

**Raspberry Pi (separate, for Phase 2+):**
```
├─ Raspberry Pi OS (latest)
├─ Python 3.7+
├─ PySerial library
├─ Git client
└─ WiFi connection
```

**Hardware (for Phase 2+):**
```
├─ APM2.8 + USB cable (NO drone, NO props)
├─ Raspberry Pi 4B + USB power supply
├─ SIM800L + breadboard + wires (NO SIM card yet)
├─ Laptop with USB ports
└─ Network router with WiFi/Ethernet
```

---

## PHASE 1: SIMULATION ONLY

### Step 1.1: Install ArduPilot SITL

**On Windows (PowerShell as Administrator):**

```bash
# Install dependencies
pip install pymavlink
pip install pexpect
pip install dronekit
pip install dronekit-sitl

# Download and setup ArduPilot
git clone https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git checkout Copter-4.0   # Stable version
```

**On Mac/Linux:**
```bash
# Install dependencies
sudo apt-get update
sudo apt-get install python3-dev python3-opencv python3-wxgtk4.0 python3-pip python3-matplotlib python3-lxml python3-pygame
pip3 install pymavlink pexpect dronekit dronekit-sitl

# Setup ArduPilot
git clone https://github.com/ArduPilot/ardupilot.git
```

---

## PHASE 2: HARDWARE INTEGRATION (Bench Testing)

### Test APM2.8 Connection

```bash
# Connect APM2.8 via USB to laptop
# In Mission Planner:
1. Click "Connect" dropdown
2. Select COM port (APM2.8)
3. Select 115200 baud
4. Click "Connect"

# Expected: Green "Connected" indicator
```

---

## PHASE 3: END-TO-END TESTING

Complete data flow testing is described in file 14.

---

## PHASE 4: SERVER INTEGRATION

Setup ThingSpeak (free account) for telemetry storage and viewing.

---

## COMPLETE TESTING SUITE

See file 14 for all copy-paste ready test scripts.

---

## TESTING CHECKLIST

**Before you fly, verify ALL of these:**

```
SIMULATION TESTS:
☐ SITL starts and shows virtual drone
☐ Can arm/disarm in simulation
☐ Can takeoff and land virtually
☐ MAVLink messages received correctly

HARDWARE TESTS (Bench Only):
☐ APM2.8 powers on (LED blinking)
☐ APM2.8 connects via USB to Mission Planner
☐ GPS gets 3D lock (2-3 minutes, near window)
☐ Raspberry Pi powers on
☐ SIM800L powers on (LED visible)

INTEGRATION TESTS:
☐ APM2.8 UART → RPi works (data received)
☐ RPi → SIM800L communication works
☐ Data successfully logs to file

SERVER TESTS:
☐ ThingSpeak account created
☐ Test data uploading successful
☐ Can read data back from ThingSpeak API
☐ Graphs visible on ThingSpeak channel

FAILSAFE TESTS:
☐ APM2.8 RTL mode programmed
☐ Geofence set (500m radius, 150m altitude)
☐ Battery failsafe set (10.0V for 3S)
```

---

## NEXT STEPS

1. Complete all tests in this plan
2. Use file 14 for Linux implementation
3. Transfer configs to drone hardware
4. Do outdoor bench test with GPS lock
5. Ready for first actual flight!

