# Requirements Document: ICMTC 2026 Autonomous UAV System

## Introduction

This document specifies the requirements for an autonomous multirotor UAV system designed for the ICMTC 2026 competition. The system must autonomously navigate waypoints, detect and identify colored flags, deploy and control a ground vehicle, and maintain safety through a Flight Termination System. The system comprises a multirotor UAV with companion computer for vision processing, a deployable ground vehicle, and a Ground Control Station for monitoring and emergency intervention.

## Glossary

- **UAV**: The multirotor unmanned aerial vehicle (quadcopter or hexacopter)
- **Flight_Controller**: Commercial autopilot hardware (Pixhawk/Cube) running ArduPilot or PX4 firmware
- **Companion_Computer**: Onboard computer (Raspberry Pi 4 or Jetson Nano) for vision processing and mission logic
- **GCS**: Ground Control Station - laptop/computer for mission monitoring and control
- **FTS**: Flight Termination System - safety system that forces landing on communication loss
- **Ground_Vehicle**: Deployable wheeled robot controlled remotely after deployment
- **MAVLink**: Micro Air Vehicle Link - communication protocol between flight controller and companion computer
- **Geofence**: Virtual boundary that constrains UAV flight area
- **Waypoint**: GPS coordinate that UAV must navigate to
- **AGL**: Above Ground Level - altitude measurement from ground surface
- **ISM_Band**: Industrial, Scientific and Medical radio band for RC communication
- **Payload_Release**: Mechanism to deploy ground vehicle from UAV
- **Target_Flag**: Specific colored flag that must be identified for payload drop
- **Telemetry**: Real-time flight data transmitted to GCS
- **Mission_Planner**: Software for pre-flight mission configuration and monitoring

## Requirements

### Requirement 1: Autonomous Flight Operations

**User Story:** As a competition operator, I want the UAV to perform autonomous takeoff, landing, and payload dropping, so that critical mission phases are executed precisely without manual control.

#### Acceptance Criteria

1. WHEN autonomous takeoff is commanded, THE Flight_Controller SHALL execute takeoff sequence and climb to specified altitude
2. WHEN takeoff altitude is reached, THE Flight_Controller SHALL transition to position hold mode
3. WHEN autonomous landing is commanded at a waypoint, THE Flight_Controller SHALL descend vertically and land at the current GPS position
4. WHEN landing is detected through ground contact, THE Flight_Controller SHALL disarm motors automatically
5. WHEN autonomous payload drop is commanded, THE UAV SHALL enter stable hover mode with vertical velocity less than 0.5 m/s
6. WHEN in stable hover for payload drop, THE Payload_Release SHALL activate and deploy the ground vehicle
7. THE Flight_Controller SHALL provide position hold capability to maintain GPS position during manual flight

### Requirement 2: Geofence and Obstacle Avoidance

**User Story:** As a safety officer, I want the UAV to stay within boundaries and avoid obstacles, so that it operates safely within the competition area.

#### Acceptance Criteria

1. WHEN the geofence boundary is configured, THE Flight_Controller SHALL prevent the UAV from crossing the boundary
2. IF the UAV approaches within 10 meters of the geofence boundary, THEN THE Flight_Controller SHALL initiate return-to-home or loiter
3. WHEN cylindrical obstacles are detected, THE Companion_Computer SHALL command avoidance maneuvers
4. THE Flight_Controller SHALL maintain minimum 5 meter clearance from known obstacle positions
5. WHEN obstacle avoidance is active, THE Flight_Controller SHALL resume original path after clearing the obstacle

### Requirement 3: Computer Vision Flag Detection

**User Story:** As a mission operator, I want the UAV to detect and identify colored flags, so that it can locate the target for payload deployment.

#### Acceptance Criteria

1. WHEN flying over the search area, THE Companion_Computer SHALL capture images at minimum 2 Hz rate
2. WHEN processing images, THE Companion_Computer SHALL detect flag-like objects using color segmentation and shape analysis
3. WHEN a flag is detected, THE Companion_Computer SHALL classify its color (red, blue, green, yellow, or other specified colors)
4. WHEN a flag is identified, THE Companion_Computer SHALL record its GPS coordinates with accuracy within 3 meters
5. THE Companion_Computer SHALL detect flags at altitudes between 50-100m AGL
6. WHEN multiple flags are detected, THE Companion_Computer SHALL maintain a list of all detected flags with their colors and positions
7. WHEN the target flag color is specified, THE Companion_Computer SHALL identify which detected flag matches the target

### Requirement 4: Payload Release System

**User Story:** As a mission operator, I want the UAV to deploy the ground vehicle at precise locations, so that the ground vehicle can complete its portion of the mission.

#### Acceptance Criteria

1. WHEN commanded to release payload, THE Payload_Release SHALL activate the release mechanism within 500ms
2. WHEN releasing payload, THE UAV SHALL be in stable hover with vertical velocity less than 0.5 m/s
3. WHEN releasing payload, THE UAV SHALL be at altitude between 2-5 meters AGL
4. THE Payload_Release SHALL confirm successful deployment through sensor feedback
5. WHEN payload is released, THE Companion_Computer SHALL log the release time and GPS coordinates
6. IF payload release fails, THEN THE Companion_Computer SHALL report failure to GCS and retry once

### Requirement 5: Ground Vehicle Control

**User Story:** As a mission operator, I want to control the ground vehicle after deployment, so that it can travel the required distance and complete mission objectives.

#### Acceptance Criteria

1. WHEN the ground vehicle is deployed, THE Ground_Vehicle SHALL establish radio communication with GCS within 5 seconds
2. WHEN control commands are sent from GCS, THE Ground_Vehicle SHALL execute movement commands with latency less than 200ms
3. THE Ground_Vehicle SHALL provide telemetry including position, heading, and battery voltage at 1 Hz rate
4. WHEN commanded to move forward, THE Ground_Vehicle SHALL travel in a straight line with heading deviation less than 10 degrees
5. THE Ground_Vehicle SHALL be controllable for minimum distance of 50 meters from deployment point
6. WHEN battery voltage drops below threshold, THE Ground_Vehicle SHALL report low battery warning to GCS

### Requirement 6: Flight Termination System

**User Story:** As a safety officer, I want automatic flight termination on communication loss, so that the UAV lands safely in case of control link failure.

#### Acceptance Criteria

1. WHEN uplink communication is lost for 5 consecutive seconds, THEN THE FTS SHALL activate and command immediate landing
2. WHEN downlink telemetry is lost for 10 consecutive seconds, THEN THE FTS SHALL activate and command immediate landing
3. WHEN FTS is activated, THE Flight_Controller SHALL execute emergency landing at current position
4. WHEN FTS is activated, THE Flight_Controller SHALL disarm motors upon ground contact detection
5. THE FTS SHALL monitor communication status continuously at minimum 10 Hz rate
6. WHEN communication is restored after FTS activation, THE FTS SHALL NOT automatically resume mission
7. THE FTS SHALL log all activation events with timestamp and trigger reason

### Requirement 7: Telemetry and Ground Control Station

**User Story:** As a mission operator, I want real-time telemetry and mission monitoring, so that I can track UAV status and intervene if necessary.

#### Acceptance Criteria

1. WHEN the UAV is powered on, THE Flight_Controller SHALL transmit telemetry to GCS at minimum 4 Hz rate
2. THE Telemetry SHALL include GPS position, altitude, heading, groundspeed, battery voltage, and flight mode
3. WHEN the Companion_Computer detects flags, THE Telemetry SHALL include flag detection data with color and position
4. THE GCS SHALL display UAV position on a map with waypoints and geofence boundary
5. WHEN telemetry is received, THE GCS SHALL display all flight parameters in real-time
6. THE GCS SHALL provide alerts when battery voltage drops below 20% capacity
7. THE GCS SHALL allow emergency manual control takeover at any time
8. WHEN mission is active, THE GCS SHALL display mission progress and current waypoint

### Requirement 8: Data Logging

**User Story:** As a competition judge, I want complete flight data logging, so that mission performance can be verified and analyzed.

#### Acceptance Criteria

1. WHEN the UAV is armed, THE Flight_Controller SHALL log all flight data to onboard storage at minimum 10 Hz rate
2. THE Flight_Controller SHALL log GPS position, altitude, attitude, velocities, motor outputs, and battery data
3. WHEN the Companion_Computer processes images, THE Companion_Computer SHALL log all detected flags with timestamps and coordinates
4. WHEN payload is released, THE System SHALL log release event with timestamp, position, and altitude
5. WHEN FTS activates, THE System SHALL log activation event with trigger reason and timestamp
6. THE System SHALL store logs in non-volatile memory that survives power loss
7. THE Logs SHALL be downloadable via USB or wireless connection after flight
8. THE Logs SHALL use standard formats (e.g., ULog for flight controller, CSV or JSON for companion computer)

### Requirement 9: Mission Execution - Mission 1

**User Story:** As a competition operator, I want the UAV to support Mission 1 with autonomous takeoff, landing, and payload deployment, so that critical phases are executed precisely while I manually pilot between waypoints.

#### Acceptance Criteria

1. WHEN Mission 1 is started, THE UAV SHALL execute autonomous takeoff to specified altitude
2. WHEN takeoff is complete, THE Operator SHALL manually pilot the UAV to waypoints WP1, WP2, WP3, WP4 in sequence
3. WHEN WP4 is reached, THE Operator SHALL manually pilot to WP5 and command autonomous landing
4. WHEN autonomous landing completes at WP5, THE UAV SHALL deploy the ground vehicle automatically
5. WHEN ground vehicle is deployed, THE Ground_Vehicle SHALL travel 50 meters from deployment point under GCS control
6. WHEN ground vehicle task is complete, THE UAV SHALL execute autonomous takeoff from WP5
7. WHEN airborne after ground vehicle task, THE Operator SHALL manually pilot another lap through WP1, WP2, WP3, WP4
8. WHEN second lap is complete, THE Operator SHALL manually pilot to home position and command autonomous landing
9. THE Mission SHALL be completed within 10 minutes from initial takeoff

### Requirement 10: Mission Execution - Mission 2

**User Story:** As a competition operator, I want the UAV to support Mission 2 with autonomous takeoff, landing, and payload deployment, so that I can manually pilot the search pattern while the system handles flag detection and precise payload drop.

#### Acceptance Criteria

1. WHEN Mission 2 is started, THE UAV SHALL execute autonomous takeoff to specified altitude
2. WHEN airborne, THE Operator SHALL manually pilot the UAV through the search area
3. WHEN flying over search area, THE Companion_Computer SHALL continuously detect and identify flags
4. WHEN 4 flags are detected, THE Companion_Computer SHALL determine which flag matches the target color and display to operator
5. WHEN operator positions UAV above target flag, THE Operator SHALL command autonomous payload drop
6. WHEN autonomous payload drop is commanded, THE UAV SHALL stabilize and release payload automatically
7. WHEN payload is released, THE Ground_Vehicle SHALL travel maximum distance possible under GCS control
8. WHEN ground vehicle task is complete or time limit approaches, THE Operator SHALL manually pilot UAV to home position and command autonomous landing
9. THE Mission SHALL be completed within 10 minutes from initial takeoff

### Requirement 11: System Integration and Communication

**User Story:** As a system architect, I want reliable communication between all system components, so that the integrated system operates cohesively.

#### Acceptance Criteria

1. WHEN the system is powered on, THE Companion_Computer SHALL establish MAVLink communication with Flight_Controller within 3 seconds
2. WHEN Companion_Computer sends navigation commands, THE Flight_Controller SHALL acknowledge and execute commands within 100ms
3. THE Companion_Computer SHALL send heartbeat messages to Flight_Controller at 1 Hz rate
4. WHEN the UAV is airborne, THE Radio_Link SHALL maintain communication between UAV and GCS with packet loss less than 5%
5. THE Radio_Link SHALL operate on ISM band frequencies with spread spectrum modulation
6. THE Radio_Link SHALL provide minimum 1 km range in open field conditions
7. WHEN Ground_Vehicle is deployed, THE Ground_Vehicle SHALL use separate radio channel from UAV control link
8. THE System SHALL handle communication timeouts gracefully without crashes or undefined behavior

### Requirement 12: Physical and Performance Constraints

**User Story:** As a competition participant, I want the UAV to meet all physical and performance requirements, so that it is eligible for competition.

#### Acceptance Criteria

1. THE UAV SHALL have maximum takeoff weight of 10 kg including all payloads and batteries
2. THE UAV SHALL use electric motors exclusively for propulsion
3. THE UAV SHALL achieve minimum 10 minutes flight time with full payload
4. THE UAV SHALL operate in wind conditions up to 15 km/h (4 m/s)
5. THE UAV SHALL carry the ground vehicle payload weighing up to 1 kg
6. THE Flight_Controller SHALL be a commercial unit (Pixhawk, Cube, or equivalent)
7. THE Radio_Link SHALL comply with ISM band regulations for the competition location
8. THE UAV SHALL fit within transport dimensions of 1m x 1m x 0.5m when disassembled

### Requirement 13: Safety and Emergency Procedures

**User Story:** As a safety officer, I want comprehensive safety features and emergency procedures, so that the system operates safely in all conditions.

#### Acceptance Criteria

1. WHEN battery voltage drops below critical threshold (20%), THEN THE Flight_Controller SHALL initiate return-to-home
2. WHEN GPS signal is lost for more than 10 seconds, THEN THE Flight_Controller SHALL enter position hold mode using other sensors
3. IF GPS signal is not recovered within 30 seconds, THEN THE Flight_Controller SHALL initiate emergency landing
4. WHEN manual control takeover is commanded from GCS, THE Flight_Controller SHALL switch to manual mode within 500ms
5. THE UAV SHALL have visible LED indicators showing flight mode and system status
6. WHEN critical errors occur, THE Flight_Controller SHALL log error codes and trigger appropriate failsafe actions
7. THE System SHALL support pre-flight automated checks of all critical systems
8. WHEN pre-flight checks fail, THE System SHALL prevent arming and display specific failure reasons

### Requirement 14: Development and Testing Infrastructure

**User Story:** As a development team member, I want proper development and testing tools, so that we can develop and validate the system efficiently.

#### Acceptance Criteria

1. THE Development_Environment SHALL support hardware-in-the-loop (HIL) simulation for flight controller testing
2. THE Development_Environment SHALL support software-in-the-loop (SITL) simulation for mission logic testing
3. WHEN running simulations, THE System SHALL execute missions in simulated environment with realistic physics
4. THE Development_Environment SHALL include automated test scripts for component validation
5. THE System SHALL support parameter tuning and configuration through GCS software
6. THE Development_Environment SHALL include computer vision testing with recorded flight footage
7. THE System SHALL support incremental testing of individual components before integration
8. THE Development_Environment SHALL include logging and debugging tools for all software components
