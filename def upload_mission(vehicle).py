def upload_mission(vehicle):
    cmds = vehicle.commands
    cmds.clear()  # Clear existing mission

    # Define waypoints
    waypoints = [
        (37.7749, -122.4194, 10),  # Waypoint 1 (lat, lon, alt)
        (37.7750, -122.4195, 10),  # Waypoint 2
        (37.7751, -122.4196, 10),  # Waypoint 3
        (37.7752, -122.4197, 10),  # Waypoint 4
    ]

    # Add waypoints to mission
    for wp in waypoints:
        lat, lon, alt = wp
        cmds.add(Command(
            0, 0, 0, mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT,
            mavutil.mavlink.MAV_CMD_NAV_WAYPOINT,
            0, 0, 0, 0, 0, 0,
            lat, lon, alt
        ))

    # Add a LAND command
    cmds.add(Command(
        0, 0, 0, mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT,
        mavutil.mavlink.MAV_CMD_NAV_LAND,
        0, 0, 0, 0, 0, 0,
        waypoints[-1][0], waypoints[-1][1], 0
    ))

    # Repeat waypoints
    for wp in waypoints:
        lat, lon, alt = wp
        cmds.add(Command(
            0, 0, 0, mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT,
            mavutil.mavlink.MAV_CMD_NAV_WAYPOINT,
            0, 0, 0, 0, 0, 0,
            lat, lon, alt
        ))

    cmds.upload()  # Upload mission to vehicle
    print("Mission uploaded!")
