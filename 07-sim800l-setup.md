# SIM800L Configuration Guide
## GSM/GPRS Module Setup & Communication

---

## TABLE OF CONTENTS
1. [Overview](#overview)
2. [Hardware Setup](#hardware-setup)
3. [SIM Card Preparation](#sim-card-preparation)
4. [Power Management](#power-management)
5. [UART Communication](#uart-communication)
6. [AT Command Basics](#at-command-basics)
7. [Network Registration](#network-registration)
8. [SMS Configuration](#sms-configuration)
9. [GPRS Configuration](#gprs-configuration)
10. [Troubleshooting](#troubleshooting)

---

## OVERVIEW

The **SIM800L** is a 2G GSM/GPRS module that allows your drone telemetry system to communicate via cellular network.

**Key specifications:**
- Sends data via SMS (text messages) or GPRS (data)
- Requires 2G network coverage (most countries have this)
- Uses AT commands (simple text-based protocol)
- Power: 3.7-4.2V (NOT 5V)
- Data rate: SMS (160 chars) or GPRS (85 kbps)

**Two communication methods:**

| Method | Bandwidth | Reliability | Cost | Latency |
|--------|-----------|-------------|------|---------|
| **SMS** | 160 chars | High | $0.05/msg | 2-10 sec |
| **GPRS** | High | Medium | $0.10/MB | 100-500ms |

**For this project:** Use GPRS for continuous data + SMS for critical commands

---

## HARDWARE SETUP

### SIM800L Module Variants

**Two common breakout boards:**

**Variant 1: With USB Serial Adapter**
```
╔═══════════════════╗
║   SIM800L USB     │
║   Breakout        │
║                   │
│  • USB-B port     │
│  • SIM slot       │
│  • Antenna        │
│  • TX/RX pads     │
│  • +5V/GND pads   │
└───────────────────┘
```
**Pros:** Easy to test on laptop
**Cons:** Extra power regulator on board

**Variant 2: Bare Module + Breadboard**
```
╔══════════════════╗
│  SIM800L Bare    │
│  (28-pin module) │
│                  │
│ Pin 2: RXD       │
│ Pin 3: TXD       │
│ Pin 7: +BATT     │
│ Pin 9: PWR       │
│ Pin 29: ANT      │
└──────────────────┘
```
**Pros:** Smaller, more flexible
**Cons:** Requires careful wiring

**For this project:** Use **Variant 2 (bare module)** for flexibility

---

## SIM CARD PREPARATION

### SIM Card Selection

1. **Which network?**
   - Any 2G GSM network in your country
   - Examples: Vodafone, Orange, AT&T, Etisalat, Zain

2. **Get a SIM card:**
   - Request 2G GSM SIM (NOT just 4G LTE)
   - Activate prepaid plan with data allowance
   - Budget: ~$5-10 for monthly plan

3. **Before Inserting:**
   - Power OFF SIM800L
   - DISABLE PIN on SIM card:
     - Insert into phone
     - Settings → SIM settings
     - Disable SIM PIN (allow phone to use without PIN)
   - This allows SIM800L to use SIM without PIN code

### Insert SIM Card

```
Looking at SIM800L from top:

┌─────────────────────┐
│  SIM SLOT (bottom)  │
│                     │
│  ╔═════════════╗    │
│  ║   SIM       ║    │
│  ║   CARD      ║    │
│  ║   SLOT      ║    │
│  ║ ┌─────────┐ ║    │
│  ║ │ Insert  │ ║    │
│  ║ │ here    │ ║    │
│  ║ │ ↓       │ ║    │
│  ╚═════════════╝    │
└─────────────────────┘

Steps:
1. Push SIM card in until it clicks
2. Gold contacts face DOWN (into module)
3. You should hear/feel click
4. Check card is fully inserted
5. If not inserted: module won't register on network
```

---

## POWER MANAGEMENT

### Power Supply Options

**Option 1: USB Power Bank (Testing)**
```
USB 5V Power Bank
    ↓
[MT3608 Boost Module]   ← Takes 3.3V → outputs 4V
    ↓ 4.0V
SIM800L +BATT
    ↓
USB Cable to Raspberry Pi (optional)
```

**Option 2: Raspberry Pi GPIO (On-Drone)**
```
RPi 3.3V
    ↓
[Step-down/Boost Regulator]  ← Adjusts to 3.8V
    ↓ 3.8V
SIM800L +BATT

Typical IC: MT3608 or similar boost converter
Set output: 3.8V (with potentiometer adjustment)
```

**Option 3: Dedicated Battery + Regulator**
```
3.7V LiPo Battery
    ↓
[Boost Regulator set to 3.8V]
    ↓ 3.8V
SIM800L +BATT
    ↓ Ground
Common GND
```

### Typical Power Budget While Transmitting

```
Peak current during transmission: 1500mA (1.5A)
Peak current at idle: 20mA
Average (GPRS): 200-400mA
Average (SMS only): 50-100mA
```

### Recommended Wiring

```
RPi Pin 1 (3.3V) ──→ MT3608 IN+ (left side)
RPi Pin 4 (GND)  ──→ MT3608 IN- (left side)
MT3608 OUT+ ──→ SIM800L Pin 7 (+BATT) ← SET TO 3.8V OUTPUT
MT3608 OUT- ──→ SIM800L Pin 4/8/10 (GND)

Adjustment:
• MT3608 has potentiometer on top
• Use small screwdriver to adjust output
• Test with multimeter: should be 3.8V-4.0V
• DO NOT exceed 4.2V (damages SIM800L)
```

---

## UART COMMUNICATION

### Wiring Review

```
SIM800L → Raspberry Pi GPIO

SIM800L Pin 2 (RXD) ← RPi GPIO 5 (UART TX1) [Yellow]
SIM800L Pin 3 (TXD) → RPi GPIO 6 (UART RX1) [Orange]
SIM800L Pin 4/8/10 (GND) → RPi GND [Black]
```

### Enable UART on Raspberry Pi

**Check if UART is enabled:**
```bash
ls /dev/serial*
# Should show /dev/serial0 and /dev/serial1
```

**If not visible, enable UART1:**
```bash
sudo raspi-config
# Navigate to: Interface Options → Serial Port
# Enable: Yes for both questions
# Reboot
```

**Configure UART1 for SIM800L:**

```bash
# Set baud rate to 9600 (standard for SIM800L)
stty -F /dev/ttyAMA1 speed 9600 cs8 -cstopb -parenb

# Verify
stty -F /dev/ttyAMA1 -a
# Output should show: speed 9600
```

### Test Serial Communication

**Send a simple AT command:**
```bash
# AT is the "attention" command (should respond "OK")
echo "AT" | sudo tee /dev/ttyAMA1

# Output: You should see "OK" in terminal
```

**Continuous monitor:**
```bash
# Monitor everything the SIM800L sends
sudo cat /dev/ttyAMA1

# You should see unsolicited messages every few seconds:
# +CREG: 2,1,"1234","567890AB",7
# +CGREG: ...
# (Press Ctrl+C to stop)
```

---

## AT COMMAND BASICS

### What are AT Commands?

AT commands are simple text-based instructions sent to SIM800L:

```
Command format: AT<operation><parameters>\r\n

Examples:
AT          → Attention (test if alive)
ATI         → Request info (who are you?)
AT+CREG?    → Ask registration status
AT+CSQ      → Signal quality
AT+CIMI     → Read IMSI (SIM card ID)
```

### Common Response Codes

```
OK                  ← Command succeeded
ERROR               ← Command failed
+CMS ERROR: 500    ← SMS error code 500
+CME ERROR: 11     ← GSM error code 11
```

### Important AT Commands for Telemetry

**Test Connection:**
```
AT          → Responds: OK
```

**Get Device Info:**
```
AT+CGMI     → Manufacturer (SimCom)
AT+CGMM     → Model (SIM800L)
AT+CGMR     → Firmware version
```

**Check Network Registration:**
```
AT+CREG?    → GSM network status
            → +CREG: 2,1  means "Registered on home network"
            → +CREG: 2,5  means "Registered roaming"
            → +CREG: 2,0  means "Not registered"
```

**Check Signal Quality:**
```
AT+CSQ      → Signal strength
            → +CSQ: 20,0  (higher = better, max 31)
            → +CSQ: -1,-1 (no signal)
```

**Get IMSI (SIM card ID):**
```
AT+CIMI     → International Mobile Subscriber Identity
            → Returns: 10-digit SIM ID
```

**Get IMEI (Device ID):**
```
AT+CGSN     → Device serial number
            → Returns: 15-digit IMEI
```

---

## NETWORK REGISTRATION

### SIM800L Network Startup Sequence

When powered on, SIM800L automatically:
1. Starts internal modem
2. Reads SIM card
3. Registers on GSM network
4. Registers on GPRS network

**Total time:** 10-30 seconds depending on signal

### Check Registration Status

**Python script to check:**
```python
import serial
import time

ser = serial.Serial('/dev/ttyAMA1', 9600, timeout=1)

def send_at_command(cmd):
    ser.write((cmd + '\r\n').encode())
    time.sleep(0.5)
    response = ser.readline().decode().strip()
    return response

# Check GSM registration
response = send_at_command('AT+CREG?')
print(f"GSM Status: {response}")

# Check GPRS registration  
response = send_at_command('AT+CGREG?')
print(f"GPRS Status: {response}")

# Check signal quality
response = send_at_command('AT+CSQ')
print(f"Signal: {response}")

ser.close()
```

### Interpret Registration Response

```
AT+CREG?
Response: +CREG: 2,1,"1234","567890AB",7

Meaning:
├─ 2    = Unsolicited result code enabled
├─ 1    = Registered (home network)
├─ "1234" = Location area code
├─ "567890AB" = Cell ID
└─ 7    = Access technology (7 = EDGE)

Possible status values:
├─ 0 = Not registered
├─ 1 = Registered home network ✓ (success!)
├─ 2 = Searching
├─ 3 = Registration denied
├─ 4 = Unknown
├─ 5 = Registered roaming ✓ (success!)
└─ (other) = Special meanings
```

---

## SMS CONFIGURATION

### Send SMS from Python

**Simplest method: Text mode**

```python
import serial
import time

ser = serial.Serial('/dev/ttyAMA1', 9600, timeout=2)

def send_sms(phone_number, message):
    # Set text mode
    ser.write(b'AT+CMGF=1\r\n')
    time.sleep(0.5)
    
    # Set recipient
    cmd = f'AT+CMGS="{phone_number}"\r\n'
    ser.write(cmd.encode())
    time.sleep(0.5)
    
    # Send message
    ser.write(message.encode())
    ser.write(bytes([26]))  # Ctrl+Z to send
    time.sleep(2)
    
    # Read response
    response = ser.read(100).decode()
    print(response)

# Example: Send SMS
send_sms("+201234567890", "Drone at GPS: 25.1234,55.5678")

ser.close()
```

**Text mode SMS AT commands:**
```
AT+CMGF=1                          ← Set text mode (1=text, 0=PDU)
AT+CMGS="+201234567890"            ← Set recipient number
(Type message here)
Ctrl+Z (ASCII 26)                  ← Send SMS
```

### SMS Max Length

- **Single SMS:** 160 characters (7-bit alphabet)
- **Unicode SMS:** 70 characters
- **Concatenated SMS:** Up to 1000 characters (split into segments)

**For telemetry:** Each SMS carries: GPS, altitude, battery
```
Maxim 160 chars:
"GPS:25.1234,55.5678 Alt:150m Bat:11.8V Spd:10m/s Mod:AUTO"
(58 characters - fits in one SMS!)
```

---

## GPRS CONFIGURATION

### What is GPRS?

**GPRS = General Packet Radio Service**
- Packet-based data transmission
- Like "mini-internet" over 2G network
- Faster than SMS (100-500ms latency)
- Higher bandwidth (85 kbps max)
- Requires data plan

### Check GPRS Registration

```python
import serial

ser = serial.Serial('/dev/ttyAMA1', 9600, timeout=1)

ser.write(b'AT+CGREG?\r\n')  ← Check GPRS registration
time.sleep(0.5)
response = ser.read(100).decode()
print(response)

# Expected: +CGREG: 2,1,"1A2B","123456789"
# Means: Registered on GPRS (1 = success)
```

### Activate GPRS Connection

**Configure GPRS access point:**
```python
import serial

ser = serial.Serial('/dev/ttyAMA1', 9600, timeout=2)

# Define access point
ser.write(b'AT+SAPBR=3,1,"CONTYPE","GPRS"\r\n')
time.sleep(0.5)

# Set APN (Ask your network provider)
# Examples: "internet", "live.vodafone.com", "e-plus", etc.
ser.write(b'AT+SAPBR=3,1,"APN","internet"\r\n')
time.sleep(0.5)

# Activate connection
ser.write(b'AT+SAPBR=1,1\r\n')
time.sleep(5)  ← Wait for connection

# Check status (1 = connected)
ser.write(b'AT+SAPBR=2,1\r\n')
time.sleep(0.5)
response = ser.read(100).decode()
print(response)  # Should have "1,1,IP_ADDRESS"

ser.close()
```

### Send Data via GPRS

**Use HTTP to send data to ground station:**

```python
import serial
import time

ser = serial.Serial('/dev/ttyAMA1', 9600, timeout=3)

def send_http_post(url, data_string):
    # Activate GPRS first (see above)
    
    # Initialize HTTP
    ser.write(b'AT+HTTPINIT\r\n')
    time.sleep(1)
    
    # Set HTTP URL
    cmd = f'AT+HTTPPARA="URL","{url}"\r\n'
    ser.write(cmd.encode())
    time.sleep(1)
    
    # Send POST data
    data_len = len(data_string)
    ser.write(f'AT+HTTPDATA={data_len},10000\r\n'.encode())
    time.sleep(1)
    
    # Write data
    ser.write(data_string.encode())
    time.sleep(2)
    
    # Perform action (POST)
    ser.write(b'AT+HTTPACTION=1\r\n')  # 1 = POST
    time.sleep(3)
    
    # Read response
    response = ser.read(500).decode()
    print(response)
    
    # Terminate HTTP
    ser.write(b'AT+HTTPTERM\r\n')
    time.sleep(1)

# Example: Send telemetry
data = "lat=25.1234&lon=55.5678&alt=150&bat=11.8"
send_http_post("http://example.com/telemetry", data)

ser.close()
```

### GPRS Connection Troubleshooting

**If AT+SAPBR=2,1 returns "1,3,0.0.0.0":**
- Connection failed
- Check APN is correct for your network
- Check signal strength (AT+CSQ)
- Wait longer before checking status

**If HTTP POST fails:**
- Activate GPRS first
- Check URL is reachable
- Try simple GET request first to test

---

## TROUBLESHOOTING

### Problem: SIM800L Not Responding

**Symptoms:**
- `echo "AT" > /dev/ttyAMA1` gives no response
- LEDs not blinking

**Solutions:**
1. Check power:
   - Measure voltage on SIM800L +BATT pin
   - Should be 3.8-4.0V
   - If 0V: Check power regulator

2. Check wiring:
   - Verify RXD/TXD are not swapped
   - Verify GND is connected
   - Try different GPIO pins

3. Reset module:
   - If using GPIO 17 for RST: pulse it low then high
   - Or disconnect power for 5 seconds, reconnect

---

### Problem: Not Registering on Network

**Symptoms:**
- AT+CREG? returns +CREG: 2,0 (not registered)
- Been waiting 2+ minutes

**Solutions:**
1. Check SIM card:
   - Try SIM in phone first (verify works)
   - Check SIM PIN is disabled
   - Check PIN status: AT+CPIN?

2. Check location:
   - Move closer to window
   - Some indoor locations have no signal
   - Try outdoors to test

3. Check antenna:
   - External antenna should be connected
   - Try without antenna (worse but not zero)
   - Try different antenna

4. Check network:
   - AT+COPS? to see operator name
   - Try different network SIM if available

---

### Problem: Weak Signal or No Network

**Symptoms:**
- AT+CSQ returns +CSQ: 0,0 or +CSQ: -1,-1
- No registration even after 5 minutes

**Solutions:**
1. Check antenna connection:
   - SMA connector must be tight
   - Try different antenna
   - Try antenna + wire in air (outdoor test)

2. Location and frequency:
   - 2G GSM is disappearing in some countries
   - Check: Is 2G still active in your country?
   - AT+COPS=? to query available networks

3. Power stability:
   - If getting random disconnects: increase power supply
   - SIM800L needs stable 3.8V
   - Noise from motors can cause dropouts

---

### Problem: SMS Not Sending

**Symptoms:**
- AT+CMGS command accepted
- But message never arrives

**Solutions:**
1. Check network:
   - Must be registered first (AT+CREG? = 1 or 5)
   - Check signal (AT+CSQ)

2. Check recipient:
   - Format: "+2201234567890" (with country code)
   - Leading + is important
   - No spaces in number

3. Check balance:
   - SMS costs money (usually $0.05-0.10)
   - Prepaid plan might be expired
   - Test on phone first

4. Check SIM:
   - AT+CMGS might work but SIM has no SMS credit
   - Check with network provider

---

### Problem: GPRS Connection Fails

**Symptoms:**
- AT+SAPBR=1,1 returns OK
- But AT+SAPBR=2,1 returns +SAPBR: 1,3

**Solutions:**
1. Check APN:
   ```bash
   # Common APNs by provider (examples):
   Internet          # Vodafone
   gp.vodafone.de   # Vodafone Germany
   internet.mtnnigeria.net  # MTN Nigeria
   e-plus.de        # O2 Germany
   ```
   - Contact your provider for correct APN
   - Use: AT+SAPBR=3,1,"APN","your_apn_here"

2. Try again:
   - Deactivate: AT+SAPBR=0,1
   - Wait 5 seconds
   - Reactivate: AT+SAPBR=1,1

3. Check signal:
   - GPRS needs good signal
   - AT+CSQ should show > 10
   - If below 10: poor connection quality

---

## NEXT STEPS

Proceed to **08-raspberry-pi-telemetry-software.md** to write Python scripts for the Raspberry Pi.

