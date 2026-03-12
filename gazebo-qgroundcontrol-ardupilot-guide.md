# Integrating Gazebo Simulation with QGroundControl and ArduPilot SITL

## Overview
This guide provides step-by-step instructions to simulate a drone using **Gazebo Harmonic**, **ArduPilot SITL**, **MAVROS (ROS 2 Humble)**, **QGroundControl**, and **Python MAVLink scripting** on **Ubuntu 22.04 (Jammy)**.

> ⚠️ **Note**: Gazebo 11 (Classic) is NOT supported on Ubuntu 22.04. This guide uses **Gazebo Harmonic** which is the correct version for Ubuntu 22.04 + ROS 2 Humble.

---

## Prerequisites

1. **Linux System**: Ubuntu 22.04 (Jammy Jellyfish).

2. **Add Required Repositories**:
   ```bash
   # Add Gazebo OSRF repository
   sudo sh -c 'echo "deb http://packages.osrfoundation.org/gazebo/ubuntu-stable $(lsb_release -sc) main" > /etc/apt/sources.list.d/gazebo-stable.list'
   wget https://packages.osrfoundation.org/gazebo.key -O - | sudo apt-key add -

   # Add ROS 2 repository
   sudo sh -c 'echo "deb http://packages.ros.org/ros2/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros2-latest.list'
   curl -s https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | sudo apt-key add -

   sudo apt update
   ```

3. **Install ROS 2 Humble**:
   ```bash
   sudo apt install -y ros-humble-desktop
   source /opt/ros/humble/setup.bash
   echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc
   ```

4. **Install Gazebo Harmonic**:
   ```bash
   sudo apt install -y gz-harmonic libgz-sim8-dev libgz-rendering8-dev
   ```
   - Verify the installation:
     ```bash
     gz sim --version
     ```

5. **Install ArduPilot SITL**:
   - Clone and build ArduPilot:
     ```bash
     git clone https://github.com/ArduPilot/ardupilot.git ~/ardupilot
     cd ~/ardupilot
     git submodule update --init --recursive
     Tools/environment_install/install-prereqs-ubuntu.sh -y
     . ~/.profile
     ```
   - Build the SITL binary:
     ```bash
     cd ~/ardupilot
     ./waf configure --board sitl
     ./waf build
     ```
   - Verify the binary exists:
     ```bash
     ls ~/ardupilot/build/sitl/bin/arducopter
     ```

6. **Install ArduPilot Gazebo Plugin** (connects ArduPilot SITL to Gazebo Harmonic):
   ```bash
   sudo apt install -y libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev rapidjson-dev
   git clone https://github.com/ArduPilot/ardupilot_gazebo ~/ardupilot_gazebo
   cd ~/ardupilot_gazebo && mkdir build && cd build
   cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
   make -j4
   ```
   - Set environment variables (add to `~/.bashrc`):
     ```bash
     echo 'export GZ_SIM_SYSTEM_PLUGIN_PATH=$HOME/ardupilot_gazebo/build:$GZ_SIM_SYSTEM_PLUGIN_PATH' >> ~/.bashrc
     echo 'export GZ_SIM_RESOURCE_PATH=$HOME/ardupilot_gazebo/models:$HOME/ardupilot_gazebo/worlds:$GZ_SIM_RESOURCE_PATH' >> ~/.bashrc
     source ~/.bashrc
     ```

7. **Install MAVROS (ROS 2)**:
   ```bash
   sudo apt install -y python3-colcon-common-extensions python3-rosdep git
   mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
   git clone https://github.com/mavlink/mavros.git
   cd ~/ros2_ws
   rosdep update
   rosdep install --from-paths src --ignore-src -r -y
   colcon build --symlink-install
   source ~/ros2_ws/install/setup.bash
   echo 'source ~/ros2_ws/install/setup.bash' >> ~/.bashrc
   ```
   - Verify MAVROS installation:
     ```bash
     ros2 pkg list | grep mavros
     ```

8. **Install QGroundControl**:
   - Download the AppImage from the official website: [QGroundControl Downloads](http://qgroundcontrol.com/).
   - Make the file executable and run it:
     ```bash
     chmod +x ./QGroundControl.AppImage
     ./QGroundControl.AppImage
     ```

---

## Step 1: Launch Gazebo Harmonic with a Drone World

1. Open a terminal and launch Gazebo with the ArduPilot Iris drone world:
   ```bash
   source ~/.bashrc
   gz sim -v4 ~/ardupilot_gazebo/worlds/iris_runway.sdf
   ```
   - This opens a 3D Gazebo environment with an Iris quadcopter on a runway.

---

## Step 2: Start ArduPilot SITL

Open a **new terminal** and run:

```bash
cd ~/ardupilot/ArduCopter
../Tools/autotest/sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON --console --map
```
- `--model JSON` tells SITL to use the Gazebo Harmonic interface.
- The SITL console and map will open automatically.
- ArduPilot will connect to Gazebo via UDP on port `9002`.

---

## Step 3: Connect QGroundControl to SITL

1. Open QGroundControl (`./QGroundControl.AppImage`).
2. QGroundControl will **automatically detect** the SITL via MAVLink on UDP port `14550`.
3. If not detected automatically, add manually:
   - Go to **Application Settings** > **Comm Links**.
   - Add a new **UDP** connection:
     - **Port**: `14550`
   - Save and connect.
4. You should now see the drone on the QGroundControl map.

---

## Step 4: Launch MAVROS (ROS 2 Bridge)

Open a **new terminal** and run:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch mavros apm.launch fcu_url:=udp://:14550@127.0.0.1:14555
```

- Verify the connection by checking active topics:
  ```bash
  ros2 topic list | grep mavros
  ```
- Key topics to confirm:
  - `/mavros/state`
  - `/mavros/local_position/pose`
  - `/mavros/imu/data`

---

## Step 5: Arm and Fly the Drone

### Using QGroundControl:
1. Go to the **Fly** tab.
2. Click **Arm** to arm the drone.
3. Click **Takeoff** and set the altitude.
4. Watch the drone take off in both **Gazebo** (3D view) and **QGroundControl** (map view).

### Using MAVProxy (terminal):
Open a new terminal and run:
```bash
mavproxy.py --master=udp:127.0.0.1:14550
```
Then type commands:
```
mode GUIDED
arm throttle
takeoff 10
```

### Using ROS 2 / MAVROS:
```bash
# Set mode to GUIDED
ros2 service call /mavros/set_mode mavros_msgs/srv/SetMode "{base_mode: 0, custom_mode: 'GUIDED'}"

# Arm the drone
ros2 service call /mavros/cmd/arming mavros_msgs/srv/CommandBool "{value: true}"

# Takeoff to 10 meters
ros2 service call /mavros/cmd/takeoff mavros_msgs/srv/CommandTOL "{altitude: 10.0}"
```

---

## Step 6: Mission Planning

1. In QGroundControl, go to the **Plan** tab.
2. Add waypoints by clicking on the map.
3. Set altitude and actions for each waypoint.
4. Click **Upload** to send the mission to the drone.
5. In the **Fly** tab, click **Start Mission**.
6. Observe the drone following waypoints in both Gazebo and QGroundControl.

---

## Step 7: Inject Commands via Python Script

You can control the simulated drone programmatically using **pymavlink** — no ROS needed.

### Install pymavlink:
```bash
pip3 install pymavlink
```

### Run the Python script:
```bash
python3 ~/Desktop/DronePRJ/ICMTC-DRONE-/ardupilot_drone_control.py
```

> The script is located at `ICMTC-DRONE-/ardupilot_drone_control.py`.
> Make sure ArduPilot SITL is already running before executing the script.

---

## Summary: Terminal Order

Open terminals in this order:

| Terminal | Command |
|---|---|
| 1 | `gz sim -v4 ~/ardupilot_gazebo/worlds/iris_runway.sdf` |
| 2 | `cd ~/ardupilot/ArduCopter && ../Tools/autotest/sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON --console --map` |
| 3 | `ros2 launch mavros apm.launch fcu_url:=udp://:14550@127.0.0.1:14555` |
| 4 | `./QGroundControl.AppImage` |
| 5 (optional) | `python3 ~/ardupilot_drone_control.py` |

---

## Additional Notes

- Ensure all software is up-to-date.
- For advanced configurations, refer to:
  - [ArduPilot Documentation](https://ardupilot.org/)
  - [QGroundControl User Guide](https://docs.qgroundcontrol.com/)
  - [ArduPilot Gazebo Plugin](https://github.com/ArduPilot/ardupilot_gazebo)
  - [MAVROS GitHub](https://github.com/mavlink/mavros)
  - [pymavlink Docs](https://www.ardusub.com/developers/pymavlink.html)
- Always test in simulation before deploying to a real drone.
- **Gazebo Harmonic** uses the `gz sim` command, NOT the old `gazebo` command.

---

## ⚠️ File Location Warning

**Do NOT move these directories** after installation — it will break the software:

| Directory | Why it must stay |
|---|---|
| `~/ardupilot/` | SITL uses hardcoded relative paths internally |
| `~/ardupilot_gazebo/` | Plugin `.so` files path is saved in `~/.bashrc` as `$GZ_SIM_SYSTEM_PLUGIN_PATH` |
| `~/ros2_ws/` | ROS 2 workspace uses absolute paths baked in at build time |
| `/opt/ros/humble/` | System ROS 2 install — never move this |

If you want to reorganize your home folder, you **can** move them **only if** you:
1. Rebuild `ardupilot_gazebo` from the new location.
2. Rebuild `ros2_ws` (`colcon build`) from the new location.
3. Update `~/.bashrc` paths to match the new locations.
4. Re-source `~/.bashrc`.
