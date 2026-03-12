# Gazebo Customization Guide
## World Map, Drone Model, and Camera Setup for Ubuntu 22.04 + Gazebo Harmonic

---

## Overview

This guide covers:
1. **Changing the world/map** — what the drone flies over
2. **Changing the drone model** — what the drone looks like
3. **Adding a camera to the drone** — for AI/flag detection
4. **Viewing camera feed inside Gazebo** — live viewport in the 3D window
5. **Reading camera feed in Python** — for your AI model

---

## How a World File (.sdf) Works

Everything in Gazebo is defined in a `.sdf` (Simulation Description Format) file.
Think of it as a blueprint that says:
- What terrain/ground to use
- What objects exist (trees, buildings, flags)
- What drone model to load
- What sensors the drone has (GPS, IMU, camera)
- What plugins to load (ArduPilot bridge)

```
iris_runway.sdf
├── world settings (lighting, gravity, physics)
├── ground plane (flat runway terrain)
├── drone model (iris quadcopter)
│   ├── body + 4 motors
│   ├── GPS sensor
│   ├── IMU sensor
│   ├── ArduPilot plugin (talks to SITL)
│   └── camera sensor (if added)
└── other objects (trees, buildings, flags)
```

The `.sdf` file you already have is at:
```
~/ardupilot_gazebo/worlds/iris_runway.sdf
```

---

## Part 1: Changing the World Map

### Option A — Use a Different Built-in World (Easiest)

List available worlds:
```bash
ls ~/ardupilot_gazebo/worlds/
```

Launch with a different world:
```bash
# Flat runway (default)
gz sim -v4 ~/ardupilot_gazebo/worlds/iris_runway.sdf

# Arducopter runway variant
gz sim -v4 ~/ardupilot_gazebo/worlds/iris_arducopter_runway.sdf
```

### Option B — Download Worlds from Gazebo Fuel (Online Library)

Gazebo Fuel is the official online model/world library:
```
https://app.gazebosim.org/
```

Steps:
1. Go to https://app.gazebosim.org/
2. Click **Worlds** in the top menu
3. Find a world you like (e.g. "Warehouse", "Outdoor", "Urban")
4. Click **Download** → it gives you a `.sdf` or `.zip`
5. Extract it to:
   ```bash
   mkdir -p ~/.gz/models
   # Place extracted folder there
   ```
6. Launch it:
   ```bash
   gz sim -v4 /path/to/downloaded/world.sdf
   ```

### Option C — Edit the Ground Texture (Simple Map Change)

Open the world file and change the ground:
```bash
cp ~/ardupilot_gazebo/worlds/iris_runway.sdf ~/ardupilot_gazebo/worlds/my_world.sdf
gedit ~/ardupilot_gazebo/worlds/my_world.sdf
```

Find and change the ground plane material:
```xml
<!-- Find this section in the .sdf -->
<model name="ground_plane">
  <static>true</static>
  <link name="link">
    <collision name="collision">
      <geometry>
        <plane>
          <normal>0 0 1</normal>
          <size>5000 5000</size>   <!-- Change size of ground -->
        </plane>
      </geometry>
    </collision>
    <visual name="visual">
      <geometry>
        <plane>
          <normal>0 0 1</normal>
          <size>5000 5000</size>
        </plane>
      </geometry>
      <material>
        <ambient>0.8 0.8 0.8 1</ambient>   <!-- Change color: R G B -->
        <diffuse>0.8 0.8 0.8 1</diffuse>
      </material>
    </visual>
  </link>
</model>
```

### Option D — Add Objects to the World (Flags, Buildings, etc.)

Add a flag object to the world (for Task 2 testing):
```xml
<!-- Add this inside the <world> tag in your .sdf file -->
<model name="flag_target">
  <static>true</static>
  <pose>50 30 0 0 0 0</pose>   <!-- X=50m, Y=30m from drone start -->
  <link name="link">
    <visual name="visual">
      <geometry>
        <box>
          <size>1 1 2</size>   <!-- 1m x 1m x 2m tall flag pole -->
        </box>
      </geometry>
      <material>
        <ambient>1 0 0 1</ambient>   <!-- Red color -->
        <diffuse>1 0 0 1</diffuse>
      </material>
    </visual>
    <collision name="collision">
      <geometry>
        <box>
          <size>1 1 2</size>
        </box>
      </geometry>
    </collision>
  </link>
</model>
```

Launch your custom world:
```bash
gz sim -v4 ~/ardupilot_gazebo/worlds/my_world.sdf
```

---

## Part 2: Changing the Drone Model

### Understanding the Model Structure

The drone model is a folder with this structure:
```
iris_with_ardupilot/
├── model.config      ← name, description, author
└── model.sdf         ← actual 3D model, physics, sensors, plugins
```

All models are stored at:
```bash
ls ~/ardupilot_gazebo/models/
```

### Option A — Use a Different Existing Model

In your world `.sdf`, find the drone include:
```xml
<include>
  <uri>model://iris_with_ardupilot</uri>
  <pose>0 0 0.195 0 0 0</pose>
</include>
```

Change `iris_with_ardupilot` to another model name from:
```bash
ls ~/ardupilot_gazebo/models/
```

### Option B — Download a Custom Drone Model from Gazebo Fuel

1. Go to https://app.gazebosim.org/models
2. Search for "quadcopter" or "drone"
3. Download the model
4. Place the extracted folder in:
   ```bash
   ~/ardupilot_gazebo/models/my_drone/
   ```
5. Update the world `.sdf`:
   ```xml
   <include>
     <uri>model://my_drone</uri>
     <pose>0 0 0.2 0 0 0</pose>
   </include>
   ```

> ⚠️ **Important**: The downloaded model must have the ArduPilot plugin configured
> inside its `model.sdf` to communicate with SITL. The iris model already has this.
> If you use a custom model, you must add the plugin manually (see Part 3).

### Option C — Modify the Drone Appearance Only

To just change the color of the drone without changing its physics:
```bash
cp -r ~/ardupilot_gazebo/models/iris_with_ardupilot ~/ardupilot_gazebo/models/my_iris
gedit ~/ardupilot_gazebo/models/my_iris/model.sdf
```

Find the visual material sections and change colors:
```xml
<material>
  <ambient>0 0 1 1</ambient>   <!-- Blue drone -->
  <diffuse>0 0 1 1</diffuse>
</material>
```

---

## Part 3: Adding a Camera to the Drone

### Step 1: Copy the Iris Model to Edit It

```bash
cp -r ~/ardupilot_gazebo/models/iris_with_ardupilot \
      ~/ardupilot_gazebo/models/iris_with_camera
```

### Step 2: Edit the Model to Add a Camera Sensor

```bash
gedit ~/ardupilot_gazebo/models/iris_with_camera/model.sdf
```

Find the closing `</link>` tag of the main body link and add the camera **before** it:

```xml
<!-- ADD THIS BLOCK inside the main body <link> before </link> -->

<!-- Camera Mount (physical attachment point) -->
<joint name="camera_joint" type="fixed">
  <parent>base_link</parent>
  <child>camera_link</child>
</joint>

<link name="camera_link">
  <!-- Position: slightly forward and below the drone body -->
  <pose>0.1 0 -0.05 0 1.5708 0</pose>

  <!-- Camera Sensor -->
  <sensor name="downward_camera" type="camera">
    <camera>
      <!-- Field of view in radians (60 degrees) -->
      <horizontal_fov>1.047</horizontal_fov>
      <image>
        <width>640</width>
        <height>480</height>
        <format>R8G8B8</format>
      </image>
      <clip>
        <near>0.1</near>
        <far>100</far>
      </clip>
    </camera>
    <!-- Always active, 30fps -->
    <always_on>true</always_on>
    <update_rate>30</update_rate>
    <!-- SET TO TRUE to see camera viewport in Gazebo GUI -->
    <visualize>true</visualize>
    <!-- Topic name to publish frames to -->
    <topic>/drone/camera/image</topic>
  </sensor>
</link>
```

### Step 3: Update the World File to Use the Camera-Equipped Model

```bash
gedit ~/ardupilot_gazebo/worlds/my_world.sdf
```

Change:
```xml
<uri>model://iris_with_ardupilot</uri>
```
To:
```xml
<uri>model://iris_with_camera</uri>
```

### Step 4: Launch and Verify

```bash
gz sim -v4 ~/ardupilot_gazebo/worlds/my_world.sdf
```

In Gazebo, right-click on the drone → **View** → **Camera** to see the camera viewport.

---

## Part 4: Viewing Camera Feed INSIDE Gazebo

### Yes — You CAN see the camera feed live inside the Gazebo window!

There are two ways:

### Method A — Camera Viewport Panel (Built-in)

1. Launch Gazebo with your camera-equipped world
2. In the Gazebo GUI, click the **plugins button** (puzzle piece icon, top right)
3. Click **Image Display**
4. In the Image Display panel, set topic to: `/drone/camera/image`
5. You will see the live drone camera feed in a panel inside Gazebo

### Method B — Command Line Viewer

In a separate terminal while Gazebo is running:
```bash
# List all available image topics
gz topic -l | grep camera

# View the camera feed in a popup window
gz topic -e -t /drone/camera/image
```

### Method C — View with Python + OpenCV

```bash
# Install required packages
pip3 install opencv-python

# Then use this Python script to view the feed
python3 view_gazebo_camera.py
```

Create `view_gazebo_camera.py`:
```python
#!/usr/bin/env python3
"""
View Gazebo camera feed using gz-transport Python bindings
"""
import subprocess
import cv2
import numpy as np

# Use gz topic to stream images and display with OpenCV
# Run: gz topic -e -t /drone/camera/image | python3 parse_image.py
print("To view camera feed, run:")
print("  gz topic -e -t /drone/camera/image")
print("Or open Gazebo GUI → Plugins → Image Display → /drone/camera/image")
```

---

## Part 5: Reading Camera Feed in Python for AI Detection

This is the approach for Task 2 — reading the Gazebo camera and running your AI model.

### Install Dependencies

```bash
pip3 install opencv-python numpy pymavlink
```

### How to Read Gazebo Camera in Python

Gazebo Harmonic publishes camera images on a gz-transport topic.
The easiest way to read it in Python is via the `ros_gz` bridge:

```bash
# Install the ROS-Gazebo bridge
sudo apt install -y ros-humble-ros-gz-bridge

# Bridge the Gazebo camera topic to ROS 2
source /opt/ros/humble/setup.bash
ros2 run ros_gz_bridge parameter_bridge \
  /drone/camera/image@sensor_msgs/msg/Image@gz.msgs.Image
```

Then in Python:
```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
import cv2
import numpy as np

class CameraReader(Node):
    def __init__(self):
        super().__init__('camera_reader')
        self.subscription = self.create_subscription(
            Image,
            '/drone/camera/image',
            self.image_callback,
            10
        )
        self.latest_frame = None

    def image_callback(self, msg):
        # Convert ROS Image message to OpenCV frame
        frame = np.frombuffer(msg.data, dtype=np.uint8)
        frame = frame.reshape((msg.height, msg.width, 3))
        self.latest_frame = frame

    def get_frame(self):
        return self.latest_frame
```

---

## Part 6: Complete Custom World File Example

Here is a complete ready-to-use world file with:
- Flat terrain
- A red flag target placed 50m ahead
- The camera-equipped iris drone

Save this as `~/ardupilot_gazebo/worlds/task2_world.sdf`:

```xml
<?xml version="1.0" ?>
<sdf version="1.9">
  <world name="task2_world">

    <!-- Physics -->
    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>

    <!-- Plugins -->
    <plugin filename="gz-sim-physics-system"
            name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system"
            name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system"
            name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system"
            name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>

    <!-- Sunlight -->
    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.5 0.1 -0.9</direction>
    </light>

    <!-- Ground Plane -->
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>500 500</size>
            </plane>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>500 500</size>
            </plane>
          </geometry>
          <material>
            <ambient>0.3 0.5 0.2 1</ambient>
            <diffuse>0.3 0.5 0.2 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <!-- RED FLAG TARGET (place at 50m ahead, 0m side) -->
    <model name="flag_target">
      <static>true</static>
      <pose>50 0 0 0 0 0</pose>
      <link name="link">
        <!-- Flag pole -->
        <visual name="pole_visual">
          <pose>0 0 1 0 0 0</pose>
          <geometry>
            <cylinder>
              <radius>0.05</radius>
              <length>2</length>
            </cylinder>
          </geometry>
          <material>
            <ambient>0.5 0.5 0.5 1</ambient>
          </material>
        </visual>
        <!-- Red flag -->
        <visual name="flag_visual">
          <pose>0.5 0 2.2 0 0 0</pose>
          <geometry>
            <box>
              <size>1.0 0.6 0.01</size>
            </box>
          </geometry>
          <material>
            <ambient>1 0 0 1</ambient>
            <diffuse>1 0 0 1</diffuse>
          </material>
        </visual>
        <collision name="collision">
          <geometry>
            <box><size>1 1 2</size></box>
          </geometry>
        </collision>
      </link>
    </model>

    <!-- DRONE (camera-equipped iris) -->
    <include>
      <uri>model://iris_with_camera</uri>
      <pose>0 0 0.195 0 0 0</pose>
    </include>

  </world>
</sdf>
```

Launch it:
```bash
gz sim -v4 ~/ardupilot_gazebo/worlds/task2_world.sdf
```

---

## Part 7: Full Startup Sequence for Task 2 Testing

Open **4 terminals** in this order:

### Terminal 1 — Gazebo (3D World + Camera)
```bash
source ~/.bashrc
gz sim -v4 ~/ardupilot_gazebo/worlds/task2_world.sdf
```
- You will see the drone on green terrain with a red flag 50m ahead
- Click Plugins → Image Display → `/drone/camera/image` to see camera feed

### Terminal 2 — ArduPilot SITL
```bash
source ~/.bashrc
cd ~/ardupilot/ArduCopter
../Tools/autotest/sim_vehicle.py \
  -v ArduCopter \
  -f gazebo-iris \
  --model JSON \
  --console \
  --map
```

### Terminal 3 — ROS-Gazebo Camera Bridge (for Python AI)
```bash
source /opt/ros/humble/setup.bash
ros2 run ros_gz_bridge parameter_bridge \
  /drone/camera/image@sensor_msgs/msg/Image@gz.msgs.Image
```

### Terminal 4 — Your Mission Python Script
```bash
python3 ~/Desktop/DronePRJ/ICMTC-DRONE-/task2_mission.py
```

---

## Summary

| Feature | How | File to Edit |
|---|---|---|
| Change terrain/map | Edit ground plane size/color or use Fuel world | `my_world.sdf` |
| Add objects (flags) | Add `<model>` blocks to world `.sdf` | `my_world.sdf` |
| Change drone model | Change `<uri>model://...` in world `.sdf` | `my_world.sdf` |
| Add camera to drone | Add `<sensor type="camera">` to drone model `.sdf` | `iris_with_camera/model.sdf` |
| View camera in Gazebo | Plugins → Image Display → topic name | Gazebo GUI |
| Read camera in Python | Via ROS-Gazebo bridge + `sensor_msgs/Image` | Python script |
| Use laptop webcam instead | `cv2.VideoCapture(0)` in Python | Python script only |
