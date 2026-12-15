import math

from controller import Robot

# Create the Robot instance.
robot = Robot()

# Get the time step of the current world.
timestep = int(robot.getBasicTimeStep())

# Get joint motors
motor_left  = robot.getDevice('left wheel motor')
motor_right = robot.getDevice('right wheel motor')
# Set positions to infinity for velocity control
motor_left.setPosition(float('inf'))
motor_right.setPosition(float('inf'))

# Get sensors and enable readings
# 1. Distance sensor
distance = robot.getDevice('distance sensor')
distance.enable(timestep)

# 2. Distance sensor
distance2 = robot.getDevice('distance sensor(1)')
distance2.enable(timestep)

left_enc = robot.getDevice('left wheel sensor')
left_enc.enable(timestep)

# 2. IMU sensor
imu = robot.getDevice('inertial unit')
imu.enable(timestep)

# Mechanical parameters
radius = 0.02
beam   = 0.026 * 2

dist_ref = 0.1
v = 0.05

k_y   = 0.1
k_psi = 0.1

const_rad90 = 1.567
yaw_ref = -1.567

dist_threshold = 0.15
ref_speed = 5
turning = False

# helper function
def drive(distance, speed=ref_speed):
    """Fährt `distance` Meter geradeaus, blockiert bis die Strecke erreicht ist."""
    start = left_enc.getValue()
    target_angle = distance / radius          # benötigter Raddrehwinkel in rad

    while robot.step(timestep) != -1:
        if abs(left_enc.getValue() - start) >= target_angle:
            break
        motor_left.setVelocity(speed)
        motor_right.setVelocity(speed)

    motor_left.setVelocity(0)
    motor_right.setVelocity(0)

# Main loop:
# - perform simulation steps until Webots is stopping the controller

def turn(direction="right"):
    global turning
    # Turn with default (90°-Degrees clockwise)

    left_speed = ref_speed
    right_speed = ref_speed
    yaw_delta = const_rad90
    if direction == "right":
        # i know its redundant but for explicity I set it to 1
        right_speed *= -1
        yaw_delta *= -1          # rechts = Uhrzeigersinn = Yaw wird kleiner
    if direction == "left":
        left_speed *= -1
    
    old_yaw = imu.getRollPitchYaw()[2]
    target_yaw = math.atan2(math.sin(old_yaw + yaw_delta), math.cos(old_yaw + yaw_delta)) # braucht noch erklärung bitte
    while(robot.step(timestep) != -1):
        current_yaw = imu.getRollPitchYaw()[2]
        err = math.atan2(math.sin(target_yaw - current_yaw), math.cos(target_yaw - current_yaw))
        if abs(err) < 0.02:
            break
        # proportional abbremsen, Mindesttempo damit er nicht stehen bleibt
        speed = max(min(3.0 * abs(err), ref_speed), 0.3)
        motor_left.setVelocity(math.copysign(speed, left_speed))
        motor_right.setVelocity(math.copysign(speed, right_speed))

    motor_left.setVelocity(0)
    motor_right.setVelocity(0)
    # turning = False # nicht zwingend notwendig


while robot.step(timestep) != -1:
    # Read distance and IMU sensors
    dist = distance.getValue()
    distFront = distance2.getValue()
    yaw = imu.getRollPitchYaw()[2]

    print("distRight: " + str(dist))
    print("distFront: " + str(distFront))
    print(f"yaw rate: {yaw}")

    if not turning:    
        # case 1 distance front < dist_ref and distance right < dist_ref (means wall ahead and wall on the right hand side => turn left by 90°)
        if(distFront < dist_ref and dist < dist_ref + dist_threshold):
            print("left")
            # turning = True # locks loop out if a required turning was recognized once. # nicht zwingend notwendig
            turn("left")
        # case 2 distance right > dist_ref (means no wall on the right hand side => drive dist_ref and then turn right by 90°)
        elif(dist > dist_ref + dist_threshold):
            # drive dist_ref more
            print("right")
            drive(dist_ref)
            # turning = True # nicht zwingend notwendig
            turn("right")
            drive(dist_ref + 0.1)
    
        # Send actuator commands as rotational speeds
        motor_left.setVelocity(ref_speed)
        motor_right.setVelocity(ref_speed)
