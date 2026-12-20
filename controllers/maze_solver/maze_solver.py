from controller import Robot
import math

robot = Robot()

# Get the time of world
timestep = int(robot.getBasicTimeStep())

# Get motors
motor_left  = robot.getDevice('left wheel motor')
motor_right = robot.getDevice('right wheel motor')
# Set positions to infinity for velocity control
motor_left.setPosition(float('inf'))
motor_right.setPosition(float('inf'))

# Get sensors and enable them
# Distance sensor (right)
distance = robot.getDevice('distance sensor')
distance.enable(timestep)

# Distance sensor (forward)
distance2 = robot.getDevice('distance sensor(1)')
distance2.enable(timestep)

# Distance sensor (left)
distance3 = robot.getDevice('distance sensor(2)')
distance3.enable(timestep)

# IMU sensor
imu = robot.getDevice('inertial unit')
imu.enable(timestep)

# Robot parameters
radius = 0.02
beam   = 0.026 * 2

v = 0.05

# Control tuning
k_y = 2.0
k_psi = 1.2
k_psi_turn = 2.0

const_rad90 = math.pi / 2
robot.step(timestep)

yaw_ref = imu.getRollPitchYaw()[2]

max_vel = 6.28

yaw_tolerance = 0.02

turn = False
delay_right = False
# careful needs to be placed somewhere with left and right wall or set manually
middle_start = (distance.getValue() + distance3.getValue()) / 2.0
dist_threshold = middle_start * 1.5

# print(middle_start)
right_no_forward = None

while robot.step(timestep) != -1:
    # get distance and IMU sensors
    psi = imu.getRollPitchYaw()[2]
    dist_forward = distance2.getValue()
    dist_right = distance.getValue()
    dist_left = distance3.getValue()

    middle_threshold = middle_start + dist_threshold
    forward_closed = dist_forward <= middle_start
    right_open = dist_right > middle_threshold
    left_open = dist_left > middle_threshold

    if(not turn):
        if(forward_closed):
            # print("dist_right: " + str(dist_right))
            # print("dist_left: " + str(dist_left))
            # print("dist_forward: " + str(dist_forward))

            right_no_forward = None

            if right_open:
                yaw_ref -= const_rad90
                # print("Change yaw ref right")
            elif left_open:
                yaw_ref += const_rad90
                # print("Change yaw ref left")
            else:
                yaw_ref += 2*const_rad90
                # print("turn")

            turn = True

        elif(right_open and not delay_right):
            if right_no_forward is None:
                # print("right open")
                right_no_forward = dist_forward

            elif right_no_forward - dist_forward > middle_start:
                # print("now turn")
                yaw_ref -= const_rad90
                turn = True

    if(not right_open and delay_right):
        # print("finished")
        delay_right = False
        right_no_forward = None

    # improved center line holding, since at intersections it always became risky
    right_wall = dist_right < middle_threshold
    left_wall = dist_left < middle_threshold

    if right_wall and left_wall:
        d_y = (dist_right - dist_left) / 2.0
    elif right_wall:
        d_y = dist_right - middle_start
    elif left_wall:
        d_y = middle_start - dist_left
    else:
        d_y = 0.0

    # Angle normalization so it actually acts like a proper rotation (from -pi to pi) else angle error explodes!
    d_psi = (psi - yaw_ref + math.pi) % (2 * math.pi) - math.pi

    if turn:
        if abs(d_psi) > yaw_tolerance:
            w = -k_psi_turn * d_psi

            left_speed = -0.5 * w * beam / radius
            right_speed = 0.5 * w * beam / radius
        else:
            turn = False
            right_no_forward = dist_forward
            delay_right = True

            left_speed = 0.0
            right_speed = 0.0

    else:
        # Controller formulation
        w = -k_y * d_y - k_psi * d_psi

        left_speed = v / radius - 0.5 * w * beam / radius
        right_speed = v / radius + 0.5 * w * beam / radius

    # Send actuator commands as rotational speeds
    # just to be sure clamp velocity xD
    motor_left.setVelocity(min(max(left_speed, -max_vel), max_vel))
    motor_right.setVelocity(min(max(right_speed, -max_vel), max_vel))
