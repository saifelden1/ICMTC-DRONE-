# Hardware Connections Guide
## APM2.8, Raspberry Pi 4B, and SIM800L Wiring

---

## TABLE OF CONTENTS
1. [Overview](#overview)
2. [Connection Diagram](#connection-diagram)
3. [APM2.8 Pinout](#apm28-pinout)
4. [Raspberry Pi Pinout](#raspberry-pi-pinout)
5. [SIM800L Pinout](#sim800l-pinout)
6. [Step-by-Step Wiring](#step-by-step-wiring)
7. [Power Distribution](#power-distribution)
8. [Safety Precautions](#safety-precautions)
9. [Verification Checklist](#verification-checklist)

---

## OVERVIEW

You need to connect three devices:

1. **APM2.8** (Flight Controller) - generates telemetry data
2. **Raspberry Pi 4B** (Telemetry Gateway) - processes and forwards data
3. **SIM800L** (GSM Module) - sends data via cellular network

**Key connections:**
- APM2.8 ↔ Raspberry Pi: UART (serial communication)
- Raspberry Pi ↔ SIM800L: UART (serial communication)
- Power management: 5V for RPi, 3.7-4.2V for SIM800L

---

## CONNECTION DIAGRAM

```
┌─────────────────────────────────────────────────────────────┐
│            RASPBERRY PI 4B                                   │
│  (40-pin GPIO header)                                        │
│                                                               │
│  Pin 1 (3.3V) ──→ [Power rail for SIM800L regulator]        │
│  Pin 2 (5V) ────→ [Power rail for sensors]                  │
│  Pin 4 (GND) ────→ [Common ground - ALL devices]           │
│  Pin 6 (GND) ────→ [Common ground - ALL devices]           │
│                                                               │
│  UART0 (TX/RX) - This is MAIN UART for APM2.8               │
│  Pin 8 (GPIO 14 - TXD) ──→ APM2.8 RX1 (Telemetry RX)      │
│  Pin 10 (GPIO 15 - RXD) ←─ APM2.8 TX1 (Telemetry TX)       │
│                                                               │
│  UART1 (TX/RX) - This is for SIM800L                         │
│  Pin 29 (GPIO 5 - TX1) ──→ SIM800L RX                       │
│  Pin 31 (GPIO 6 - RX1) ←─ SIM800L TX                        │
│                                                               │
│  GPIO Pins (Power control for SIM800L)                       │
│  Pin 11 (GPIO 17) ──→ SIM800L RST (Reset)                   │
│  Pin 12 (GPIO 18) ──→ SIM800L PWR (Power control)           │
│  Pin 13 (GPIO 27) ──→ SIM800L STATUS (Monitor)              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│            APM2.8 FLIGHT CONTROLLER                          │
│                                                               │
│  UART Port 1 (Telemetry Port):                              │
│  RX1 ←─── GPIO 15 (RXD) from Raspberry Pi                   │
│  TX1 ──→ GPIO 14 (TXD) from Raspberry Pi                    │
│  GND ──→ GND from Raspberry Pi                              │
│                                                               │
│  Port 2 (GPS Port):                                          │
│  RX2 ←─── GPS module TX                                      │
│  TX2 ──→ GPS module RX                                       │
│                                                               │
│  Telemetry Radio (optional):                                 │
│  Separate connector for 900MHz telemetry radio               │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│            SIM800L GSM MODULE                                │
│                                                               │
│  UART Connection:                                            │
│  RX ←─── GPIO 5 (TX1) from Raspberry Pi                     │
│  TX ──→ GPIO 6 (RX1) from Raspberry Pi                      │
│                                                               │
│  Power (3.7-4.2V):                                          │
│  VCC ←─── 3.8V regulator output (from RPi 3.3V + boost)    │
│  GND ──→ Common ground                                       │
│                                                               │
│  Control Pins:                                               │
│  RST ←─── GPIO 17 from Raspberry Pi (optional)              │
│  PWR ←─── GPIO 18 from Raspberry Pi (PWR control)           │
│  STATUS ──→ GPIO 27 from Raspberry Pi (optional)            │
│                                                               │
│  SIM Card:                                                   │
│  Slot accepts standard SIM card (2G GSM network)            │
│                                                               │
│  Antenna:                                                    │
│  SMA connector for external antenna                          │
└─────────────────────────────────────────────────────────────┘
```

---

## APM2.8 PINOUT

### UART Connections
```
APM2.8 Connector Layout:
                    APM 2.8
                 ┌─────────┐
                 │ GPS RX2 │ → GPS Module TX
                 │ GPS TX2 │ ← GPS Module RX
                 │ GPS GND │ → GND
                 ├─────────┤
                 │TEL RX1  │ ← RPi GPIO 14 (TXD)  [yellow]
                 │TEL TX1  │ → RPi GPIO 15 (RXD)  [orange]
                 │TEL GND  │ → RPi GND            [black]
                 ├─────────┤
                 │ VCC     │ → +5V power
                 │ GND     │ → Ground
                 └─────────┘
```

### Serial Port Settings (in ArduPilot)
- **Serial Port 1**: Telemetry (connected to RPi)
  - Baud: 57600
  - Protocol: MAVLink

- **Serial Port 2**: GPS
  - Baud: 38400 (standard GPS)
  - Protocol: GPS Auto-detect

---

## RASPBERRY PI PINOUT

### GPIO Pin Reference
```
Raspberry Pi 4B GPIO Header (40 pins):

            [USB]
            
┌─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─┐
│ 1   2   3   4   5   6   7   8   9   10 │  Pin numbering
│ ↓   ↓   ↓   ↓   ↓   ↓   ↓   ↓   ↓   ↓  │
│ 11  12  13  14  15  16  17  18  19  20 │
│ 21  22  23  24  25  26  27  28  29  30 │
│ 31  32  33  34  35  36  37  38  39  40 │
└─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─┘

UART Pins (Main serial):
├─ Pin 8  (GPIO 14) = TXD (Transmit Data) → APM2.8 RX1
├─ Pin 10 (GPIO 15) = RXD (Receive Data) ← APM2.8 TX1

UART1 Pins (Secondary serial):
├─ Pin 29 (GPIO 5) = TX1 → SIM800L RX
├─ Pin 31 (GPIO 6) = RX1 ← SIM800L TX

Control Pins:
├─ Pin 1  (3.3V) = +3.3V power
├─ Pin 2  (5V) = +5V power
├─ Pin 4  (GND) = Ground
├─ Pin 6  (GND) = Ground
├─ Pin 11 (GPIO 17) = SIM800L RST (Reset button)
├─ Pin 12 (GPIO 18) = SIM800L PWR (Power control)
├─ Pin 13 (GPIO 27) = SIM800L STATUS (monitoring)

Important:
• UART0 (/dev/ttyAMA0 or /dev/serial0) is on GPIO 14/15
• UART1 (/dev/ttyAMA1 or /dev/serial1) is on GPIO 5/6
• Both UART pins use 3.3V logic level (safe for GPIO)
• SIM800L needs SEPARATE 3.8V power (boost regulator)
```

---

## SIM800L PINOUT

### Pin Diagram
```
     ┌─────────────┐
     │  SIM800L    │
     │  (Top view) │
     │             │
 20  │             │  1
 19  │             │  2
 18  │             │  3
 17  │             │  4
 16  │             │  5
 15  │             │  6
 14  │             │  7
 13  │             │  8
 12  │             │  9
 11  │             │  10
     │             │
 21  │             │  32
 22  │             │  31
 23  │             │  30
 24  │             │  29
 25  │             │  28
 26  │             │  27
     └─────────────┘

Key Pins:
Pin 1 (NC)          - Not connected
Pin 2 (RXD)         → From RPi GPIO 5 (UART TX1)
Pin 3 (TXD)         ← To RPi GPIO 6 (UART RX1)
Pin 4 (GND)         → Common ground
Pin 5 (RST)         ← From RPi GPIO 17 (Reset input)
Pin 6 (DTR)         → Not used (or to RPi GPIO)
Pin 7 (+BATT)       ← +3.8V to +4.2V power
Pin 8 (GND)         → Common ground
Pin 9 (PWR)         ← From RPi GPIO 18 (Power key)
Pin 10 (GND)        → Common ground
Pin 11 (MIC+)       → Microphone+ (not used)
Pin 12 (MIC-GND)    → Microphone ground (connect to GND)
Pin 13 (SPK-GND)    → Speaker ground (connect to GND)
Pin 14 (SPK+)       → Speaker+ (not used - internal audio disabled)
Pin 15 (MIC_GND2)   → Microphone ground (connect to GND)
Pin 26 (VCC_RF)     ← +3.8V to +4.2V power
Pin 29 (ANT)        → SMA Antenna connector
Pin 30 (GND)        → Common ground
Pin 32 (NC)         - Not connected
```

**Important connections:**
- **RXD (Pin 2)**: Data input from RPi (3.3V level)
- **TXD (Pin 3)**: Data output to RPi (2.8V level - compatible with RPi GPIO)
- **+BATT (Pin 7)**: Power input 3.8-4.2V
- **PWR (Pin 9)**: Power key (pulse for 1 second to turn ON)
- **RST (Pin 5)**: Reset (pulse for 100ms to reset)
- **GND (Pins 4,8,10,30)**: All grounds connected together
- **ANT (Pin 29)**: External antenna (SMA connector)

---

## STEP-BY-STEP WIRING

### Step 1: Prepare Cables and Connectors
**You need:**
- 6× female-to-female jumper wires (APM2.8 to RPi UART)
- 6× female-to-female jumper wires (SIM800L to RPi UART)
- 4× female-to-female jumper wires (Power distribution)
- 1× breadboard or small PCB board
- Soldering iron + solder (for permanent connections)

**Color coding (recommended):**
- Red = Power (+5V or +3.3V)
- Black = Ground (GND)
- Yellow = Data TX
- Orange = Data RX
- Green = Control signals

---

### Step 2: APM2.8 to Raspberry Pi UART Connection

**Cable mapping:**
```
APM2.8 Telemetry Port    →    Raspberry Pi GPIO
─────────────────────────────────────────────
GND (black)              →    Pin 4 or 6 (GND)
RX1 (yellow)             →    Pin 8 (GPIO 14 - TXD)
TX1 (orange)             →    Pin 10 (GPIO 15 - RXD)
```

**Steps:**
1. Turn OFF Raspberry Pi
2. Turn OFF APM2.8 (disconnect battery/USB if powered)
3. Locate APM2.8 Telemetry Port (white 3-pin connector on side)
4. Connect APM2.8 GND → RPi Pin 4 (any GND)
5. Connect APM2.8 RX1 → RPi Pin 8 (GPIO 14 - TXD)
6. Connect APM2.8 TX1 → RPi Pin 10 (GPIO 15 - RXD)
7. Double-check all connections before powering on

---

### Step 3: SIM800L to Raspberry Pi UART Connection

**Cable mapping:**
```
SIM800L Module           →    Raspberry Pi GPIO
─────────────────────────────────────────────
GND (Pin 4, 8, 10, 30)  →    Pin 4 or 6 (GND)
RXD (Pin 2)             →    Pin 29 (GPIO 5 - TX1)
TXD (Pin 3)             →    Pin 31 (GPIO 6 - RX1)
```

**Steps:**
1. Raspberry Pi powered OFF
2. Insert SIM card into SIM800L (SIM slot on side/bottom)
3. Connect SIM800L GND (any pin) → RPi Pin 4 or 6
4. Connect SIM800L RXD (Pin 2) → RPi Pin 29 (GPIO 5)
5. Connect SIM800L TXD (Pin 3) → RPi Pin 31 (GPIO 6)

---

### Step 4: SIM800L Power Connection

**IMPORTANT:** SIM800L needs 3.8-4.2V, not 5V!

**Option A: Using USB Power Bank (for testing)**
1. Get USB 5V power bank
2. Connect to voltage step-down module (5V → 3.8V)
3. Output of regulator → SIM800L Pin 7 (+BATT)
4. GND of regulator → SIM800L GND pins

**Option B: Using Raspberry Pi GPIO (for integration)**
```
RPi 3.3V ──[Boost Regulator]──[Current limiter]→ SIM800L +BATT
RPi GND ──────────────────────────────────────→ SIM800L GND

Circuit:
RPi Pin 1 (3.3V) ──[MT3608 Boost]→ 3.8V ──→ SIM800L Pin 7
RPi Pin 4 (GND) ───────────────────────────→ SIM800L GND
```

---

### Step 5: SIM800L Control Pins (Optional but Recommended)

**Power Key (PWR):**
```
RPi GPIO 18 ──[2.2kΩ resistor]──→ SIM800L Pin 9 (PWR)
RPi GND ────────────────────────→ SIM800L GND
```
**Function:** Control power on/off from software

**Reset (RST):**
```
RPi GPIO 17 ──[2.2kΩ resistor]──→ SIM800L Pin 5 (RST)
RPi GND ────────────────────────→ SIM800L GND
```
**Function:** Reset module from software

**Status (STATUS):**
```
SIM800L Pin ?? (STATUS output) ──→ RPi GPIO 27
RPi GND ────────────────────────→ Common GND
```
**Function:** Monitor if module is powered

---

## POWER DISTRIBUTION

### Total Power Budget
```
Device              Voltage    Current    Power
────────────────────────────────────────────
Raspberry Pi 4B     5V         3A         15W
APM2.8              5V         1A         5W
SIM800L             3.8V       1.5A       5.7W
────────────────────────────────────────────
Total                           5.5A       25.7W
```

### Recommended Power Supplies
- **Raspberry Pi**: 5V / 3A USB-C power adapter (official)
- **APM2.8**: 5V from Battery BEC (built-in regulator reduces voltage to 5V)
- **SIM800L**: 3.8-4.2V from separate step-down converter

### Battery-Powered Setup (For Drone)
```
Battery ─→ BEC 1 (5V/3A) ──→ Raspberry Pi
        └─→ BEC 2 (5V/1A) ──→ APM2.8
        └─→ Step-down (3.8V) ──→ SIM800L
```

---

## SAFETY PRECAUTIONS

⚠️ **Voltage Levels:**
- Don't connect 5V to SIM800L (will damage module!)
- RPi GPIO pins are 3.3V (safe with SIM800L 2.8V output)
- Use voltage divider if needed for 5V inputs

⚠️ **Current Limits:**
- SIM800L can draw up to 1.5A during transmission
- RPi GPIO can only provide 16mA per pin (use transistor for power control)
- Use separate power supplies for SIM800L

⚠️ **Electromagnetic Interference:**
- Keep SIM800L antenna 10cm away from flight controller compass
- Twist UART cables to reduce noise
- Use ferrite rings on cables if experiencing errors

⚠️ **Ground Connection:**
- ALWAYS connect common ground between all devices
- Bad ground = communication failures
- Check GND connections first if system doesn't work

---

## VERIFICATION CHECKLIST

Before powering on, verify:

### Visual Inspection
- [ ] All jumper wires are firmly connected
- [ ] No bent or broken pins
- [ ] No exposed wires touching each other
- [ ] SIM card inserted properly in SIM800L
- [ ] External antenna connected to SIM800L
- [ ] Power supplies are correct voltage

### Connection Verification
- [ ] APM2.8 GND → RPi GND (Pin 4)
- [ ] APM2.8 RX1 → RPi GPIO 14 (Pin 8 - TXD)
- [ ] APM2.8 TX1 → RPi GPIO 15 (Pin 10 - RXD)
- [ ] SIM800L GND → RPi GND (Pin 4 or 6)
- [ ] SIM800L RXD → RPi GPIO 5 (Pin 29 - TX1)
- [ ] SIM800L TXD → RPi GPIO 6 (Pin 31 - RX1)
- [ ] SIM800L +BATT → 3.8V (NOT 5V)
- [ ] All grounds are common

### Device-Specific
- [ ] APM2.8 connected to USB for programming (first time)
- [ ] Raspberry Pi MicroSD card inserted
- [ ] RPi has power but NOT turned on yet

### Power-On Test
1. Power on Raspberry Pi first (5V)
2. Power on APM2.8 (from battery connector)
3. Wait 5 seconds, check for LEDs on SIM800L
4. If SIM800L LED blinks (on/off pattern), power is good
5. If no LED activity, check voltage with multimeter

---

## NEXT STEP

Proceed to **06-apm28-configuration.md** to configure ArduPilot settings.

