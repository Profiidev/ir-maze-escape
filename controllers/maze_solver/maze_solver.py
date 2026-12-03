from controller import Robot
import math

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


# 3. Distance sensor
distance3 = robot.getDevice('distance sensor(2)')
distance3.enable(timestep)

# 2. IMU sensor
imu = robot.getDevice('inertial unit')
imu.enable(timestep)

# Mechanical parameters
radius = 0.02
beam   = 0.026 * 2

v = 0.05

# YOUR CODE: Control tuning
k_y = 2.0
k_psi = 1.2
k_psi_turn = 2.0

const_rad90 = math.pi / 2
#yaw_ref = -math.pi / 2
robot.step(timestep)

yaw_ref = imu.getRollPitchYaw()[2]

max_vel = 6.28

yaw_tolerance = 0.02

rotation_required = False
# YOUR CODE: Define reference values for distance and yaw-angle
# k_ref_y =
# k_ref_psi =

# Main loop:
# - perform simulation steps until Webots is stopping the controller
#t = 0
#time_rot = 0

turn = False
delay_right = False
#careful needs to be placed somewhere with left and right wall or set manually
middle_start = (distance.getValue() + distance3.getValue()) / 2.0
dist_threshold = middle_start * 1.5

print(middle_start)
right_no_forward = None

while robot.step(timestep) != -1:
    # Read distance and IMU sensors
    psi = imu.getRollPitchYaw()[2]
    dist_forward = distance2.getValue()
    dist_right = distance.getValue()
    dist_left = distance3.getValue()

    middle = (dist_left + dist_right) / 2.0
    #print(middle, dist_left, dist_right)
    # print(psi, dist_forward)

    #if(middle - dist_threshold > middle_start and dist_forward <= middle_start):
    middle_threshold = middle_start + dist_threshold
    forward_closed = dist_forward <= middle_start
    right_open = dist_right > middle_threshold
    left_open = dist_left > middle_threshold
    
    
    if(not turn):
        if(forward_closed):
            print(middle_start, middle, middle+dist_threshold)
            print("dist_right: " + str(dist_right))
            print("dist_left: " + str(dist_left))
            print("dist_forward: " + str(dist_forward))
            
            right_no_forward = None
            
            if right_open:
                yaw_ref -= const_rad90
                print("Change yaw ref right")
            elif left_open:
                yaw_ref += const_rad90
                print("Change yaw ref left")
            else:
                yaw_ref += 2*const_rad90
                print("turn")

            turn = True
            #time_rot = t
            
        elif(right_open and not delay_right):
            if right_no_forward is not None:
                print(right_no_forward - dist_forward, dist_forward)
                
            if right_no_forward is None:
                print("right open")
                right_no_forward = dist_forward

            elif right_no_forward - dist_forward > middle_start:
                print("now turn")
                yaw_ref -= const_rad90
                turn = True

    if(not right_open and delay_right):
        print("finished")
        delay_right = False
        right_no_forward = None
    
    #elif(dist_forward <= middle_start):
    #    yaw_ref -= 2*const_rad90
    #    turn = True

    # else:
        # rotation_required = False
    # elif(t-time_rot > 5):
    #     rotation_required = False
    #     time_rot = 0
    
    # improved center line holding, since at intersections it always became risky
    
    wall_threshold = middle_start + dist_threshold

    right_wall = dist_right < wall_threshold
    left_wall = dist_left < wall_threshold

    if right_wall and left_wall:
        d_y = (dist_right - dist_left) / 2.0

    elif right_wall:
        d_y = dist_right - middle_start

    elif left_wall:
        d_y = middle_start - dist_left
    else:
        d_y = 0.0
        
        
    #if dist_right < dist_left:
    #    d_y = dist_right - middle_start
    #else:
    #    d_y = middle_start - dist_left
        
    #print(d_y, dist_right, dist_left)
    #print(psi, yaw_ref)

    #d_psi = psi - yaw_ref
    # Angle normalization so it actually acts like a proper rotation (from -pi to pi) else angle error explodes!  
    d_psi = (psi - yaw_ref + math.pi) % (2 * math.pi) - math.pi
    # Controller formulation 
    #w = -k_y * d_y - k_psi * d_psi


    left_speed = 0
    right_speed = 0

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
        w = -k_y * d_y - k_psi * d_psi

        left_speed = v / radius - 0.5 * w * beam / radius
        right_speed = v / radius + 0.5 * w * beam / radius
  
    # Send actuator commands as rotational speeds
    #motor_left.setVelocity(left_speed)
    # just to be sure clamp velocity xD
    motor_left.setVelocity(min(max(left_speed, -max_vel), max_vel))
    #motor_right.setVelocity(right_speed)
    motor_right.setVelocity(min(max(right_speed, -max_vel), max_vel))
    #t+=1
    
