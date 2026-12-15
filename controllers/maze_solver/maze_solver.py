import math
from weakref import ref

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

# Main loop:
# - perform simulation steps until Webots is stopping the controller

def turn(direction="right"):
    # Turn with default (90°-Degrees clockwise)
    right_speed = ref_speed
    left_speed = ref_speed

    if direction == "right":
        right_speed = 0
    if direction == "left":
        left_speed = 0

    motor_left.setVelocity(left_speed)
    motor_right.setVelocity(right_speed)

while robot.step(timestep) != -1:
    # Read distance and IMU sensors
    psi = imu.getRollPitchYaw()[2]
    dist = distance.getValue()
    distFront = distance2.getValue()

    print("distRight: " + str(dist))
    print("distFront: " + str(distFront))

    if not turning:    
        # case 1 distance front < dist_ref and distance right < dist_ref (means wall ahead and wall on the right hand side => turn left by 90°)
        if(distFront < dist_ref + dist_threshold and dist < dist_ref):
            print("left")
            turn("left")
            turning = True # locks loop out if a required turning was recognized once.
        # case 2 distance right > dist_ref (means no wall on the right hand side => drive dist_ref and then turn right by 90°)
        elif(distFront > dist_ref and dist > dist_ref):
            # drive dist_ref more
            print("right")
            turn("right")
            turning = True
    
        # Send actuator commands as rotational speeds
        motor_left.setVelocity(ref_speed)
        motor_right.setVelocity(ref_speed)
