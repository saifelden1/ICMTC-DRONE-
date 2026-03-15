# 14 — Drone Model & Map Customization in Gazebo (Simple Guide)

---

## First: Understand the 2 Files That Control Everything

When you launch Gazebo, you run this command:
```bash
gz sim -v4 ~/ardupilot_gazebo/worlds/iris_runway.sdf
```

There are **2 types of files** involved:

### 1. The World File (`.sdf` in `worlds/`)
Think of this as the **map/environment** — what the world looks like (runway, warehouse, etc.)

Your available worlds right now:
```
iris_runway.sdf       ← the one you use (flat runway)
iris_warehouse.sdf    ← indoor warehouse environment
zephyr_runway.sdf     ← runway for fixed-wing plane
gimbal.sdf            ← simple world for gimbal testing
```

### 2. The Model Files (folders in `models/`)
Think of these as **which drone** appears in that world.

Your available drone models right now:
```
iris_with_gimbal      ← quadcopter WITH a camera gimbal (what you use now)
iris_with_standoffs   ← same quadcopter, NO gimbal
iris_with_ardupilot   ← simplified iris
zephyr                ← fixed-wing plane
```

The world file (`iris_runway.sdf`) **points to** the model (`iris_with_gimbal`). That's the connection.

---

## Part 1: How to Change the Drone Model

### How It Works

The world file (`iris_runway.sdf`) contains this line:

```
~/ardupilot_gazebo/worlds/iris_runway.sdf
```

Inside that file, it references a **model** (e.g., `iris_with_gimbal`). To use a different drone, you either:
- Swap the model reference in the `.sdf` file, or
- Create a new world `.sdf` that uses your custom model

---

### Step 1: Open the World File and Find the Drone Line

```bash
gedit ~/ardupilot_gazebo/worlds/iris_runway.sdf
```

Inside that file, search for this section (Ctrl+F → search `iris_with_gimbal`):

```xml
<include>
  <uri>model://iris_with_gimbal</uri>   ← THIS is the drone being used
  <pose>0 0 0.195 0 0 0</pose>
</include>
```

### Step 2: Change the Model Name

Just change `iris_with_gimbal` to another model. For example, to use the drone **without** a gimbal:

```xml
<include>
  <uri>model://iris_with_standoffs</uri>   ← changed to no-gimbal version
  <pose>0 0 0.195 0 0 0</pose>
</include>
```

Save the file. Next time you launch Gazebo, the new drone appears.

> ⚠️ **Only use models that have ArduPilot support** (explained below). The safe choices from your installed models are:
> - `iris_with_gimbal` ✅
> - `iris_with_standoffs` ✅
> - `iris_with_ardupilot` ✅
> - `zephyr` ❌ (needs fixed-wing SITL, not copter)

---

### Step 3: Why Some Models Won't Work (the Plugin Explained Simply)

Think of it like this:

- **Gazebo** is just a 3D physics game engine. It doesn't know what ArduPilot is.
- **SITL** (ArduPilot) is the flight controller. It sends motor speed commands over UDP.
- The **ArduPilotPlugin** is a translator that sits inside the drone model and connects the two.

```
SITL → sends "spin motors at 70%" → ArduPilotPlugin → tells Gazebo rotors to spin
Gazebo → drone moves, IMU changes → ArduPilotPlugin → sends sensor data back to SITL
```

If a model **does NOT have this plugin**, SITL's commands go nowhere — the drone just sits frozen.

**How to check** if a model has the plugin:
```bash
grep "ArduPilotPlugin" ~/ardupilot_gazebo/models/iris_with_gimbal/model.sdf
```
If it prints something → ✅ it has the plugin.
If it prints nothing → ❌ it doesn't — SITL won't control it.

---

### Step 4: What's Inside the Plugin (Understanding, Not Editing)

You don't need to edit this — just understand what it does.

The plugin inside `iris_with_gimbal/model.sdf` tells Gazebo:

| Setting | What it means |
|---|---|
| `fdm_port_in: 9002` | Listen on UDP port 9002 for motor commands from SITL |
| `imuName` | Which IMU sensor in the model to read and send to SITL |
| `control channel="0"` | SITL motor 1 → spin rotor_0_joint |
| `control channel="1"` | SITL motor 2 → spin rotor_1_joint |
| `multiplier: 838` | Max speed (positive = spins one way) |
| `multiplier: -838` | Max speed (negative = spins opposite way) |

**You only need to touch this** if you're adding a brand new drone model that has no plugin yet. For now, just use the existing iris models.

---

---

### Step 4: Add the ArduPilot Plugin to Your Model

This is the most important step. Without it, SITL sends motor commands into a void — Gazebo receives nothing and the drone never moves.

#### What the Plugin Does

The `ArduPilotPlugin` is the **bridge** between ArduPilot SITL and Gazebo:

```
SITL  --[UDP 9002]-→  ArduPilotPlugin  →  spins rotors in Gazebo
SITL  ←-[UDP JSON]--  ArduPilotPlugin  ←  reads IMU/GPS from Gazebo
```

It maps each SITL **servo/motor channel** (1–16) to a **joint** in the Gazebo model (a rotor joint), and reads back sensor data (IMU, GPS, rangefinder) to send to SITL.

---

#### The Real Plugin Block (from `iris_with_gimbal/model.sdf`)

Here is the **exact working plugin** used by the iris drone. This is your reference when adding it to a new model:

```xml
<plugin name="ArduPilotPlugin" filename="ArduPilotPlugin">

  <!-- Network: SITL sends PWM commands to port 9002 -->
  <fdm_addr>127.0.0.1</fdm_addr>
  <fdm_port_in>9002</fdm_port_in>
  <connectionTimeoutMaxCount>5</connectionTimeoutMaxCount>
  <lock_step>1</lock_step>
  <no_time_sync>1</no_time_sync>

  <!-- Coordinate frame conventions (required by ArduPilot) -->
  <modelXYZToAirplaneXForwardZDown degrees="true">0 0 0 180 0 0</modelXYZToAirplaneXForwardZDown>
  <gazeboXYZToNED degrees="true">0 0 0 180 0 90</gazeboXYZToNED>

  <!-- IMU sensor: format is  model::link::sensor_name -->
  <imuName>iris_with_standoffs::imu_link::imu_sensor</imuName>

  <!-- Motor channels: channel 0 = SITL servo output 1, etc. -->

  <!-- Rotor 0 — front-right, spins CCW (positive multiplier) -->
  <control channel="0">
    <jointName>iris_with_standoffs::rotor_0_joint</jointName>
    <useForce>1</useForce>
    <multiplier>838</multiplier>   <!-- max RPM, positive = CCW -->
    <offset>0</offset>
    <servo_min>1100</servo_min>
    <servo_max>1900</servo_max>
    <type>VELOCITY</type>
    <p_gain>0.20</p_gain>
    <i_gain>0</i_gain>
    <d_gain>0</d_gain>
    <i_max>0</i_max>
    <i_min>0</i_min>
    <cmd_max>2.5</cmd_max>
    <cmd_min>-2.5</cmd_min>
    <controlVelocitySlowdownSim>1</controlVelocitySlowdownSim>
  </control>

  <!-- Rotor 1 — back-left, spins CCW (positive multiplier) -->
  <control channel="1">
    <jointName>iris_with_standoffs::rotor_1_joint</jointName>
    <useForce>1</useForce>
    <multiplier>838</multiplier>
    <offset>0</offset>
    <servo_min>1100</servo_min>
    <servo_max>1900</servo_max>
    <type>VELOCITY</type>
    <p_gain>0.20</p_gain>
    <i_gain>0</i_gain>
    <d_gain>0</d_gain>
    <i_max>0</i_max>
    <i_min>0</i_min>
    <cmd_max>2.5</cmd_max>
    <cmd_min>-2.5</cmd_min>
    <controlVelocitySlowdownSim>1</controlVelocitySlowdownSim>
  </control>

  <!-- Rotor 2 — front-left, spins CW (negative multiplier) -->
  <control channel="2">
    <jointName>iris_with_standoffs::rotor_2_joint</jointName>
    <useForce>1</useForce>
    <multiplier>-838</multiplier>  <!-- negative = CW spin direction -->
    <offset>0</offset>
    <servo_min>1100</servo_min>
    <servo_max>1900</servo_max>
    <type>VELOCITY</type>
    <p_gain>0.20</p_gain>
    <i_gain>0</i_gain>
    <d_gain>0</d_gain>
    <i_max>0</i_max>
    <i_min>0</i_min>
    <cmd_max>2.5</cmd_max>
    <cmd_min>-2.5</cmd_min>
    <controlVelocitySlowdownSim>1</controlVelocitySlowdownSim>
  </control>

  <!-- Rotor 3 — back-right, spins CW (negative multiplier) -->
  <control channel="3">
    <jointName>iris_with_standoffs::rotor_3_joint</jointName>
    <useForce>1</useForce>
    <multiplier>-838</multiplier>
    <offset>0</offset>
    <servo_min>1100</servo_min>
    <servo_max>1900</servo_max>
    <type>VELOCITY</type>
    <p_gain>0.20</p_gain>
    <i_gain>0</i_gain>
    <d_gain>0</d_gain>
    <i_max>0</i_max>
    <i_min>0</i_min>
    <cmd_max>2.5</cmd_max>
    <cmd_min>-2.5</cmd_min>
    <controlVelocitySlowdownSim>1</controlVelocitySlowdownSim>
  </control>

</plugin>
```

---

#### How to Adapt This to a New Model

When you use a different drone model, you must change **3 things**:

**1. The joint names** — must match the joint names in your model's `.sdf`:
```bash
# List all joints in your model:
grep -n "joint name" ~/ardupilot_gazebo/models/YOUR_MODEL/model.sdf
```

**2. The IMU sensor path** — must match your model's link and sensor names:
```bash
# Find the IMU sensor in your model:
grep -n "imu" ~/ardupilot_gazebo/models/YOUR_MODEL/model.sdf
```

**3. The motor spin directions** — determined by your frame layout:
- **Positive `multiplier`** = Counter-clockwise (CCW)
- **Negative `multiplier`** = Clockwise (CW)
- Standard X-frame quad: rotors 0,1 = CCW (+838), rotors 2,3 = CW (−838)

---

#### Practical Example: Adding the Plugin to a New Quad

Say you downloaded a model called `my_quad` with joints named `rotor_front_right_joint`, etc.:

```xml
<!-- Replace the imuName with your model's actual IMU path -->
<imuName>my_quad::base_link::imu_sensor</imuName>

<!-- Replace joint names to match your model -->
<control channel="0">
  <jointName>my_quad::rotor_front_right_joint</jointName>
  <multiplier>838</multiplier>   <!-- CCW -->
  ...
</control>
<control channel="1">
  <jointName>my_quad::rotor_back_left_joint</jointName>
  <multiplier>838</multiplier>   <!-- CCW -->
  ...
</control>
<control channel="2">
  <jointName>my_quad::rotor_front_left_joint</jointName>
  <multiplier>-838</multiplier>  <!-- CW -->
  ...
</control>
<control channel="3">
  <jointName>my_quad::rotor_back_right_joint</jointName>
  <multiplier>-838</multiplier>  <!-- CW -->
  ...
</control>
```

> 💡 **Tip**: The easiest path is to always base your new model on `iris_with_standoffs` or `iris_with_gimbal` — just swap out the mesh/visual files. The plugin, joints, and physics are already correct.

---

## Part 2: Changing the Map / Environment

### What You Can Change

There are **3 different "maps"** in your simulation setup — they are separate things:

| Where | What you see | How to change |
|---|---|---|
| **Gazebo window** | 3D physics world (runway, warehouse…) | Change the `.sdf` world file |
| **MAVProxy map** (the 2D map window) | Real satellite imagery | Changes automatically with `--home=` |
| **QGroundControl** | Real satellite imagery | Changes automatically with `--home=` |

---

### Change the Gazebo 3D Environment

Just launch a different world file. Your available worlds:

```bash
# Flat runway (default)
gz sim -v4 ~/ardupilot_gazebo/worlds/iris_runway.sdf

# Indoor warehouse
gz sim -v4 ~/ardupilot_gazebo/worlds/iris_warehouse.sdf
```

That's it — no other changes needed.

---

### Make MAVProxy & QGroundControl Show Your Real Location

MAVProxy's map and QGroundControl already show **real satellite imagery** — they just need to know **where to center the map**.

You control this with the `--home=` flag when starting SITL:

```bash
sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON --map --console \
  --home=31.100857,29.986934,20,0
#           ↑ your lat    ↑ your lon  ↑ alt  ↑ heading
```

- `31.100857` → latitude (your Egyptian location)
- `29.986934` → longitude
- `20` → altitude in meters
- `0` → heading (0 = facing North)

**Result**: The drone appears on the real satellite map at your actual location in Egypt. QGroundControl shows the real streets, buildings, and terrain around that point.

---

### Make Gazebo Also Use Your Real GPS Coordinates

By default, Gazebo's origin (the center of the flat world) is at `0,0` — nowhere real. If you want Gazebo's physics world to be **GPS-tagged to your real location** (so that GPS readings inside Gazebo match Egypt):

**Step 1: Copy the world file:**
```bash
cp ~/ardupilot_gazebo/worlds/iris_runway.sdf \
   ~/ardupilot_gazebo/worlds/egypt_site.sdf
```

**Step 2: Open it and find the GPS origin block:**
```bash
gedit ~/ardupilot_gazebo/worlds/egypt_site.sdf
```

Search for `spherical_coordinates` (Ctrl+F). Change the values:

```xml
<spherical_coordinates>
  <surface_model>EARTH_WGS84</surface_model>
  <world_frame_orientation>ENU</world_frame_orientation>
  <latitude_deg>31.100857</latitude_deg>    <!-- your latitude -->
  <longitude_deg>29.986934</longitude_deg>  <!-- your longitude -->
  <elevation>20</elevation>                  <!-- your altitude -->
  <heading_deg>0</heading_deg>
</spherical_coordinates>
```

**Step 3: Launch with your new world:**
```bash
gz sim -v4 ~/ardupilot_gazebo/worlds/egypt_site.sdf
```

Now Gazebo's flat world is GPS-tagged to Egypt — simulated GPS will report your real coordinates.

---

## Part 3: Complete Launch Sequence (Your Setup)

**Terminal 1 — Start Gazebo:**
```bash
gz sim -v4 ~/ardupilot_gazebo/worlds/iris_runway.sdf
```
→ Then press **Play ▶️** in the Gazebo window

**Terminal 2 — Start SITL:**
```bash
cd ~/ardupilot/ArduCopter
sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON --map --console \
  --home=31.100857,29.986934,20,0
```

**Terminal 3 — Start QGroundControl:**
```bash
./QGroundControl-x86_64.AppImage
```

**In MAVProxy (after everything connects):**
```bash
mode GUIDED
arm throttle force
takeoff 10
```

---

## Part 4: Quick Troubleshooting

| Problem | Fix |
|---|---|
| Drone frozen in Gazebo after arm | Gazebo is paused — press Play ▶️ |
| Takeoff fails immediately | Wait 10 seconds after connecting before arming |
| Wrong location on QGC map | Add `--home=LAT,LON,ALT,0` to your SITL command |
| Model not found | Check spelling matches exactly what's in `~/ardupilot_gazebo/models/` |
| Want to validate your world file | Run: `gz sdf -k ~/ardupilot_gazebo/worlds/egypt_site.sdf` |
