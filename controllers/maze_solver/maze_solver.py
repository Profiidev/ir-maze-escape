"""Escape the maze from sensors only: range rays, wheel encoders, compass and camera.

Drive control from the maze_solver wall follower: heading reference with angle wrap, centre-line holding
between both walls or at the calibrated distance to the one wall present, w = -k_y * d_y - k_psi * d_psi.
Navigation from feat/test-solver: cells on the 0.4 m lattice (numbered relative to the start), each side probed
with three parallel range rays, portal check with the camera.

Improvements over both:
- explores depth first, but backtracks along the shortest known path to the nearest unexplored opening
  instead of retracing its own trail, so the loops of the stronghold shorten the way back;
- drives straight runs without stopping in every cell and brakes only where it will have to turn;
- checks the camera only where a wall is right ahead, with a beacon threshold the robot reaches from the portal room door.
"""

import math
from collections import Counter, deque

from controller import Robot

# Mechanical parameters (e-puck v2)
radius = 0.02  # m, wheel radius (measured in Webots: 0.02006)
beam = 0.052  # m, axle length
max_vel = 7.536  # rad/s wheel limit

# Maze lattice
CELL = 0.4  # m
OPEN = 0.40  # m: all three rays longer than this = the neighbouring cell is free
WALL = 0.25  # m: a side ray shorter than this sees the corridor wall next to the robot
NARROW = 0.06  # m: both side rays shorter = a gap the robot would wedge in (library aisles are 0.1 m)
FRONT_STOP = 0.12  # m: front ray at a cell centre facing a wall
BEACON_PIXELS = 20  # seen from the portal room door: ~44
SYNC = (0.07, 0.26)  # m: a wall ahead / behind in this range bounds the cell, re-sync to it

# Control tuning
v = 0.14  # m/s cruise speed, leaves wheel headroom for steering
k_y = 6.0
k_psi = 2.5
k_psi_turn = 3.0
yaw_tolerance = 0.015

robot = Robot()
timestep = int(robot.getBasicTimeStep())
compass = robot.getDevice("compass")
camera = robot.getDevice("camera")
encoders = [robot.getDevice(n) for n in ("left wheel sensor", "right wheel sensor")]
motor_left, motor_right = (robot.getDevice(n) for n in ("left wheel motor", "right wheel motor"))
rays = {(k, j): robot.getDevice(f"d{k}_{j}") for k in range(4) for j in range(3)}
for dev in [compass, *encoders, *rays.values()]:
    dev.enable(timestep)
for m in (motor_left, motor_right):
    m.setPosition(float("inf"))
    m.setVelocity(0)  # velocity control starts at full speed otherwise

DX = [(1, 0), (0, 1), (-1, 0), (0, -1)]  # 0=E, 1=N, 2=W, 3=S


def tick():
    if robot.step(timestep) == -1:
        raise SystemExit


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def heading():
    c = compass.getValues()
    return math.atan2(c[0], c[1])


def drive(speed, w):
    left = speed / radius - 0.5 * w * beam / radius
    right = speed / radius + 0.5 * w * beam / radius
    motor_left.setVelocity(min(max(left, -max_vel), max_vel))
    motor_right.setVelocity(min(max(right, -max_vel), max_vel))


def odometer():
    return sum(e.getValue() for e in encoders) * radius / 2


def ray(d, h, j=None):
    """Range in absolute direction d while facing h; min over the three rays unless j given."""
    k = (d - h) % 4
    return rays[k, j].getValue() if j is not None else min(rays[k, i].getValue() for i in range(3))


def step(c, d):
    return c[0] + DX[d][0], c[1] + DX[d][1]


def turn_to(h):
    while abs(d_psi := wrap(heading() - h * math.pi / 2)) > yaw_tolerance:
        w = -k_psi_turn * d_psi
        drive(0, math.copysign(min(max(abs(w), 0.5), 5.0), w))
        tick()
    drive(0, 0)


middle = 0.12  # m, half corridor seen by a side ray; recalibrated wherever both walls are in range


def steer(h):
    """Angular rate that holds heading h and the centre line (or the calibrated distance to the one wall)."""
    global middle
    left, right = ray((h + 1) % 4, h, 0), ray((h + 3) % 4, h, 0)
    if left < WALL and right < WALL:
        middle += 0.05 * ((left + right) / 2 - middle)
        d_y = (right - left) / 2
    elif right < WALL:
        d_y = right - middle
    elif left < WALL:
        d_y = middle - left
    else:
        d_y = 0.0
    return -k_y * d_y - k_psi * wrap(heading() - h * math.pi / 2)


def advance(h, ref, stop_ahead):
    """Drive from the cell centre at odometer reading ref to the next centre along h.
    stop_ahead(free) tells whether the robot will stop there, free = room beyond that centre; then it brakes.
    Returns True on arrival, else (after backing out) "narrow" for a gap too tight to pass or False when blocked."""
    t0 = robot.getTime()
    while (left := ref + CELL - odometer()) > 0:
        front = ray(h, h)
        narrow = ray((h + 1) % 4, h, 0) < NARROW and ray((h + 3) % 4, h, 0) < NARROW
        if narrow or front < 0.065 or robot.getTime() - t0 > 4 * CELL / v + 4:
            while odometer() > ref:
                drive(-v / 2, steer(h))
                tick()
            drive(0, 0)
            return "narrow" if narrow else False
        speed = v * min(1, 0.3 + left * 8) if stop_ahead(front - left) else v
        drive(speed, steer(h))
        tick()
    return True


def sees_portal(h):
    if ray(h, h, 0) > 0.30:
        return False
    camera.enable(timestep)  # on only for this one frame: an enabled camera re-renders the whole scene every step
    tick()
    img = camera.getImage()
    camera.disable()
    # BGRA; the lit beacon shows as about rgb(88, 211, 157)
    n = sum(1 for i in range(0, len(img), 4) if img[i + 1] > 150 and img[i + 1] - img[i + 2] > 80 and img[i + 1] - img[i] > 30)
    return n >= BEACON_PIXELS


for _ in range(10):  # let the sensors settle
    tick()
pos, h = (0, 0), round(heading() / (math.pi / 2)) % 4
visited = {pos}
open_sides = {}  # cell -> set of directions sensed free
fails = Counter()  # (cell, dir) -> failed moves
blocked = set()  # (cell, dir) given up on after 3 failed moves
ref = odometer()  # odometer reading at the current cell centre


def frontier(c):
    """Unexplored openings of cell c, straight ahead first, then left, right."""
    return [d for d in (h, (h + 1) % 4, (h + 3) % 4, (h + 2) % 4)
            if d in open_sides.get(c, ()) and (c, d) not in blocked and step(c, d) not in visited]


def route(c):
    """Shortest known path from c to the nearest cell with an unexplored opening, as directions."""
    prev: dict = {c: None}
    todo = deque([c])
    while todo:
        a = todo.popleft()
        if a != c and frontier(a):
            path = []
            while prev[a]:
                a, d = prev[a]
                path.append(d)
            return path[::-1]
        for d in open_sides.get(a, ()):
            b = step(a, d)
            if b in visited and b not in prev and (a, d) not in blocked:
                prev[b] = (a, d)
                todo.append(b)
    return None


plan = []
while True:
    if SYNC[0] < (f := ray(h, h, 0)) < SYNC[1]:  # wall ahead: re-sync along the corridor before probing the sides
        drive(0, 0)
        start = odometer()
        while abs(err := f - FRONT_STOP) > 0.005 and abs(odometer() - start) < 0.15:
            drive(math.copysign(max(0.02, min(v, 2 * abs(err))), err), 0)
            tick()
            f = ray(h, h, 0)
        drive(0, 0)
        ref = odometer()
    open_sides.setdefault(pos, set()).update(d for d in range(4) if ray(d, h) > OPEN)
    if sees_portal(h):
        while ray(h, h, 0) > 0.07:
            drive(v, 0)
            tick()
        drive(0, 0)
        print(f"reached the portal after exploring {len(visited)} cells in {robot.getTime():.0f} s")
        break
    if free := frontier(pos):
        plan, d = [], free[0]
    else:
        plan = plan or route(pos) or []
        if not plan:
            drive(0, 0)
            print(f"no way to the portal, explored {len(visited)} cells")
            break
        d = plan.pop(0)
    if d != h:
        drive(0, 0)
        turn_to(d)
        h, ref = d, odometer()
        if SYNC[0] < (b := ray((h + 2) % 4, h, 0)) < SYNC[1]:  # wall behind: the robot is b - FRONT_STOP past the centre
            ref -= b - FRONT_STOP
    nxt = step(pos, h)
    # stop at the next centre: no room beyond it, it leads into an explored cell, or the plan turns there
    stop_ahead = (lambda free: plan[0] != h) if plan else (lambda free: free < OPEN or step(nxt, h) in visited)
    if (moved := advance(h, ref, stop_ahead)) is True:
        open_sides[pos].add(h)
        open_sides.setdefault(nxt, set()).add((h + 2) % 4)
        pos, ref = nxt, ref + CELL
        if pos not in visited and len(visited) % 100 == 99:
            print(f"explored {len(visited) + 1} cells in {robot.getTime():.0f} s")
        visited.add(pos)
    else:
        fails[pos, h] += 3 if moved == "narrow" else 1
        if fails[pos, h] >= 3:
            blocked.add((pos, h))
        plan, ref = [], odometer()
