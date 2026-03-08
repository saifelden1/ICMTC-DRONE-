# ICMTC 2026 UAV Competition - Documentation Index
## Start Here - Complete Guide to All Documents

---

## QUICK START

**New to the project?** Read documents in this order:
1. **00-START-HERE.md** (this file) - Overview
2. **requirements.md** - Competition requirements
3. **01-complete-system-guide.md** - System architecture
4. **flight-controller-comparison.md** - Choose your hardware
5. **02-implementation-guide.md** - Build and test
6. **03-code-and-execution.md** - Programming and competition day

---

## DOCUMENT OVERVIEW

### **requirements.md**
**What it contains:**
- Competition rules and requirements
- Mission 1 and Mission 2 details
- Scoring breakdown
- Timeline and deadlines
- Team structure requirements

**When to read:** First - understand what you're building for

**Key sections:**
- Mission requirements
- Technical specifications
- Safety requirements
- Deliverables (PDR, CDR, FRR)

---

### **01-complete-system-guide.md**
**What it contains:**
- Complete system architecture
- Hardware components list
- Software stack explanation
- Data flow diagrams
- Flight modes explained
- Mission strategies overview

**When to read:** Second - understand the big picture

**Key sections:**
- System architecture diagram
- Hardware bill of materials (~$1,375)
- Software technology stack
- Flight modes (STABILIZE, AUTO, GUIDED, RTL, etc.)
- Mission 1 vs Mission 2 strategies

**Key takeaway:** 
- Pixhawk = main brain (controls motors, navigation)
- Raspberry Pi = optional helper (vision, mission logic)
- Ground Station = mission planning and monitoring
- You need ~1000 lines of Python code

---

### **flight-controller-comparison.md**
**What it contains:**
- Which flight controllers support waypoint navigation
- Price comparison ($50 - $350)
- Feature differences
- Recommendations for competition

**When to read:** Before buying hardware

**Key sections:**
- Tier 1: Premium ($250-350) - Cube Orange, Cube Black, Pixhawk 4
- Tier 2: Mid-range ($50-120) - Pixhawk 2.4.8 clones
- Tier 3: Budget (avoid) - APM 2.8, racing controllers
- What differentiates controllers
- Recommendations

**Key takeaway:**
- ALL Pixhawk-based controllers support waypoint navigation
- Price difference = reliability and sensor quality, NOT features
- Recommended: Pixhawk 4 ($200) - best value
- Budget option: Radiolink Pixhawk ($100) - good enough
- Premium option: Cube Orange ($300) - maximum reliability

---

### **02-implementation-guide.md**
**What it contains:**
- 12-week development timeline
- Hardware assembly instructions
- Software setup (Pixhawk + Raspberry Pi)
- Testing procedures (ground and flight)
- Tuning and optimization
- Practice schedule

**When to read:** When you start building

**Key sections:**
- Week-by-week timeline
- Hardware assembly steps
- Pixhawk configuration (Mission Planner)
- Raspberry Pi setup
- Flight testing progression (8 test flights)
- PID tuning
- Pre-flight checklist

**Key takeaway:**
- 12 weeks from zero to competition-ready
- Start with manual flight, add autonomy gradually
- Test extensively before competition
- Follow the testing progression (don't skip steps!)

---

### **03-code-and-execution.md**
**What it contains:**
- Ready-to-use Python code
- Mission 1 implementation (semi-manual)
- Mission 2 implementation (full autonomous)
- Computer vision system
- Competition day procedures
- Troubleshooting guide

**When to read:** When you start programming

**Key sections:**
- Connection test code
- Mission 1 helper script (auto takeoff/landing)
- Mission 2 full autonomous script
- Vision system (flag detection)
- Competition day execution steps
- Emergency procedures

**Key takeaway:**
- Mission 1: Minimal code needed (just takeoff/landing)
- Mission 2: ~1000 lines of Python
- All code is provided and ready to use
- Copy, test, and customize for your needs

---

## READING PATHS

### Path 1: "I want to understand the system first"
1. requirements.md (competition rules)
2. 01-complete-system-guide.md (architecture)
3. flight-controller-comparison.md (hardware choices)
4. 02-implementation-guide.md (how to build)
5. 03-code-and-execution.md (programming)

### Path 2: "I want to start building now"
1. requirements.md (know what you're building)
2. flight-controller-comparison.md (buy hardware)
3. 02-implementation-guide.md (assembly and setup)
4. 01-complete-system-guide.md (understand as you build)
5. 03-code-and-execution.md (programming)

### Path 3: "I just want the code"
1. 03-code-and-execution.md (all the code)
2. 01-complete-system-guide.md (understand what the code does)
3. 02-implementation-guide.md (testing procedures)

### Path 4: "Competition is next week!"
1. 03-code-and-execution.md (competition day procedures)
2. 02-implementation-guide.md (pre-flight checklist)
3. requirements.md (scoring optimization)

---

## KEY CONCEPTS SUMMARY

### System Architecture
```
Ground Station (Laptop)
    ↓ (uploads waypoints before flight)
Pixhawk (Main Brain)
    ↓ (controls motors, navigates)
Motors (Spin)
    ↓
Drone Flies!

Optional for Mission 2:
Raspberry Pi (Helper)
    ↓ (detects flags, sends commands)
Pixhawk (executes commands)
```

### Mission Strategies

**Mission 1: Semi-Manual**
- Auto takeoff → Manual flight → Auto landing
- Expected score: 170-180 / 200 points
- Easier, more reliable

**Mission 2: Full Autonomous**
- Auto everything with computer vision
- Expected score: 180-200 / 200 points
- More complex, impressive

### Hardware Budget
- Minimum: ~$1,000 (budget components)
- Recommended: ~$1,375 (good components)
- Premium: ~$1,800 (best components)

### Programming Effort
- Mission 1: ~100 lines of Python (minimal)
- Mission 2: ~1,000 lines of Python (moderate)
- Difficulty: Beginner to intermediate
- Time: 8-10 weeks with testing

### Timeline
- Week 1-4: Assembly and manual flight
- Week 5-8: Autonomous basics
- Week 9-10: Computer vision
- Week 11-12: Competition practice

---

## FREQUENTLY ASKED QUESTIONS

### Q: Do I need to program the flight controller?
**A:** NO! Pixhawk runs ArduPilot firmware (pre-compiled). You just configure parameters using Mission Planner (point-and-click).

### Q: What programming do I need to do?
**A:** Python scripts on Raspberry Pi for:
- Mission logic (~500 lines)
- Computer vision (~300 lines)
- Helper functions (~200 lines)
Total: ~1000 lines of beginner-friendly Python

### Q: Can I do Mission 1 without Raspberry Pi?
**A:** YES! Mission 1 can be done with just Pixhawk + RC transmitter. Raspberry Pi is only needed for Mission 2 (vision).

### Q: Which flight controller should I buy?
**A:** 
- Best value: Pixhawk 4 ($200)
- Budget: Radiolink Pixhawk ($100)
- Premium: Cube Orange ($300)
All support waypoint navigation!

### Q: Do I need ROS?
**A:** NO! ROS is too complex for this competition. Use DroneKit (Python library) instead.

### Q: What about the ground vehicle?
**A:** It's just a dumb weight (2-3 kg). NO programming needed. NO electronics needed. Just a weighted object.

### Q: Can I switch between manual and autonomous?
**A:** YES! You can switch flight modes anytime using RC transmitter switch.

### Q: How long does it take to build?
**A:** 
- Hardware assembly: 1-2 weeks
- Software setup: 1-2 weeks
- Testing and tuning: 8-10 weeks
- Total: 12 weeks from zero to competition-ready

### Q: What if I've never flown a drone before?
**A:** Follow the 02-implementation-guide.md testing progression. Start with manual flight, build confidence, then add autonomy gradually.

### Q: What's the expected competition score?
**A:**
- Mission 1 (semi-manual): 170-180 / 200 points
- Mission 2 (autonomous): 180-200 / 200 points
- Design reports: 100 points
- Flight readiness: 150 points
- **Total: 600-630 / 650 points** (very competitive!)

---

## CRITICAL SUCCESS FACTORS

### Technical
1. ✓ Reliable GPS lock (>10 satellites)
2. ✓ Well-tuned flight controller
3. ✓ Tested payload release (100+ times)
4. ✓ Calibrated vision system (>90% accuracy)
5. ✓ Backup batteries and spare parts

### Operational
1. ✓ Experienced safety pilot
2. ✓ Clear communication protocols
3. ✓ Practiced emergency procedures
4. ✓ Efficient pre-flight checklist
5. ✓ Time management

### Strategic
1. ✓ Balanced approach (manual + autonomous)
2. ✓ Prioritize reliability over complexity
3. ✓ Practice extensively (50+ flights)
4. ✓ Have backup plans
5. ✓ Stay calm under pressure

---

## NEXT STEPS

### If you're just starting:
1. Read requirements.md
2. Read 01-complete-system-guide.md
3. Read flight-controller-comparison.md
4. Order hardware
5. Start with 02-implementation-guide.md Week 1

### If you have hardware:
1. Follow 02-implementation-guide.md assembly steps
2. Set up Pixhawk using Mission Planner
3. Calibrate sensors
4. Start flight testing

### If you're ready to program:
1. Set up Raspberry Pi
2. Copy code from 03-code-and-execution.md
3. Test connection
4. Start with Mission 1 helper script
5. Progress to Mission 2

### If competition is soon:
1. Review 03-code-and-execution.md competition procedures
2. Practice full mission sequences
3. Prepare spare parts
4. Review emergency procedures
5. Get plenty of sleep before competition day!

---

## DOCUMENT CHANGE LOG

**Version 1.0 (Current)**
- Initial documentation
- All 6 documents created
- Complete system coverage
- Ready for implementation

---

## SUPPORT & RESOURCES

### Official Documentation
- ArduPilot: https://ardupilot.org/copter/
- Mission Planner: https://ardupilot.org/planner/
- DroneKit Python: https://dronekit-python.readthedocs.io/

### Community
- ArduPilot Forum: https://discuss.ardupilot.org/
- DroneKit Forum: https://discuss.dronekit.io/
- Reddit: r/diydrones, r/Multicopter

### Video Tutorials
- Painless360 (YouTube) - Excellent ArduPilot tutorials
- ArduPilot Official Channel
- Mission Planner tutorials

---

## FINAL NOTES

**This documentation provides everything you need to:**
- ✓ Understand the system architecture
- ✓ Choose the right hardware
- ✓ Assemble the drone
- ✓ Configure the flight controller
- ✓ Write the necessary code
- ✓ Test thoroughly
- ✓ Compete successfully

**Your strategy is excellent:**
- Mission 1: Prioritize reliability (semi-manual)
- Mission 2: Demonstrate capability (full autonomous)
- Expected score: 600-630 / 650 points (very competitive!)

**Remember:**
- Start simple, add complexity gradually
- Test extensively (50+ flights recommended)
- Have backup plans
- Practice emergency procedures
- Stay within your comfort zone on competition day

**Good luck with your competition! You have everything you need to succeed.**

---

**Questions? Start with the document that matches your current need, then work through the others as you progress. All documents are designed to work together as a complete system.**
