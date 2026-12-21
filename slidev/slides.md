---
theme: default
title: Escape a Maze
colorSchema: dark
fonts:
  provider: none
  sans: Segoe UI, Helvetica Neue, Arial
  mono: JetBrains Mono, Fira Code, Consolas, Menlo
drawings:
  persist: false
transition: view-transition
magicMoveDuration: 700
duration: 25min
layout: full
class: title-slide
---

<div class="grid grid-cols-[1fr_1fr] gap-10 h-full items-center">
<div>

# Escape a Maze

<p class="text-lg">An e-puck that follows walls, turns at corners and finds the exit in Webots</p>

<p class="muted small !mt-16">Introduction to Robotics · Project 1 · Group presentation</p>

</div>
<div class="grid gap-3">
<img src="/maze.jpg" class="shot vt-maze h-54" alt="maze.wbt in Webots">
<img src="/stronghold.jpg" class="shot vt-stronghold h-54" alt="stronghold.wbt in Webots">
</div>
</div>

<!--
SPEAKER 1 · Part 1 · ~20 s

Welcome. Our project is Project 1, "Escape a Maze": an e-puck in Webots has to get out of a maze by following a wall, using only distance sensors and an orientation sensor, no GPS.
-->

---

<div class="kicker">OVERVIEW</div>

# Two parts: wall following, then a harder maze

<div class="grid grid-cols-2 gap-6 mt-10 roomy">
<div v-click class="card">

<h3 class="green">Part 1 · Wall following</h3>

- The task, the Webots world and the e-puck
- Variant 1: right wall at a fixed distance
- Variant 2: centre line, ranges only
- Both variants compared on maze.wbt

<p class="src">Slides 1–8 · about 10 min</p>

</div>
<div v-click class="card">

<h3 class="teal">Part 2 · Stronghold maze</h3>

- A generated stronghold maze with loops
- Sensors and the mapping solver
- Results across seeds, challenges, learnings
- Live demo in Webots

<p class="src">Slides 9–15 · about 15 min</p>

</div>
</div>

<!--
SPEAKER 1 · Part 1 · ~20 s

The talk has two parts. Part 1 is the required task: the setup, and two different wall-following controllers that we built and compare on the simple maze. Part 2 goes further: a generated maze with loops, where wall following alone is not enough, a mapping solver, our results across many test runs, and the live demo.
-->

---
clicks: 3
---

<div class="kicker">PART 1 · THE TASK</div>

# Escape by following one wall, without touching it

<div class="grid grid-cols-[1.15fr_1fr_1fr] gap-5">
<div class="card">

### Rules from the brief

- Maze built from Solids in Webots, robot: e-puck
- Distance sensors in several directions
- IMU for the robot's own yaw angle
- No absolute positioning: no GPS
- Goal: reach the exit without bumping into a wall

</div>
<div class="card">

### (a) Inside edge

<EdgeDiagram kind="inside" :step="$clicks" class="h-65 mx-auto" />

<p class="small transition-opacity duration-500" :class="$clicks >= 1 ? '' : 'opacity-0'"><b class="amber">wall ahead: always measured</b><br>the front ray always hits a wall: a reliable trigger to turn inward</p>

</div>
<div class="card">

### (b) Outside edge

<EdgeDiagram kind="outside" :step="$clicks" class="h-65 mx-auto" />

<p class="small transition-opacity duration-500" :class="$clicks >= 2 ? '' : 'opacity-0'"><b class="red">how far to drive on?</b><br>side wall gone, way ahead may be open: nothing in front to measure</p>

</div>
</div>

<!--
SPEAKER 1 · Part 1 · ~50 s

The brief: escape the maze by following either the left or the right wall, without bumping into it. Allowed are distance sensors in several directions and an IMU for the yaw angle; absolute positioning like GPS is not allowed.

Following one straight wall is exactly the base behaviour from the lecture, Lateral Distance Tracking (chapter 5). The tricky part is where the wall changes direction (point at the sketches):

(a) inside edge: the way ahead is blocked, the robot has to turn inward.

(b) outside edge: the side wall suddenly ends and the robot has to turn outward around the edge. The catch: unlike the inside edge, nothing guarantees a wall in front. The way ahead may be open or far out of range, so the front sensor cannot tell how far to drive on before turning. Both controllers need a separate answer for that distance.

Both our controllers follow the right wall, the right-hand rule.
-->

---

<div class="kicker">PART 1 · WEBOTS WORLD</div>

# maze.wbt: a 5 × 5 maze from SolidBox walls

<div class="grid grid-cols-[1.7fr_1fr] gap-8 items-center">
<div>
<img src="/maze.jpg" class="shot vt-maze" alt="Webots view of maze.wbt">
<p class="src">Webots view, e-puck in the start cell</p>
</div>
<div class="grid grid-cols-[auto_1fr] gap-x-5 gap-y-7 items-center">
<div class="num">0.4 m</div><div>cell size, 5 × 5 cells</div>
<div class="num"><CountUp :to="15" /></div><div>SolidBox walls, 2 × 10 cm</div>
<div class="num">3 × 3 m</div><div>Floor</div>
<div class="num">1</div><div>exit: gap in the east wall</div>
</div>
</div>

<!--
SPEAKER 1 · Part 1 · ~30 s

The world maze.wbt: 5 by 5 cells, each 0.4 m wide. The walls are SolidBox nodes, 2 cm thick and 10 cm high, 15 merged segments. Because they are Solids with a bounding object, a collision would really happen in the physics, so "no contact" is something we can measure. Floor 3 by 3 m, the exit is a gap in the outer wall at the bottom right.
-->

---
clicks: 4
---

<div class="kicker">PART 1 · ROBOT</div>

# e-puck with range sensors, IMU and wheel encoders

<div class="grid grid-cols-[1fr_1fr] gap-7">
<div class="card">
<RobotRays :rays="3" :step="$clicks" class="w-full" />
<p class="src text-center">top view, driving direction up</p>
</div>
<div class="grid gap-3">
<div class="card dev" :class="{ now: $clicks === 1 }"><h3 class="teal">DistanceSensor</h3>in the turretSlot: front and right, plus left in Variant 2. Linear lookup table 0–2 m, 1 % noise</div>
<div class="card dev" :class="{ now: $clicks === 2 }"><h3 class="amber">InertialUnit</h3>yaw ψ from <code>getRollPitchYaw()</code>: feedback for heading and turns</div>
<div class="card dev" :class="{ now: $clicks === 3 }"><h3 class="amber">Wheel encoder</h3>left wheel sensor: driven distance = angle · r (Variant 1)</div>
<div class="card dev" :class="{ now: $clicks === 4 }"><h3 class="green">Differential drive</h3>r = 0.02 m, axle b = 0.052 m, velocity mode, wheel limit 6.28 rad/s</div>
</div>
</div>

<!--
SPEAKER 1 · Part 1 · ~50 s

The robot is the e-puck from the exercises. We added sensors in the turretSlot exactly like in Exercise 5: generic DistanceSensors with a linear lookup table 0–2 m, so getValue() is directly in metres with 1 % noise. One looks forward, one to the right (rotated −90°); Variant 2 also uses a left one.

The InertialUnit gives the yaw ψ. Variant 1 additionally reads the left wheel encoder to drive exact distances.

Actuation is the differential drive from chapter 4: the controller computes only v and ω, the kinematics map them to the two wheel speeds. Control runs every simulation step, 32 ms, about 30 Hz.
-->

---
clicks: 3
---

<div class="kicker">PART 1 · ANGLE NORMALISATION</div>

# How we keep angles in range

<div class="grid grid-cols-[1fr_1fr] gap-7">
<div class="card">

### Why wrap the error?

<AngleCircle :step="$clicks" class="h-60 mx-auto" />

<p :class="$clicks >= 1 ? 'red' : 'opacity-0'">raw ψ − ψ_ref = 340°: the robot turns the long way round</p>
<p :class="$clicks >= 2 ? 'teal' : 'opacity-0'">wrapped = −20°: the short way, the error the controller should see</p>

</div>
<div v-click="3" class="card">

### Modulo wrap

<p class="text-2xl teal !my-6 font-mono">(a + π) % (2π) − π</p>

- Range [−π, π)
- Variant 2 heading error and `wrap()` in the stronghold solver
- No trigonometry needed
- Python's modulo differs from Java's: with a positive divisor the result is never negative

</div>
</div>

<!--
SPEAKER 1 · Part 1 · ~1:30

Angle wrapping in detail, because every controller of ours needs it. The IMU gives yaw in −π…π, but our reference ψ_ref keeps growing with every ±90° turn. Subtract them naively and at the ±180° seam the error jumps: ψ = 170° and ψ_ref = −170° give 340°, so the robot spins almost a full circle instead of turning 20° (point at the circle).

We ended up with four variants in the repo:

1. Modulo wrap, (a + π) % 2π − π: Variant 2 and the stronghold solver. Python's % always returns a non-negative result, so this works for any input, also when ψ_ref has grown far past ±π.

2. atan2(sin a, cos a): Variant 1. Same result via the unit circle; the two only differ at exactly ±π.

3. Snapping: Variant 1 rounds every new ψ_ref to the nearest multiple of 90°, so small errors in each turn never add up over the run.

4. Heading index: the stronghold solver stores the direction as an integer 0–3. Turning is h ± 1 mod 4, the angle h·π/2 is only built when the error is computed, and that error again goes through wrap().
-->

---

<div class="kicker">PART 1 · CHALLENGES</div>

# What broke, and what is still open

<div class="grid grid-cols-2 gap-4 fix">
<div class="card"><h3>Angle jump at ±180°</h3><p>error exploded, robot spun</p><p v-click>wrap e_ψ to −π … π</p></div>
<div class="card"><h3>Outside edges</h3><p>turned too early, clipped corners</p><p v-click>drive half a corridor on, latch</p></div>
<div class="card"><h3>Junctions</h3><p>drifted into side passages</p><p v-click>centre line, one-wall fallback</p></div>
<div class="card"><h3>Long corridors</h3><p>far walls out of sensor range</p><p v-click>lookup table extended to 2 m</p></div>
</div>

<div v-click class="card mt-4">
<h3><span class="amber">Still open:</span> Variant 2 uses the front range as its ruler at outside edges</h3>
<p v-click><b class="green">Possible fix:</b> if the front reads ≥ 2 m, measure the half corridor with the wheel encoders instead (as in Variant 1).</p>
</div>

<!--
SPEAKER 1 · Part 1 · ~1:30

Problem in red, fix in green.

Angle jump at ±180°: the "Praxis-Falle" from chapter 5, fixed by wrapping the error; the previous slide shows how.

Outside edges: turning as soon as the right wall disappears clipped the wall corner, so the robot drives half a corridor on first, and a latch stops the same opening from triggering twice.

Junctions: tracking only the right wall drifted into open side passages; the centre line with a one-wall fallback always has a reference.

Long corridors: far walls were out of sensor range, so the lookup table was extended to 2 m.

Still open (bottom card, point at slide 3 (b)): at an outside edge Variant 2 measures the half corridor with the front range. If nothing is ahead within 2 m, the reading stays at 2.0 m and never drops, so the robot drives past the right opening. And right_no_forward keeps that 2.0 m until the front is blocked or the robot turns, so at the next right opening the condition is met at once and it turns too early. Fix we would try: reset the value when the right wall comes back, and fall back to the wheel encoders when the front is out of range.
-->

---

<div class="kicker">PART 1 · COMPARISON ON MAZE.WBT</div>

# Two ways to the exit, both without touching a wall

<table>
<thead><tr><th></th><th>Variant 1</th><th>Variant 2</th></tr></thead>
<tbody>
<tr><td>Sensors</td><td>front, right, IMU, wheel encoder</td><td>front, left, right, IMU</td></tr>
<tr v-click><td>Lateral reference</td><td>fixed 0.10 m to the right wall</td><td>centre line, or half width to one wall</td></tr>
<tr v-click><td>Outside edge</td><td>encoder: 0.10 m on, turn, 0.13 m on</td><td>front range as ruler, then turn</td></tr>
<tr v-click><td>Gains, speed</td><td>k_y = 40, k_ψ = 4 (ζ = 1), 0.10 m/s</td><td>k_y = 2, k_ψ = 1.2, 0.05 m/s</td></tr>
<tr v-click><td>Escape (simulated time)</td><td><b class="green">113 s</b></td><td><b class="green">361 s</b></td></tr>
<tr v-after><td>Wall contacts</td><td><b class="green">0</b></td><td><b class="green">0</b></td></tr>
</tbody>
</table>

<p class="src">Start poses differ (west edge facing south vs. one cell further east facing east), so the times are not a race.</p>

<div v-click class="card mt-4"><b class="amber">Limit of both:</b> in a maze with loops a wall follower can circle an island wall forever. That is where Part 2 starts.</div>

<!--
SPEAKER 2 · Part 1 · ~1:00

Side by side. Variant 1: fewer distance sensors plus the wheel encoder, fixed distance to the right wall, gains by pole placement, twice the speed. Variant 2: three distance sensors, centre line, everything from the ranges.

We measured both headless in Webots with a supervisor that only watches: it counts wall contacts and stops at the exit. Variant 1 escapes after 113 s, Variant 2 after 361 s of simulated time, both with zero wall contacts. The start poses differ, so the times are not a race.

The limit of both: the right-hand rule only works because every wall of this maze is connected to the outer wall. In a maze with loops, a wall follower can circle an island wall forever. That is where Part 2 starts.

→ Hand over to Speaker 3 for Part 2.
-->

---

<div class="kicker">PART 2 · STRONGHOLD MAZE</div>

# A generated stronghold maze with loops and rooms

<div class="grid grid-cols-[240px_1fr] gap-6">
<div>
<img src="/stronghold.jpg" class="shot vt-stronghold" alt="stronghold.wbt in Webots">
<div class="grid grid-cols-[84px_1fr] gap-x-3 gap-y-2.5 items-center mt-4 small">
<div class="num !text-xl"><CountUp :to="30" /> × <CountUp :to="30" /></div><div>cells, 0.4 m pitch, 0.1 m walls</div>
<div class="num !text-xl">≥ <CountUp :to="150" /></div><div>steps shortest path start → portal</div>
<div class="num !text-xl">loops</div><div>island walls: pure wall following can fail</div>
<div class="num !text-xl">rooms</div><div>library, prison, crossing, entrance</div>
</div>
</div>
<div class="big-code">

````md magic-move
```py {all|6}
def moves(c, last):
    out = []
    for d in DIRS:
        n = (c[0] + d[0], c[1] + d[1], c[2])
        if free(n) and can_pass(c, n, d):
            out.append((3 if d == last else 1, n, d))
    return out
```
```py {all|4-9|10-13}
stack, last = [start], None

while stack:
    c = stack[-1]
    opts = moves(c, last)
    if not opts:  # dead end: go back
        stack.pop()
        last = None
        continue
    _, n, d = rng.choices(opts, [o[0] for o in opts])[0]
    passages.add(frozenset((c, n)))
    stack.append(n)
    last = d
```
```py {all|1-6|8-12}
for c in sorted(seen):
    for dx, dy in DIRS[:2]:
        n = (c[0] + dx, c[1] + dy, c[2])
        if (n in seen and frozenset((c, n)) not in passages
                and can_pass(c, n, (dx, dy)) and rng.random() < 0.03):
            passages.add(frozenset((c, n)))

for c in sorted(seen):
    if deg(c) == 1 and c not in room_at and rng.random() < 0.3:
        ns = closed_neighbours(c)
        if ns:
            passages.add(frozenset((c, rng.choice(ns))))
```
````

<Caption class="mt-4" :step="$clicks" :notes="[
  '<b>Possible moves.</b> Every free neighbour cell that respects the room doors.',
  'Going straight on gets <b>weight 3</b>, turning gets 1. This makes corridors instead of zigzag.',
  '<b>Carving.</b> Randomised depth-first search with an explicit stack.',
  'No move left: pop the stack and continue from an earlier cell.',
  'Otherwise pick a weighted random move, open the wall and go there.',
  '<b>Braid.</b> The search alone gives a maze without loops. This step adds them.',
  'Open 3 % of the remaining walls: this creates the <b>loops</b>.',
  'Open 30 % of the corridor dead ends (<code>deg == 1</code>).',
]" />

<p class="src">Seeded generator in src/ir/stronghold.py writes stronghold.wbt · code shortened: ramps and room handling left out</p>

</div>
</div>

<!--
SPEAKER 3 · Part 2 · ~2:30

To test this beyond the brief we built a much harder maze. A seeded Python generator (src/ir/stronghold.py) creates a 30 by 30 cell dungeon on the same 0.4 m grid with 0.1 m walls: corridors plus rooms such as a library with bookshelves, a prison, crossings and an entrance room with stairs. The same seed always gives the same world, so every bug is reproducible.

Two design rules: the shortest path from start to goal is at least 150 steps, and the maze contains loops on purpose. With loops a pure wall follower can end up circling one island forever, so the robot has to remember where it has been.

The layout is built like a real dungeon generator: rooms are placed first, then corridors are carved between them with a randomised depth-first search, then a "braid" step opens extra walls: that creates the loops and removes some dead ends. Each room type is a fixed piece with its own block layout, so a library really has narrow aisles between shelves, which later became one of our hardest test cases.

The generator writes everything as Webots Solids. For simulation speed, walls are merged into few large shapes and colliders, and shadows are off, to keep the simulation fast. The goal is a portal room with a green light beacon the robot has to find. The generator is covered by pytest tests, for example that every seed is deterministic and solvable and that room doors line up.

Why this matters for the course: the brief's maze is a small simply connected maze, where the right-hand rule is guaranteed to work. A maze with loops breaks that guarantee, so the robot needs a map and a plan, i.e. the planning layer on top of the pose control from Part 1.

CODE (click by click)

Start: moves() lists every neighbour cell the generator may carve into, as weight, cell and direction.

[click] Going straight on has weight 3, a turn has weight 1. That gives long corridors.

[click] The depth-first search. The stack holds the way back, the top is the current cell.

[click] No move left means dead end: pop the stack and continue from an earlier cell. Resetting last means no direction is preferred.

[click] Otherwise rng.choices picks one weighted move. Adding the pair to passages opens the wall between both cells.

[click] Depth-first search alone gives a tree: exactly one path between two cells, no loops. Braiding changes that.

[click] 3 % of the remaining walls between open cells are removed: these are the loops.

[click] And 30 % of the corridor dead ends get a second exit.

On the slide closed_neighbours(c) stands for a list comprehension in the real code, and ramps and room cells are left out.
-->

---

<div class="kicker">PART 2 · SENSORS</div>

# More rays, odometry and a camera, still no GPS

<div class="grid grid-cols-[235px_1fr] gap-5">
<div class="card !p-2">
<RobotRays :rays="12" :step="$clicks" class="w-full" />
<p class="src text-center !mt-0">12 rays: 3 parallel per side, 0 to 0.8 m</p>
</div>
<div class="panel">

````md magic-move
```py {all|3-7|9-11}
OPEN = 0.40  # m

def ray(d, h, j=None):
    k = (d - h) % 4
    if j is not None:
        return rays[k, j].getValue()
    return min(rays[k, i].getValue() for i in range(3))

# main loop: store the open sides of this cell
open_sides.setdefault(pos, set()).update(
    d for d in range(4) if ray(d, h) > OPEN)
```
```py {all|2-3|4-7|8-12}
def sees_portal(h):
    if ray(h, h, 0) > 0.30:
        return False
    camera.enable(timestep)
    tick()
    img = camera.getImage()
    camera.disable()
    n = sum(1 for i in range(0, len(img), 4)
            if img[i + 1] > 150
            and img[i + 1] - img[i + 2] > 80
            and img[i + 1] - img[i] > 30)
    return n >= BEACON_PIXELS  # 20
```
````

<Caption :step="$clicks" :notes="[
  '<b>12 rays, one question:</b> which sides of this cell are open?',
  '<code>d</code> is a compass direction, <code>h</code> the heading. <code>(d - h) % 4</code> gives the sensor on the robot. The <b>shortest</b> of three rays counts.',
  'A side is open only if <b>all three</b> rays see further than 0.4 m. One blocked ray closes it.',
  '<b>Portal check</b> with the camera.',
  'Only with a wall right ahead. Otherwise skip the camera.',
  'Camera on for <b>one step</b>, take the image, off again. Always on would slow Webots down.',
  'Count green beacon pixels. The image is <b>BGRA</b>: <code>i</code> blue, <code>i + 1</code> green, <code>i + 2</code> red.',
]" />

</div>
</div>

<div class="grid grid-cols-4 gap-3 mt-4 small">
<div class="card dev !px-3" :class="{ now: $clicks <= 2 }"><b class="teal">12 × DistanceSensor</b><br>3 parallel rays per side, 4 cm apart: a side counts as open only if all three see &gt; 0.4 m</div>
<div class="card dev !px-3"><b class="amber">Wheel encoders</b><br>odometry along the corridor; position on the 0.4 m grid relative to the start</div>
<div class="card dev !px-3"><b class="amber">InertialUnit</b><br>yaw ψ from getRollPitchYaw() for e_ψ and 90° turns, as in Part 1</div>
<div class="card dev !px-3" :class="{ now: $clicks >= 3 }"><b class="green">Camera</b><br>enabled for one frame only at walls ahead: counts green beacon pixels at the portal</div>
</div>

<p class="src">controllers/maze_solver/maze_solver.py · code shortened</p>

<!--
SPEAKER 3 · Part 2 · ~2:30

Same e-puck, richer sensors, still no GPS and no supervisor data in the controller.

12 distance sensors: three parallel rays on each side, 4 cm apart, range 0.8 m. A side counts as open only if all three rays see further than 0.4 m. A simple form of outlier rejection: one ray through a gap or one noisy reading cannot fake a passage.

Wheel encoders give odometry along the corridor, i.e. dead reckoning from chapter 7. The robot only needs its cell on the 0.4 m grid relative to the start.

The InertialUnit gives the yaw ψ, as the brief requires and the same as in Part 1. In Webots it drifts no more than a compass would, even over a run of more than an hour.

Note what is not there: no GPS, no supervisor position. The robot only knows where it is relative to its start, counted in cells.

The camera is the perception layer from chapter 2: expensive, so it runs rarely. It is enabled for a single frame only when a wall is directly ahead, and it counts green beacon pixels with a colour threshold, the same idea as the colour mask in Exercise 6. An always-on camera made Webots render the scene every step and slowed everything down.

→ Hand over to Speaker 4.

CODE (click by click)

Start: one ray per side, as in Part 1. With the next click each ray splits into three.

[click] ray() takes an absolute direction d and the heading h. (d - h) % 4 converts that into the sensor on the robot. Without j it returns the shortest of the three rays.

[click] Because the minimum counts, a side is open only if all three rays are longer than 0.4 m. In the sketch, one ray on the right hits a post, so that side is closed.

[click] The portal check uses the camera.

[click] First condition: a wall is closer than 0.3 m in front. Otherwise no picture is taken.

[click] Switch the camera on, simulate one step, read the image, switch it off.

[click] The image is a flat byte array with 4 bytes per pixel in the order blue, green, red, alpha. We count pixels that are clearly green; 20 are enough.
-->

---

<div class="kicker">PART 2 · SOLVER</div>

# Map the grid, explore depth first, plan the way back

<SolverLoop :active="[0, 1, 2, 3, 3, 4, 4, 4, 5, 5, 5, 5][Math.min($clicks, 11)]" />

<div class="panel mt-3">

````md magic-move
```py {all|2-3|4-5|6-7}
while True:
    open_sides.setdefault(pos, set()).update(
        d for d in range(4) if ray(d, h) > OPEN)
    if sees_portal(h):
        break
    if free := frontier(pos):
        plan, d = [], free[0]
    else:
        plan = plan or route(pos) or []
        d = plan.pop(0)
    if d != h:
        turn_to(d)
        h, ref = d, odometer()
    moved = advance(h, ref, stop_ahead)
```
```py
def frontier(c):
    """Unexplored openings of cell c, straight ahead first, then left, right."""
    return [d for d in (h, (h + 1) % 4, (h + 3) % 4, (h + 2) % 4)
            if d in open_sides.get(c, ())
            and (c, d) not in blocked
            and step(c, d) not in visited]
```
```py {all|3-6,13-17|7-12}
def route(c):
    """Shortest known path from c to the nearest unexplored opening."""
    prev = {c: None}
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
```
```py {all|3-5|6-11|12}
def steer(h):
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
```
```py {all|4-8|9-10}
def advance(h, ref, stop_ahead):
    while (left := ref + CELL - odometer()) > 0:
        front = ray(h, h)
        narrow = (ray((h + 1) % 4, h, 0) < NARROW
                  and ray((h + 3) % 4, h, 0) < NARROW)
        if narrow or front < 0.065:
            back_out(ref)
            return "narrow" if narrow else False
        speed = v * min(1, 0.3 + left * 8) if stop_ahead(front - left) else v
        drive(speed, steer(h))
        tick()
    return True
```
````

<Caption :step="$clicks" :notes="[
  '<b>Main loop</b>, once per cell. Each block is one box above.',
  'Three rays per side decide what is open. The map stores it per cell.',
  'Beacon seen: done.',
  'An unexplored opening here? Take the first one.',
  '<b>Depth first:</b> straight, left, right, back. Only open, not blocked, not visited.',
  '<b>Way back:</b> breadth-first search over the known map.',
  'The queue checks cells in order of distance. <code>prev</code> remembers how we got there.',
  'First cell with a frontier = nearest one. Follow <code>prev</code> back and reverse: that is the plan.',
  '<b>Steering:</b> the law from Part 1. v = 0.14 m/s, k_y = 6, k_ψ = 2.5.',
  'Both walls: hold the centre. <code>middle</code> recalibrates here.',
  'One wall: keep <code>middle</code> to it. No wall: heading only.',
  'Lateral error plus <b>wrapped</b> heading error.',
  '<b>One cell forward</b> on the wheel encoders. Drift is fixed on the fly by re-syncing at walls ahead or behind.',
  'Too narrow or blocked: back out. A move that fails 3 times is removed from the map.',
  'Brake only where the robot has to stop.',
]" />

</div>

<!--
SPEAKER 4 · Part 2 · ~2:30

The solver follows the layer model from the architecture chapter.

Planning layer: a grid map. In every cell the robot senses which sides are open and stores them. If a wall is ahead, it checks the camera for the portal. Then it explores: if the cell has an opening into an unvisited cell it takes it, straight first, a depth-first search. If not, a breadth-first search over the known map finds the shortest way to the nearest cell with an unexplored opening. Because of the loops this way back is often much shorter than retracing its own trail.

Pose control layer: the lateral tracking law from Variant 2, just faster (0.14 m/s, k_y = 6, k_ψ = 2.5). Straight runs are driven without stopping; it only brakes where it has to turn.

Actuator layer: Webots velocity control.

Localization is chapter 7 in practice: dead reckoning along the corridor drifts, so whenever a wall is ahead or behind, it re-synchronises its position to that wall, an absolute measurement correcting the integrated one. A move that fails three times is removed from the map, so the robot cannot get stuck retrying the same blocked gap.

Why this design: the lecture's layer model says planning can run slowly and pose control fast. Our planner only decides once per cell, every few seconds, while the tracking law runs every 32 ms step. Keeping them separate let us reuse the controller from Part 1 unchanged and test the planner on its own.

CODE (click by click)

Start: the main loop. Each block is one box of the chain above. It runs once per cell.

[click] Sense: store the open sides of the current cell in the map.

[click] Portal: if the camera sees the beacon, we are done.

[click] Explore: frontier() returns unexplored openings; take the first one. If there is none, route() plans the way back.

[click] frontier(): the order in the tuple is straight, left, right, back. An opening counts if it was sensed open, is not blocked and leads to an unvisited cell.

[click] Backtrack: route() is a breadth-first search over visited cells only.

[click] deque and popleft give first in, first out, so cells are checked in order of distance. prev stores where we came from and with which direction.

[click] The first cell with a frontier is the nearest one. Follow prev back to the start and reverse the list: that is the plan.

[click] Drive: steer() is the lateral tracking law. (In the real file middle is a global.)

[click] Both walls visible: hold the centre, and slowly recalibrate the half width middle.

[click] Only one wall: keep the distance middle to it. No wall: heading only.

[click] The control law from Part 1: lateral error plus wrapped heading error.

[click] advance() drives one cell, measured with the wheel encoders.

[click] Too narrow or blocked: back out and report it. After three failures the move is removed from the map; a narrow gap is removed at once.

[click] Brake only if the robot has to stop at the next cell, otherwise keep 0.14 m/s.

On the slide back_out(ref) stands for a short reverse loop. Left out: the timeout in advance(), the wall re-sync and the bookkeeping after each move.
-->

---

<div class="kicker">PART 2 · RESULTS</div>

# Every tested seed reaches the portal

<div class="grid grid-cols-[1.5fr_1fr] gap-6">
<div class="card">

### Stronghold: simulated time to portal (s)

<TimeChart class="mt-6" />

</div>
<div class="grid gap-3">
<div v-click class="card"><div class="num">2 / 2</div>wall followers escape maze.wbt, 0 contacts</div>
<div v-click class="card"><div class="num">4 / 4</div>seeds at the portal after all fixes</div>
<div v-click class="card"><div class="num">−<CountUp :to="19" /> %</div>time vs. the first solver (seed 1)</div>
</div>
</div>

<!--
SPEAKER 4 · Part 2 · ~2:30

How we tested: Webots headless in fast mode, many seeds in parallel. A supervisor harness only measured: it compared the robot's estimated cell with the true one, detected stalls and the distance to the goal. It never helped the robot. Same idea as in the exercises, where we compared the Webots supervisor pose with our own Euler integration.

In the first round only 4 of 7 seeds reached the portal. After the fixes on the next slide, every seed we re-tested reached it: seeds 1, 3, 6 and 12, between about 20 and 70 minutes of simulated time, with no drift between estimated and true cell. On seed 1 the frontier backtracking cut the time by 19 % compared with our first solver.

(Point at the chart.) The spread in time comes from the layout of each seed: how much of the map the depth-first exploration covers before it reaches the portal room. On seed 1 an earlier version explored 672 cells before finding the portal.

Both wall followers from Part 1 escape the simple maze without a single contact.

→ Hand over to Speaker 5.
-->

---

<div class="kicker">PART 2 · CHALLENGES</div>

# What broke, and how we fixed it

<div class="grid grid-cols-2 gap-4 fix">
<div class="card">
<h3>Start at full speed</h3>
<p>setPosition(inf) alone starts the motors at max speed: the robot drove into the stairs</p>

````md magic-move
```py
m.setPosition(float("inf"))
```
```py
m.setPosition(float("inf"))
m.setVelocity(0)
```
````

<p v-after>setVelocity(0) before the first step</p>
</div>
<div class="card">
<h3>Library aisles 0.1 m</h3>
<p>the e-puck (Ø 7.4 cm) wedged between the shelves</p>

````md magic-move
```py
if front < 0.065:
```
```py
narrow = left < NARROW and right < NARROW
if narrow or front < 0.065:
```
````

<p v-after>abort the move if both sides are closer than 6 cm</p>
</div>
<div class="card">
<h3>Beacon colour</h3>
<p>the green threshold only matched one lighting angle</p>

````md magic-move
```py
G > 180 and R < 110 and G - B > 60
```
```py
G > 150 and G - R > 80 and G - B > 30
```
````

<p v-after>G &gt; 150, G−R &gt; 80, G−B &gt; 30</p>
</div>
<div class="card">
<h3>Odometry drift 0.2 m</h3>
<p>wheel radius 0.0205 m instead of the real 0.02006 m: a 2 % bias, side passages missed</p>

````md magic-move
```py
radius = 0.0205  # m
```
```py
radius = 0.02  # m, measured in Webots: 0.02006
```
````

<p v-after>r = 0.02 m, re-sync at walls</p>
</div>
</div>

<!--
SPEAKER 5 · Part 2 · ~1:30

Problem in red, fix in green; these four only showed up in the stronghold.

Start at full speed: in velocity mode, setPosition(inf) alone starts the motors at maximum speed; the robot drove into the stairs. Fix: setVelocity(0) first.

Library aisles are only 10 cm wide, the e-puck has 7.4 cm diameter and wedged: abort when both sides are closer than 6 cm.

The beacon colour threshold only matched one lighting angle: a more robust RGB rule.

Odometry drift: we had a wheel radius of 0.0205 m, Webots really has 0.02006 m and the controller now uses 0.02 m. A 2 % bias in distance is exactly the systematic drift from chapter 7: up to 0.2 m in long corridors, enough to miss a side passage. Fixed by the corrected radius and by re-syncing at walls.

CODE (click by click)

[click] Velocity mode needs both lines. Without setVelocity(0) the motor runs at its maximum.

[click] The narrow check runs before the front check, on both side rays. (left and right are the two side rays.)

[click] Differences between channels instead of a fixed limit for red. (G, R, B are the bytes of one camera pixel.)

[click] One constant. The controller uses 0.02 m, the value measured in Webots is 0.02006 m.
-->

---

<div class="kicker">PART 2 · LEARNINGS</div>

# Learnings and open ends

<div class="grid grid-cols-2 gap-6 mt-8 roomy">
<div class="card">

<h3 class="green">Learnings</h3>

<v-clicks>

- Turning = changing ψ_ref; one control law does the rest
- Pole placement gives the gains directly: ζ = 1 at k_y = 40, k_ψ = 4
- Test across many seeds: single runs hide bugs
- Measure model parameters instead of trusting them

</v-clicks>

</div>
<div class="card">

<h3 class="amber">Open ends</h3>

<v-clicks>

- Retest seeds 2, 4, 5, 7–11 after the wheel-radius fix
- Drive curves as arcs on known routes (≈ 5–6 % faster)
- Reverse instead of 180° turns on known routes (≈ 4 %)
- Real e-puck: noisy IR sensors, wheel slip

</v-clicks>

</div>
</div>

<!--
SPEAKER 5 · Part 2 · ~1:30

Learnings: turning is just a change of ψ_ref, one control law does the rest. Pole placement from the lecture gives usable gains directly. Test on many seeds, single runs hide bugs. And measure model parameters instead of trusting them, as in the exercises, where the measured turning rate of the e-puck also differed from the model.

Open ends: several seeds are not yet re-tested after the radius fix. Faster driving: arcs instead of stop-and-turn on known routes, roughly 5–6 %, and reversing instead of 180° turns, about 4 %.

And a real e-puck would add noisy IR sensors and wheel slip.
-->

---

<div class="kicker">PART 2 · LIVE DEMO</div>

# Live demo in Webots

<div class="grid grid-cols-2 gap-6">
<div><img src="/maze.jpg" class="shot vt-maze" alt="maze.wbt in Webots"><p class="!mt-3"><b class="green">1</b> · maze.wbt: both wall-following variants</p></div>
<div><img src="/stronghold.jpg" class="shot vt-stronghold" alt="stronghold.wbt in Webots"><p class="!mt-3"><b class="teal">2</b> · stronghold.wbt: exploration and backtracking to the portal (sped up)</p></div>
</div>

<p v-click class="text-3xl font-bold !mt-8">Questions?</p>

<!--
SPEAKER 5 · Part 2 · ~1:30 + questions

Now the simulation. First maze.wbt: watch the inside edge at the first corner, the outside edge where the robot drives into the opening before turning, and the dead end. Then the stronghold, sped up: depth-first exploration, and at a dead end the shortest known way back to the nearest unexplored opening, until the camera sees the portal.

Thank you, we are happy to take questions. (Questions on Variant 1 or 2 → Speaker 1 or 2; on the stronghold, solver or tests → Speaker 3 to 5.)
-->
