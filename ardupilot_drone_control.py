"""
ArduPilot Drone Control Script (pymavlink)
==========================================
This script connects to ArduPilot SITL via MAVLink and sends commands
to arm, take off, fly to waypoints, and land the simulated drone.

Requirements:
    pip3 install pymavlink

Usage:
    1. Start Gazebo:   gz sim -v4 ~/ardupilot_gazebo/worlds/iris_runway.sdf
    2. Start SITL:     cd ~/ardupilot/ArduCopter && ../Tools/autotest/sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON --console --map
    3. Run this script: python3 ardupilot_drone_control.py
"""

import time
import math
from pymavlink import mavutil

# ─────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────
CONNECTION_STRING = "udp:127.0.0.1:14550"   # SITL MAVLink port
TAKEOFF_ALTITUDE  = 10                        # meters
WAYPOINTS = [
    # (latitude, longitude, altitude) -- use real coordinates near your home point
    (-35.363261, 149.165230, 10),
    (-35.363261, 149.166230, 10),
    (-35.364261, 149.166230, 10),
]


# ─────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────

def connect(connection_string):
    """Connect to the vehicle via MAVLink."""
    print(f"[*] Connecting to {connection_string} ...")
    vehicle = mavutil.mavlink_connection(connection_string)
    vehicle.wait_heartbeat()
    print(f"[✓] Connected to system {vehicle.target_system}, component {vehicle.target_component}")
    return vehicle


def set_mode(vehicle, mode_name):
    """Set the flight mode (e.g. GUIDED, STABILIZE, AUTO, LAND, RTL)."""
    mode_id = vehicle.mode_mapping().get(mode_name)
    if mode_id is None:
        raise ValueError(f"Unknown mode: {mode_name}")
    vehicle.mav.set_mode_send(
        vehicle.target_system,
        mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
        mode_id
    )
    print(f"[✓] Mode set to {mode_name}")
    time.sleep(1)


def arm(vehicle):
    """Arm the drone motors."""
    print("[*] Arming motors ...")
    vehicle.mav.command_long_send(
        vehicle.target_system,
        vehicle.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        1, 0, 0, 0, 0, 0, 0  # 1 = arm
    )
    vehicle.motors_armed_wait()
    print("[✓] Motors armed!")


def disarm(vehicle):
    """Disarm the drone motors."""
    print("[*] Disarming motors ...")
    vehicle.mav.command_long_send(
        vehicle.target_system,
        vehicle.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        0, 0, 0, 0, 0, 0, 0  # 0 = disarm
    )
    print("[✓] Motors disarmed.")


def takeoff(vehicle, altitude):
    """Command the drone to take off to a given altitude (meters)."""
    print(f"[*] Taking off to {altitude}m ...")
    vehicle.mav.command_long_send(
        vehicle.target_system,
        vehicle.target_component,
        mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
        0,
        0, 0, 0, 0, 0, 0,
        altitude
    )
    # Wait until the drone reaches target altitude
    while True:
        msg = vehicle.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
        current_alt = msg.relative_alt / 1000.0  # convert mm to m
        print(f"    Altitude: {current_alt:.1f}m", end='\r')
        if current_alt >= altitude * 0.95:
            print(f"\n[✓] Reached {altitude}m altitude!")
            break
        time.sleep(0.5)


def goto_waypoint(vehicle, lat, lon, alt):
    """Fly to a GPS waypoint (lat/lon in decimal degrees, alt in meters)."""
    print(f"[*] Flying to ({lat}, {lon}, {alt}m) ...")
    vehicle.mav.send(
        mavutil.mavlink.MAVLink_set_position_target_global_int_message(
            10,
            vehicle.target_system,
            vehicle.target_component,
            mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
            0b110111111000,      # position only
            int(lat * 1e7),
            int(lon * 1e7),
            alt,
            0, 0, 0,
            0, 0, 0,
            0, 0
        )
    )

    # Wait until drone is within 2 meters of the waypoint
    while True:
        msg = vehicle.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
        current_lat = msg.lat / 1e7
        current_lon = msg.lon / 1e7
        dist = haversine(current_lat, current_lon, lat, lon)
        print(f"    Distance to waypoint: {dist:.1f}m", end='\r')
        if dist < 2.0:
            print(f"\n[✓] Reached waypoint ({lat}, {lon})")
            break
        time.sleep(0.5)


def haversine(lat1, lon1, lat2, lon2):
    """Calculate distance in meters between two GPS coordinates."""
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def land(vehicle):
    """Command the drone to land at the current position."""
    print("[*] Landing ...")
    set_mode(vehicle, "LAND")
    while True:
        msg = vehicle.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
        alt = msg.relative_alt / 1000.0
        print(f"    Altitude: {alt:.1f}m", end='\r')
        if alt < 0.2:
            print("\n[✓] Landed!")
            break
        time.sleep(0.5)


def return_to_launch(vehicle):
    """Command the drone to return to launch point."""
    print("[*] Returning to Launch (RTL) ...")
    set_mode(vehicle, "RTL")


def get_telemetry(vehicle):
    """Print current telemetry data."""
    msg = vehicle.recv_match(type='GLOBAL_POSITION_INT', blocking=True, timeout=3)
    if msg:
        print("[Telemetry]")
        print(f"  Latitude  : {msg.lat / 1e7:.7f}°")
        print(f"  Longitude : {msg.lon / 1e7:.7f}°")
        print(f"  Altitude  : {msg.relative_alt / 1000.0:.1f}m")
        print(f"  Heading   : {msg.hdg / 100.0:.1f}°")


# ─────────────────────────────────────────────────────────────
# MAIN MISSION
# ─────────────────────────────────────────────────────────────

def main():
    # 1. Connect to SITL
    vehicle = connect(CONNECTION_STRING)

    # 2. Print current telemetry
    get_telemetry(vehicle)

    # 3. Set mode to GUIDED
    set_mode(vehicle, "GUIDED")

    # 4. Arm motors
    arm(vehicle)

    # 5. Takeoff
    takeoff(vehicle, TAKEOFF_ALTITUDE)

    # 6. Fly to each waypoint
    for i, (lat, lon, alt) in enumerate(WAYPOINTS):
        print(f"\n--- Waypoint {i+1}/{len(WAYPOINTS)} ---")
        goto_waypoint(vehicle, lat, lon, alt)
        time.sleep(2)  # Hover 2 seconds at each waypoint

    # 7. Return to Launch
    return_to_launch(vehicle)
    time.sleep(10)

    # 8. Disarm
    disarm(vehicle)

    print("\n[✓] Mission complete!")


if __name__ == "__main__":
    main()
