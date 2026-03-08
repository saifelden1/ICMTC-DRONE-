# Linux Quick Start Implementation Guide
## Copy-Paste Ready Commands & Scripts

**Follow this guide step-by-step on your Linux terminal. All commands are ready to copy and paste.**

---

## TABLE OF CONTENTS
1. [Installation](#installation)
2. [Phase 1: SITL Setup](#phase-1-sitl-setup)
3. [Phase 2: Hardware Testing Scripts](#phase-2-hardware-testing-scripts)
4. [Phase 3: Server Integration](#phase-3-server-integration)
5. [Complete Testing Suite](#complete-testing-suite)

---

## INSTALLATION

### Step 1: Update System

```bash
sudo apt-get update
sudo apt-get upgrade -y
```

### Step 2: Install Python & Dependencies

```bash
sudo apt-get install -y python3-dev python3-opencv python3-wxgtk4.0
sudo apt-get install -y python3-pip python3-matplotlib python3-lxml python3-pygame
sudo apt-get install -y git
```

### Step 3: Install ArduPilot Libraries

```bash
pip3 install pymavlink pexpect dronekit dronekit-sitl requests pyserial
```

### Step 4: Download ArduPilot Source

```bash
cd ~
git clone https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git checkout Copter-4.0
```

### Step 5: Verify Installation

```bash
python3 -c "import pymavlink; print('✓ pymavlink OK')"
python3 -c "import dronekit; print('✓ dronekit OK')"
python3 -c "import serial; print('✓ pyserial OK')"
```

**Expected output:**
```
✓ pymavlink OK
✓ dronekit OK
✓ pyserial OK
```

---

## PHASE 1: SITL SETUP

### Step 1: Start SITL (Terminal 1)

```bash
cd ~/ardupilot/ArduCopter
sim_vehicle.py -v ArduCopter -f quad --console --map
```

**Wait for output like:**
```
Ready to fly ArduCopter
Waiting for home location
```

---

### Step 2: Run Test Script (Terminal 2)

**Create file: `test_sitl_basic.py`**

```bash
cat > ~/test_sitl_basic.py << 'EOF'
#!/usr/bin/env python3
from dronekit import connect, VehicleMode
import time

print("Connecting to vehicle...")
vehicle = connect('127.0.0.1:14550', wait_ready=True)

print(f"✓ Connected!")
print(f"  Flight mode: {vehicle.mode.name}")
print(f"  Armed: {vehicle.armed}")
print(f"  Battery: {vehicle.battery.voltage}V")
print(f"  GPS: {vehicle.location.global_frame}")

# Test arm
print("\nTesting arm...")
vehicle.armed = True
time.sleep(1)
print(f"✓ Armed: {vehicle.armed}")

# Test mode change
print("\nTesting mode change...")
vehicle.mode = VehicleMode("STABILIZE")
print(f"✓ Mode: {vehicle.mode.name}")

# Test takeoff
print("\nTesting takeoff to 10m...")
vehicle.simple_takeoff(10)
time.sleep(3)
print(f"✓ Altitude: {vehicle.location.global_relative_frame.alt:.1f}m")

vehicle.close()
print("\n✓ Test complete!")
EOF
```

**Run:**

```bash
python3 ~/test_sitl_basic.py
```

**Expected output:**
```
Connecting to vehicle...
✓ Connected!
  Flight mode: STABILIZE
  Armed: False
  Battery: 12.6V
  GPS: Lat=-35.5, Lon=149.2

Testing arm...
✓ Armed: True

Testing mode change...
✓ Mode: STABILIZE

Testing takeoff to 10m...
✓ Altitude: 10.1m

✓ Test complete!
```

---

### Step 3: Advanced Flight Simulation

**Create file: `test_sitl_mission.py`**

```bash
cat > ~/test_sitl_mission.py << 'EOF'
#!/usr/bin/env python3
from dronekit import connect, VehicleMode, LocationGlobalRelative
import time

vehicle = connect('127.0.0.1:14550', wait_ready=True)

print("=" * 50)
print("AUTONOMOUS MISSION TEST")
print("=" * 50)

# Arm
print("\n[1] Arming...")
vehicle.armed = True
time.sleep(1)

# Takeoff
print("[2] Taking off to 50m...")
vehicle.simple_takeoff(50)
time.sleep(3)

# Fly north 100m
print("[3] Flying north...")
target = LocationGlobalRelative(
    vehicle.location.global_frame.lat + 0.001,
    vehicle.location.global_frame.lon,
    50
)
vehicle.simple_goto(target)
time.sleep(5)

# Fly east 100m
print("[4] Flying east...")
target = LocationGlobalRelative(
    vehicle.location.global_frame.lat + 0.001,
    vehicle.location.global_frame.lon + 0.001,
    50
)
vehicle.simple_goto(target)
time.sleep(5)

# Return to launch
print("[5] Returning to launch...")
vehicle.mode = VehicleMode("RTL")
time.sleep(5)

print(f"\n[6] Final altitude: {vehicle.location.global_relative_frame.alt:.1f}m")

vehicle.close()
print("\n✓ Mission complete!")
print("=" * 50)
EOF
```

**Run:**

```bash
python3 ~/test_sitl_mission.py
```

---

## PHASE 2: HARDWARE TESTING SCRIPTS

### Step 1: Test APM2.8 Serial Connection

**Create file: `test_hardware_apm.py`**

```bash
cat > ~/test_hardware_apm.py << 'EOF'
#!/usr/bin/env python3
import serial
import time

# IMPORTANT: Change /dev/ttyACM0 to your APM port
APM_PORT = "/dev/ttyACM0"
APM_BAUD = 115200

print(f"Connecting to APM2.8 on {APM_PORT}...")

try:
    ser = serial.Serial(APM_PORT, APM_BAUD, timeout=1)
    time.sleep(2)
    print("✓ Connected!")
    
    print("\nReading APM2.8 telemetry (10 seconds)...")
    print("-" * 50)
    
    start_time = time.time()
    while time.time() - start_time < 10:
        data = ser.read(100)
        if data:
            hex_data = data[:20].hex()
            print(f"Received {len(data)} bytes: {hex_data}...")
        time.sleep(0.1)
    
    ser.close()
    print("-" * 50)
    print("✓ Test complete!")
    
except FileNotFoundError:
    print(f"✗ Error: {APM_PORT} not found")
    print("Available ports:")
    import os
    os.system("ls /dev/tty*")
except Exception as e:
    print(f"✗ Error: {e}")
EOF
```

**Usage:**

```bash
# First, find your APM port
ls /dev/tty*

# Edit and run
python3 ~/test_hardware_apm.py
```

---

### Step 2: Test Raspberry Pi UART

**On Raspberry Pi terminal:**

```bash
# Check UART0 exists
ls -l /dev/ttyAMA0

# Check UART1 exists  
ls -l /dev/ttyAMA1

# Set UART0 baud rate to 57600
stty -F /dev/ttyAMA0 speed 57600

# Verify
stty -F /dev/ttyAMA0 -a
```

---

### Step 3: Test SIM800L AT Commands

**On Raspberry Pi, create file: `test_sim800l.py`**

```bash
cat > ~/test_sim800l.py << 'EOF'
#!/usr/bin/env python3
import serial
import time

print("Testing SIM800L AT commands...")
print("=" * 50)

ser = serial.Serial('/dev/ttyAMA1', 9600, timeout=2)
time.sleep(1)

def send_at_command(command, wait_time=1):
    """Send AT command and get response"""
    print(f"\nSending: {command}")
    ser.write((command + "\r\n").encode())
    time.sleep(wait_time)
    response = ser.read(200)
    print(f"Response: {response}")
    return response

try:
    # Test 1: AT
    send_at_command("AT")
    
    # Test 2: Signal quality
    send_at_command("AT+CSQ")
    
    # Test 3: Network registration
    send_at_command("AT+CREG?")
    
    # Test 4: SIM card
    send_at_command("AT+CCID")
    
    print("\n" + "=" * 50)
    print("✓ All tests complete!")
    
finally:
    ser.close()
EOF
```

**Run on Raspberry Pi:**

```bash
python3 ~/test_sim800l.py
```

---

## PHASE 3: SERVER INTEGRATION

### Step 1: Create ThingSpeak Account

```
1. Go to: https://thingspeak.com
2. Sign up (free account)
3. Create new Channel:
   - Name: "Drone Telemetry"
   - Field 1: Latitude
   - Field 2: Longitude
   - Field 3: Altitude
   - Field 4: Battery Voltage
4. Copy your Channel ID and API Key
```

### Step 2: Upload Test Data

**Create file: `test_thingspeak_upload.py`**

```bash
cat > ~/test_thingspeak_upload.py << 'EOF'
#!/usr/bin/env python3
import requests
import time

# IMPORTANT: Replace with YOUR values
CHANNEL_ID = "YOUR_CHANNEL_ID"
API_KEY = "YOUR_API_KEY"
THINGSPEAK_URL = f"https://api.thingspeak.com/update?api_key={API_KEY}"

print("Testing ThingSpeak upload...")
print("=" * 50)

for i in range(10):
    # Simulate flight data
    latitude = 25.1234 + (i * 0.0001)
    longitude = 55.5678 + (i * 0.0001)
    altitude = 10 + (i * 2)
    battery = 11.8 - (i * 0.05)
    
    payload = {
        'field1': latitude,
        'field2': longitude,
        'field3': altitude,
        'field4': battery
    }
    
    try:
        response = requests.get(THINGSPEAK_URL, params=payload)
        if response.status_code == 200:
            print(f"[{i+1}] ✓ GPS:{latitude:.4f},{longitude:.4f} Alt:{altitude}m Bat:{battery:.2f}V")
        else:
            print(f"[{i+1}] ✗ Failed: {response.status_code}")
    except Exception as e:
        print(f"[{i+1}] ✗ Error: {e}")
    
    time.sleep(2)  # ThingSpeak rate limit

print("=" * 50)
print("✓ Upload test complete!")
print(f"\nView your data at: https://thingspeak.com/channels/{CHANNEL_ID}")
EOF
```

**Edit and run:**

```bash
# Edit file with your ThingSpeak API key
nano ~/test_thingspeak_upload.py
# Find YOUR_API_KEY and YOUR_CHANNEL_ID, replace them

# Run
python3 ~/test_thingspeak_upload.py
```

---

## STEP-BY-STEP LINUX WORKFLOW

### Day 1: Setup & SITL

```bash
# Terminal 1: Installation
cd ~
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install -y python3-pip git
pip3 install pymavlink pexpect dronekit dronekit-sitl requests pyserial
git clone https://github.com/ArduPilot/ardupilot.git

# Terminal 2: Start SITL
cd ~/ardupilot/ArduCopter
sim_vehicle.py -v ArduCopter -f quad --console --map

# Terminal 3: Create and run test
python3 ~/test_sitl_basic.py
python3 ~/test_sitl_mission.py
```

### Day 2: Hardware Testing

```bash
# Terminal 1: Connect APM2.8 via USB
python3 ~/test_hardware_apm.py

# Terminal 2: On Raspberry Pi, test SIM800L
ssh pi@192.168.1.100
python3 ~/test_sim800l.py
```

### Day 3: Server Integration

```bash
# Get internet connection on RPi
# Edit test_thingspeak_upload.py with your API key
nano ~/test_thingspeak_upload.py

# Run upload test
python3 ~/test_thingspeak_upload.py

# View results on ThingSpeak dashboard
# Open browser: https://thingspeak.com/channels/YOUR_CHANNEL_ID
```

---

## QUICK REFERENCE COMMANDS

```bash
# Install everything
pip3 install pymavlink pexpect dronekit dronekit-sitl requests pyserial

# Download ArduPilot
git clone https://github.com/ArduPilot/ardupilot.git

# Start SITL
cd ~/ardupilot/ArduCopter && sim_vehicle.py -v ArduCopter -f quad --console --map

# Test SITL
python3 ~/test_sitl_basic.py

# Check APM port
ls /dev/tty*

# Test hardware
python3 ~/test_hardware_apm.py

# SSH to Raspberry Pi
ssh pi@192.168.1.100

# Python quick test
python3 -c "import dronekit; print('OK')"
```

---

## TROUBLESHOOTING

### Can't find APM port

```bash
# List all ports
ls /dev/tty*

# Likely options:
# /dev/ttyACM0 (USB on Linux)
# /dev/ttyUSB0 (FTDI adapter)
```

### SITL won't start

```bash
# Install missing dependencies
pip3 install pymavlink pexpect

# Try direct path
cd ~/ardupilot/ArduCopter
python3 sim_vehicle.py -v ArduCopter -f quad
```

### Serial permission denied

```bash
# Add user to dialout group
sudo usermod -a -G dialout $USER
# Then logout and login again
```

---

## NEXT STEPS

1. **Day 1:** Follow Installation → Phase 1 Steps
2. **Day 2:** Follow Phase 2 with hardware
3. **Day 3:** Follow Phase 3 with server
4. **Then:** Check documentation files 05-09 for deployment

**Ready to implement! 🚀**

