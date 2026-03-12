# ArduPilot with Camera Feed and AI Integration: Autonomous Drone Simulation Guide

## Overview
This guide explains how to simulate a drone using ArduPilot with a live camera feed (using your laptop camera) and integrate AI for decision-making. Additionally, it covers how to make the drone autonomous, navigate waypoints, and perform specific actions like payload delivery.

---

## Prerequisites

1. **Linux System**: Ensure you are running a Linux distribution (e.g., Ubuntu).
2. **Install ArduPilot SITL (Software In The Loop)**:
   - Follow the steps in the previous guide to set up ArduPilot SITL.
3. **Install QGroundControl**:
   - Follow the steps in the previous guide to install QGroundControl.
4. **Install OpenCV for Camera Feed**:
   - Install OpenCV for Python:
     ```bash
     pip install opencv-python
     ```
5. **Install AI Framework (Optional)**:
   - If you plan to use a specific AI model, install the required framework (e.g., TensorFlow, PyTorch):
     ```bash
     pip install tensorflow
     # or
     pip install torch torchvision
     ```
6. **Hardware**:
   - Ensure your laptop has a functional camera.
   - Connect a servo motor to the SITL simulation (via MAVProxy commands).
mavproxy.py --master=udp:127.0.0.1:14550
param set SERVO9_FUNCTION 1
rc 9 1500
---

## Step 1: Start ArduPilot SITL Simulation

1. Navigate to the ArduPilot directory:
   ```bash
   cd ardupilot/ArduCopter
   ```
2. Start SITL with a basic quadcopter model:
   ```bash
   ../Tools/autotest/sim_vehicle.py -v ArduCopter -f quad --console --map
   ```
   - This will launch the SITL console and a map interface.

---

## Step 2: Integrate Camera Feed

1. **Access Laptop Camera**:
   - Create a Python script to capture the camera feed:
     ```python
     import cv2

     # Open the laptop camera
     cap = cv2.VideoCapture(0)

     while True:
         ret, frame = cap.read()
         if not ret:
             break

         # Display the camera feed
         cv2.imshow('Camera Feed', frame)

         # Exit on pressing 'q'
         if cv2.waitKey(1) & 0xFF == ord('q'):
             break

     cap.release()
     cv2.destroyAllWindows()
     ```
2. **Integrate AI Model**:
   - Modify the script to include AI-based decision-making:
     ```python
     import cv2
     import tensorflow as tf  # Example AI framework

     # Load your AI model (replace with your model path)
     model = tf.keras.models.load_model('path_to_your_model.h5')

     cap = cv2.VideoCapture(0)

     while True:
         ret, frame = cap.read()
         if not ret:
             break

         # Preprocess the frame for AI model
         input_frame = cv2.resize(frame, (224, 224))  # Resize to model input size
         input_frame = input_frame / 255.0  # Normalize
         input_frame = input_frame.reshape(1, 224, 224, 3)

         # Make prediction
         prediction = model.predict(input_frame)

         # Example: Open servo if condition met
         if prediction[0][0] > 0.5:  # Replace with your condition
             print("Action: Open Servo")
             # Send MAVProxy command to open servo

         # Display the camera feed
         cv2.imshow('Camera Feed', frame)

         if cv2.waitKey(1) & 0xFF == ord('q'):
             break

     cap.release()
     cv2.destroyAllWindows()
     ```

---

## Step 3: Make the Drone Autonomous

1. **Mission Planning in QGroundControl**:
   - Open QGroundControl and plan a mission with 4 waypoints.
   - Add a waypoint for payload delivery (e.g., "Land" command).
   - Upload the mission to the drone.

2. **Python Script for Autonomous Flight**:
   - Use `dronekit` to control the drone:
     ```python
     from dronekit import connect, VehicleMode, Command
     from pymavlink import mavutil
     import time

     # Connect to the drone
     vehicle = connect('udp:127.0.0.1:14550', wait_ready=True)

     # Arm and take off
     def arm_and_takeoff(altitude):
         print("Arming motors...")
         vehicle.mode = VehicleMode("GUIDED")
         vehicle.armed = True

         while not vehicle.armed:
             print("Waiting for arming...")
             time.sleep(1)

         print("Taking off!")
         vehicle.simple_takeoff(altitude)

         while True:
             print(f"Altitude: {vehicle.location.global_relative_frame.alt}")
             if vehicle.location.global_relative_frame.alt >= altitude * 0.95:
                 print("Reached target altitude")
                 break
             time.sleep(1)

     # Navigate to waypoints
     def navigate_waypoints():
         print("Starting mission...")
         vehicle.mode = VehicleMode("AUTO")

         while True:
             next_wp = vehicle.commands.next
             print(f"Next waypoint: {next_wp}")

             if next_wp == len(vehicle.commands):
                 print("Mission complete")
                 break

             time.sleep(1)

     # Main logic
     arm_and_takeoff(10)  # Take off to 10 meters
     navigate_waypoints()  # Follow waypoints

     print("Landing...")
     vehicle.mode = VehicleMode("LAND")

     # Close vehicle connection
     vehicle.close()
     ```

---

## Step 4: Combine Camera Feed and Autonomous Flight

1. **Integrate Camera Feed with Drone Control**:
   - Combine the camera feed script with the autonomous flight script.
   - Use the AI model to trigger actions (e.g., open servo) during the mission.

2. **Example Integration**:
   - During waypoint navigation, monitor the camera feed and take actions based on AI predictions.

---

## Additional Notes
- Test the setup in SITL before deploying to a real drone.
- Ensure the AI model is optimized for real-time inference.
- Refer to the [ArduPilot Documentation](https://ardupilot.org/) and [DroneKit-Python Guide](https://dronekit-python.readthedocs.io/) for advanced configurations.
from dronekit import connect, VehicleMode, Command
from pymavlink import mavutil
import cv2
import time

# Connect to the drone
vehicle = connect('udp:127.0.0.1:14550', wait_ready=True)

# Arm and take off
def arm_and_takeoff(altitude):
    print("Arming motors...")
    vehicle.mode = VehicleMode("GUIDED")
    vehicle.armed = True

    while not vehicle.armed:
        print("Waiting for arming...")
        time.sleep(1)

    print("Taking off!")
    vehicle.simple_takeoff(altitude)

    while True:
        print(f"Altitude: {vehicle.location.global_relative_frame.alt}")
        if vehicle.location.global_relative_frame.alt >= altitude * 0.95:
            print("Reached target altitude")
            break
        time.sleep(1)

# Navigate waypoints
def navigate_waypoints():
    print("Starting mission...")
    vehicle.mode = VehicleMode("AUTO")

    while True:
        next_wp = vehicle.commands.next  # Get the current waypoint index
        print(f"Next waypoint: {next_wp}")

        # Check if the mission is complete
        if next_wp == len(vehicle.commands):
            print("Mission complete")
            break

        # Monitor camera feed and take action if condition is met
        if monitor_camera_feed():
            print("Condition met! Landing...")
            vehicle.mode = VehicleMode("LAND")
            while vehicle.armed:
                time.sleep(1)
            print("Landed. Performing action...")

            # Open servo
            open_servo(9, 1500)  # Channel 9, PWM 1500

            # Take off again
            arm_and_takeoff(10)  # Take off to 10 meters
            vehicle.mode = VehicleMode("AUTO")  # Resume mission

        time.sleep(1)

# Monitor camera feed
def monitor_camera_feed():
    cap = cv2.VideoCapture(0)  # Open laptop camera
    detected = False

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Display the camera feed
        cv2.imshow('Camera Feed', frame)

        # Example: AI detection logic (replace with your model)
        # For simplicity, we simulate detection with a key press
        if cv2.waitKey(1) & 0xFF == ord('d'):  # Press 'd' to simulate detection
            detected = True
            break

        # Exit on pressing 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return detected

# Open servo
def open_servo(channel, pwm_value):
    print(f"Opening servo on channel {channel} with PWM {pwm_value}")
    vehicle.channels.overrides = {channel: pwm_value}
    time.sleep(2)  # Keep the servo open for 2 seconds
    vehicle.channels.overrides = {}  # Clear overrides

# Main logic
print("Uploading mission...")
# Add your mission upload logic here (e.g., vehicle.commands.upload())

arm_and_takeoff(10)  # Take off to 10 meters
navigate_waypoints()  # Follow waypoints

print("Landing...")
vehicle.mode = VehicleMode("LAND")

# Close vehicle connection
vehicle.close()