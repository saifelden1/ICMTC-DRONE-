# Testing & Debugging Guide
## Verify Complete Telemetry System

---

## TABLE OF CONTENTS
1. [Unit Testing](#unit-testing)
2. [Integration Testing](#integration-testing)
3. [Field Testing](#field-testing)
4. [Common Issues](#common-issues)
5. [Performance Optimization](#performance-optimization)
6. [Safety Checks](#safety-checks)

---

## UNIT TESTING

### Test 1: APM2.8 UART Connection

**Objective:** Verify APM2.8 sends data correctly

**Steps:**

1. **Hardware:**
   - Disconnect SIM800L temporarily
   - Keep APM2.8 connected to RPi
   - Power on APM2.8 (via battery or USB)
   - Power on Raspberry Pi

2. **Software test:**
   ```bash
   # On Raspberry Pi
   # Check if UART0 is active
   ls -l /dev/serial0
   
   # Set baud rate
   stty -F /dev/ttyAMA0 speed 57600
   
   # Read raw data (should see hex values)
   timeout 10 cat /dev/ttyAMA0 | hexdump -C
   ```

3. **Expected output:**
   ```
   00000000  fe 09 00 00 00 01 00 00  00 00 03 dd 03 FE 26 ...
   ```
   (Continuous stream of hex bytes)

4. **If fails:**
   - Check physical UART wiring (TX/RX reversed?)
   - Verify TX/RX pins in GPIO
   - Check baud rate: `stty -F /dev/ttyAMA0 -a` should show 57600
   - Try at 115200 baud (some APM2.8 clones use different)

---

### Test 2: SIM800L UART Connection

**Objective:** Verify SIM800L responds to AT commands

**Steps:**

1. **Hardware:**
   - Disconnect APM2.8 temporarily
   - Keep SIM800L connected to RPi
   - Power on Raspberry Pi
   - Verify SIM800L has power (check LED blinking)

2. **Software test:**
   ```bash
   # On Raspberry Pi
   # Set baud rate for UART1 (SIM800L)
   stty -F /dev/ttyAMA1 speed 9600
   
   # Send AT command
   echo "AT" | sudo tee /dev/ttyAMA1
   
   # Should see response
   cat /dev/ttyAMA1
   # Output: OK
   ```

3. **Test 2x: Check if registered**
   ```bash
   echo "AT+CREG?" | sudo tee /dev/ttyAMA1
   # Wait 1 second
   cat /dev/ttyAMA1
   # Output: +CREG: 2,1 (means registered!)
   ```

4. **If fails:**
   - Check SIM800L power voltage: Should be 3.8-4.0V
   - Check physical wiring: RX/TX reversed?
   - Check SIM card inserted and PIN disabled
   - Try different baud rate: 115200 (some modules)
   - Check SIM800L for visible damage/solder bridges

---

### Test 3: APM2.8 Data Decoding

**Objective:** Verify Python can read MAVLink from APM2.8

**Steps:**

1. **Run decoder script:**
   ```bash
   # On Raspberry Pi
   cd ~/telemetry_system
   source venv/bin/activate
   python3 apm28_reader.py
   ```

2. **Expected output:**
   ```
   [APM28] Connected to /dev/ttyAMA0 at 57600 baud
   [APM28] HEARTBEAT: STABILIZE, Armed=False
   [APM28] GPS: (25.1234, 55.5678) Alt=150.5m Sats=12
   [APM28] VFR_HUD: Heading=45° Throttle=0%
   [APM28] BATTERY: 11.85V, 0.0A, 100%
   ```

3. **If fails:**
   - Check PySerial is installed: `pip list | grep pyserial`
   - Verify UART port is correct: `/dev/ttyAMA0`
   - Check baud rate in code: `APM_BAUD = 57600`
   - Run with debug output enabled

---

### Test 4: SIM800L SMS Sending

**Objective:** Send test SMS from SIM800L

**Steps:**

1. **Run SMS test script:**
   ```python
   # In Python terminal on Raspberry Pi
   import serial
   import time
   
   ser = serial.Serial('/dev/ttyAMA1', 9600, timeout=2)
   time.sleep(1)
   
   # Set text mode
   ser.write(b"AT+CMGF=1\r\n")
   time.sleep(1)
   response = ser.read(100)
   print(response)  # Should show "OK"
   
   # Send SMS
   ser.write(b'AT+CMGS="+201234567890"\r\n')  # Replace with YOUR number
   time.sleep(1)
   
   ser.write(b"Test SMS from Drone Telemetry System")
   ser.write(bytes([26]))  # Ctrl+Z
   time.sleep(3)
   
   response = ser.read(200)
   print(response)  # Should show "+CMGS:"
   
   ser.close()
   ```

2. **Expected result:**
   - SMS arrives on your phone within 30 seconds
   - Message: "Test SMS from Drone Telemetry System"

3. **If fails:**
   - Check SIM card has SMS credit balance
   - Verify phone number format: "+2201234567890" (with country code)
   - Check network registration: `AT+CREG?` should return 1 or 5
   - Check signal quality: `AT+CSQ` should return value > 10

---

## INTEGRATION TESTING

### Test 5: Full Telemetry Flow (Simulated)

**Objective:** Verify APM2.8 data → Process → Send via SMS

**Steps:**

1. **Prepare test data:**
   ```python
   # Create mock telemetry
   mock_data = {
       'timestamp': '2026-03-08T10:30:45',
       'latitude': 25.1234,
       'longitude': 55.5678,
       'altitude': 150.0,
       'groundspeed': 10.5,
       'heading': 45,
       'battery_voltage': 11.8,
       'battery_current': 5.0,
       'flight_mode': 'AUTO',
       'armed': True,
       'gps_satcount': 12
   }
   ```

2. **Format as SMS:**
   ```python
   from sim800l_sender import SIM800LSender
   sender = SIM800LSender()
   sms_msg = sender.format_sms(mock_data)
   print(f"SMS: {sms_msg}")
   # Output: GPS:25.1234,55.5678 Alt:150m Bat:11.8V Spd:10.5m/s AUTO
   ```

3. **Send SMS:**
   ```python
   sender.connect()
   sender.send_sms("+201234567890", sms_msg)
   sender.disconnect()
   ```

4. **Verify:**
   - SMS received on phone within 10 seconds
   - Data appears correct

---

### Test 6: Complete Main Service

**Objective:** Run full telemetry service for 5 minutes

**Steps:**

1. **Start service:**
   ```bash
   cd ~/telemetry_system
   source venv/bin/activate
   python3 main_telemetry.py
   ```

2. **Monitor output:**
   ```
   [TELEMETRY] Initializing telemetry service...
   [APM28] Connected to /dev/ttyAMA0 at 57600 baud
   [SIM800L] Connected successfully
   [TELEMETRY] Initialization complete
   [TELEMETRY] Service started
   
   [10:30:45] Telemetry:
     GPS: (25.1234, 55.5678)
     Alt: 150.1m, Speed: 10.5m/s
     Battery: 11.85V
     Mode: AUTO, Armed: True
   ```

3. **Expected behavior:**
   - New output every 1 second
   - SMS sent every 10 seconds (check phone)
   - Log file created: `logs/telemetry_20260308.log`
   - Each SMS arrives on phone

4. **Stop service:**
   - Press Ctrl+C in terminal
   - Should see "Service stopped" message

---

## FIELD TESTING

### Pre-Flight Checklist

**Before taking drone outside:**

```
DAY 1: GROUND TESTING
─────────────────────

☐ APM2.8 powered and calibrated
  └─ Compass calibrated
  └─ Accelerometer calibrated
  └─ RC transmitter calibrated

☐ Raspberry Pi running telemetry service
  └─ Check: `ps aux | grep main_telemetry.py`
  └─ Check: SIM800L connected and registered on network

☐ SIM800L network registration
  └─ Test AT command: `AT+CREG?` → should return 1 or 5
  └─ Test signal: `AT+CSQ` → should return > 10

☐ Phone receives test SMS
  └─ Send test SMS manually
  └─ Verify arrives within 30 seconds

☐ Logs being created
  └─ Check: `ls -la logs/`
  └─ Should have current day's log file

☐ GPS getting lock
  └─ Go outdoors
  └─ Wait 2-3 minutes for GPS lock
  └─ Check in Flight Controller: "GPS: 1 Fix"
```

---

### Test 7: Static Field Test (Drone on Ground)

**Duration:** 15 minutes, outdoors

**Objective:** Verify system works with actual GPS signal

**Setup:**
1. Assemble drone outdoors
2. Start Raspberry Pi telemetry service
3. Power on APM2.8 (arm but don't fly)
4. Monitor function

**During test:**
```bash
# Monitor on Raspberry Pi
tail -f ~/telemetry_system/logs/telemetry_*.log | python3 -m json.tool

# Expected every 10 seconds:
{
  "timestamp": "2026-03-08T10:30:45.123456",
  "latitude": 25.123456,
  "longitude": 55.567890,
  "altitude": 15.5,
  "battery_voltage": 11.85,
  "flight_mode": "STABILIZE",
  "armed": false,
  "gps_satcount": 12
}
```

**Verification:**
- ☐ GPS lock achieved (shows coordinates)
- ☐ Each SMS contains your location
- ☐ Battery voltage decreasing slowly (normal)
- ☐ No error messages in logs

---

### Test 8: Flight Test (First 5 Minutes)

**Duration:** 5-10 minutes flight

**Objective:** Verify telemetry during actual flight

**Pre-flight:**
1. Full system check (see Pre-Flight Checklist above)
2. Set SEND_SMS_INTERVAL = 5 (send every 5 seconds)
3. Clear old logs: `rm ~/telemetry_system/logs/*`
4. Start telemetry service on Raspberry Pi

**During flight:**
1. Launch drone in STABILIZE mode
2. Fly up to 50m altitude
3. Make some left/right movements
4. Descend and land

**Monitor:**
- Check phone receives SMS every 5 seconds
- Each SMS shows drone location getting updated
- Battery voltage shows slight decrease

**After flight:**
```bash
# Analyze flight log
wc -l logs/telemetry_*.log
# Shows number of records (should be ~60 for 1-minute flight)

# Plot battery voltage
grep "battery_voltage" logs/telemetry_*.log | tail -20
# Should show gradual decrease from start to end
```

---

## COMMON ISSUES

### Issue: No GPS Lock During Test

**Symptoms:**
- GPS shows "No Fix" or "0 satellites"
- Latitude/Longitude stay at 0

**Causes:**
- Indoors (GPS needs clear sky)
- GPS antenna not connected
- GPS module not powered
- GPS baud rate mismatch

**Solutions:**
1. Move 30 meters away from buildings
2. Wait 5-10 minutes outdoors
3. Check GPS antenna connected to APM2.8
4. Verify GPS UART wiring: TX/RX correct
5. Check baud rate: SERIAL2_BAUD = 38 (38400)

---

### Issue: SMS Not Arriving

**Symptoms:**
- send_sms() returns True (thinks it sent)
- But SMS never arrives on phone

**Causes:**
- SIM card has no SMS credit
- Wrong phone number format
- Network registration not complete
- Signal too weak

**Solutions:**
1. Check SIM balance: Buy SMS credit
2. Verify phone format: "+2201234567890" (9-digit + country code)
3. Wait for registration: `AT+CREG?` should return 1 not 0
4. Check signal: `AT+CSQ` should show > 10

---

### Issue: Data Parsing Errors

**Symptoms:**
- Received SMS shows "None" for values
- Example: "GPS: None, None"

**Causes:**
- Log message format doesn't match parser regex
- Missing fields in sent SMS

**Solutions:**
1. Check SMS format in `format_sms()` matches parser in `sms_receiver.py`
2. Print raw SMS and check format:
   ```python
   raw_sms = "GPS:25.1234,55.5678 Alt:150m Bat:11.8V..."
   print(raw_sms)  # Verify format
   ```
3. Update regex patterns if needed

---

## PERFORMANCE OPTIMIZATION

### Reduce Data Transmission

**To maximize flight time while reducing data usage:**

```python
# In config.py

# Reduce SMS frequency (send every 30 seconds)
SEND_SMS_INTERVAL = 30

# Format SMS more efficiently (remove spaces)
def format_sms_compact(data):
    return f"{data['latitude']},{data['longitude']},{data['altitude']},{data['battery_voltage']}"

```

### Reduce Power Consumption

```python
# Disable unused features

# In main_telemetry.py
SMS_ENABLE = True
GPRS_ENABLE = False  # Disable GPRS if not using
GPS_READ_INTERVAL = 5  # Read GPS every 5 sec instead of 1 sec

# SIM800L deep sleep when not transmitting
def enable_sms_slow_mode():
    # Reduce SIM800L power consumption
    ser.write(b"AT+CSCLK=1\r\n")  # Slow clock mode
```

### Optimize for Battery Life

```
Component        Power Mode       Current     Time on 5000mAh
─────────────────────────────────────────────────────────────
RPi + APM2.8     Normal           2A          ~2.5 hours
RPi + APM2.8     Low power        1A          ~5 hours
SIM800L Idle     Idle             20mA        -
SIM800L TX       Transmitting     1500mA      ~3 sec per SMS
─────────────────────────────────────────────────────────────
Total (SMS mode) Average          400mA       ~12 hours
```

---

## SAFETY CHECKS

### Pre-Flight Safety Review

**Electrical Safety:**
```
☐ All voltages correct
  └─ APM2.8: 5V
  └─ SIM800L: 3.8-4.0V (NOT 5V!)
  └─ Raspberry Pi: 5V

☐ No damaged wires or solder bridges
☐ All connections secure (no loose wires)
☐ Power supplies rated for current draw
```

**Telecommunications Safety:**
```
☐ SIM card is YOUR number (not shared)
☐ SMS messages encrypted (covered by carrier)
☐ No sensitive data logged to disk (accessible)
☐ Ground station not exposed to internet
```

**Operational Safety:**
```
☐ Geofence configured (500m radius, 150m altitude)
☐ Battery minimum voltage set (10.0V for 3S battery)
☐ Return-to-Launch configured and tested
☐ Failsafe will trigger if signal lost for 3+ seconds
```

---

## NEXT STEPS

1. Complete all 8 tests successfully
2. Perform Pre-Flight Checklist
3. Do Static Field Test
4. Do 5-minute flight test
5. Proceed to **11-integration-assembly.md** for final setup

