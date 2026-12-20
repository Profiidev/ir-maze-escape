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
# 1. Distance sensor (right)
distance = robot.getDevice('distance sensor')
distance.enable(timestep)

# 2. Distance sensor (front)
distance2 = robot.getDevice('distance sensor(1)')
distance2.enable(timestep)

left_enc = robot.getDevice('left wheel sensor')
left_enc.enable(timestep)

# 3. IMU sensor
imu = robot.getDevice('inertial unit')
imu.enable(timestep)

# Mechanical parameters (e-puck)
radius = 0.0205
beam   = 0.026 * 2
max_wheel_speed = 6.28

dist_ref = 0.1
dist_threshold = 0.15
ref_speed = 5                  # wheel speed in rad/s
v = ref_speed * radius         # forward speed in m/s

# Wall following gains
# Linearized: e_y'' + k_psi * e_y' + v * k_y * e_y = 0
# -> k_psi = 4, k_y = 40 gives critical damping (omega_n = 2 rad/s) at v = 0.1 m/s
k_y   = 40.0
k_psi = 4.0
max_omega = 1.0                # rad/s, keeps wheel speeds below max_wheel_speed
max_e_y = 0.05                 # m, limits reaction to far away walls

const_rad90 = math.pi / 2


def normalize(angle):
    """Maps any angle to [-pi, pi[ (same angle, just the range the IMU returns)."""
    # ((1.57 + 3.14) % 6.28) = 1,57
    # 1,57 - 3.14 = -1.57
    return ((angle + math.pi) % (2 * math.pi)) - math.pi


def snap90(angle):
    """Rounds an angle to the nearest multiple of 90° so turning errors don't add up."""
    # 4,91 / 1,57 = 3,12 -> round -> 3,0 
    # 3,0 * 1,57 = 4,71 -> normalize -> -1,57
    return normalize(round(angle / const_rad90) * const_rad90)


def clamp(value, limit):
    """Limits value to the range [-limit, limit] (keeps the sign, caps the magnitude)."""
    upper_bound = min(value, limit)
    value_in_range = max(upper_bound, -limit)
    return value_in_range


def set_drive(omega):
    """Differential drive kinematics: forward speed v, rotation omega."""
    omega = clamp(omega, max_omega)
    wspd_l = (v - beam / 2 * omega) / radius
    wspd_r = (v + beam / 2 * omega) / radius
    motor_left.setVelocity(clamp(wspd_l, max_wheel_speed))
    motor_right.setVelocity(clamp(wspd_r, max_wheel_speed))


def heading_error():
    return normalize(imu.getRollPitchYaw()[2] - yaw_ref)


# helper functions
def drive(distance):
    """Fährt `distance` Meter geradeaus (hält yaw_ref), blockiert bis die Strecke erreicht ist."""
    start = left_enc.getValue()
    target_angle = distance / radius          # benötigter Raddrehwinkel in rad

    while robot.step(timestep) != -1:
        if abs(left_enc.getValue() - start) >= target_angle:
            break
        # no reliable wall here (corner), so only hold the heading
        set_drive(-k_psi * heading_error())

    motor_left.setVelocity(0)
    motor_right.setVelocity(0)


def turn(direction="right"):
    """Dreht auf der Stelle um 90°, blockiert bis der Winkel erreicht ist.
    Gibt die neue Sollrichtung zurück (als yaw_ref verwenden)."""
    left_speed = ref_speed
    right_speed = ref_speed
    yaw_delta = const_rad90
    if direction == "right":
        right_speed *= -1
        yaw_delta *= -1          # rechts = Uhrzeigersinn = Yaw wird kleiner
    if direction == "left":
        left_speed *= -1

    # Target relative to the current heading reference, rounded to a multiple of 90°
    target_yaw = snap90(yaw_ref + yaw_delta)
    while robot.step(timestep) != -1:
        current_yaw = imu.getRollPitchYaw()[2]
        # shortest signed angle to the target, also across the ±pi jump
        err = normalize(target_yaw - current_yaw)
        if abs(err) < 0.02:
            break
        # proportional abbremsen, Mindesttempo damit er nicht stehen bleibt
        speed = max(min(3.0 * abs(err), ref_speed), 0.3)
        motor_left.setVelocity(math.copysign(speed, left_speed))
        motor_right.setVelocity(math.copysign(speed, right_speed))

    motor_left.setVelocity(0)
    motor_right.setVelocity(0)
    return target_yaw


# Initial heading reference: start orientation rounded to the maze grid
robot.step(timestep)
yaw_ref = snap90(imu.getRollPitchYaw()[2]) # discretisize to a full multiple of 90°

# Main loop:
# - perform simulation steps until Webots is stopping the controller
while robot.step(timestep) != -1:
    # Read distance and IMU sensors
    dist = distance.getValue()
    distFront = distance2.getValue()

    print("distRight: " + str(dist))
    print("distFront: " + str(distFront))
    print(f"yaw ref: {yaw_ref}")

    # case 1: wall ahead and wall on the right hand side => turn left by 90°
    if distFront < dist_ref: # and dist < dist_ref + dist_threshold:
        print("left")
        yaw_ref = turn("left")
    # case 2: no wall on the right hand side => drive dist_ref, turn right by 90°, drive past the corner
    elif dist > dist_ref + dist_threshold:
        print("right")
        drive(dist_ref)
        yaw_ref = turn("right")
        drive(dist_ref + 0.03) # drive to a location where the wall is again
    # case 3: follow the right wall
    else:
        e_y = clamp(dist - dist_ref, max_e_y)
        e_psi = heading_error()
        set_drive(-k_y * e_y - k_psi * e_psi)
