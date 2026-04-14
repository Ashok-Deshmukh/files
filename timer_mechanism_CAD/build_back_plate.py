"""
Back Plate (Bottom Plate) - Timer Mechanism
============================================
The main circular chassis that holds the gear train.
OD = 40mm (master reference dimension from hand measurement).

Features:
- 40mm OD circular plate, 1.5mm base + 3.5mm raised wall
- Large arc cutout right side (contact/verge interface)
- Smaller notch upper-left (pinion access)
- 4x screw holes with cross-head countersink slots
- Pinion shaft hole, verge shaft hole, main shaft keyhole
- Alignment pin holes and electrical feed-through holes
"""

from build123d import *
import math

# === MASTER DIMENSIONS (scaled from 40mm OD) ===
OD = 40.0          # outer diameter - MASTER REFERENCE
WALL_H = 5.0       # total wall height
BASE_T = 1.5       # base plate thickness
WALL_T = 2.0       # wall thickness
IR = OD / 2 - WALL_T  # inner radius

# Screw holes (4x around perimeter)
SCREW_R = 18.0     # radius of screw hole centers
SCREW_D = 2.4      # screw hole diameter
SCREW_ANGLES = [30, 150, 210, 330]  # degrees from 12 o'clock

# Pinion hole - upper left quadrant
PINION_X, PINION_Y = -7.0, 8.0
PINION_D = 2.5

# Verge hole - upper center-right
VERGE_X, VERGE_Y = 4.0, 10.0
VERGE_D = 2.0

# Main shaft hole - offset right of center
SHAFT_X, SHAFT_Y = 6.0, 2.0
SHAFT_D = 5.0

# Keyhole extension on shaft
KEY_W = 2.5
KEY_L = 4.0

# Small alignment pin holes
PIN_D = 1.2

OUTPUT_DIR = "/home/user/files/timer_mechanism_CAD"

# === BUILD ===

# Base cylinder
base = Cylinder(OD / 2, BASE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Outer wall ring
wall_outer = Cylinder(OD / 2, WALL_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
wall_inner = Cylinder(IR, WALL_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
wall_ring = wall_outer - wall_inner

# Combine base + wall
plate = base + wall_ring

# Large arc cutout on right side (wall only, not base)
arc_wall_cut = Pos(10.0, 3.0, BASE_T) * Cylinder(
    7.0, WALL_H,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
plate = plate - arc_wall_cut

# Smaller notch cut upper-left for pinion access
notch_cut = Pos(-12.0, 10.0, BASE_T) * Cylinder(
    5.0, WALL_H,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
plate = plate - notch_cut

# Screw holes with cross-head countersink slots
for angle in SCREW_ANGLES:
    x = SCREW_R * math.cos(math.radians(angle))
    y = SCREW_R * math.sin(math.radians(angle))
    hole = Pos(x, y, -0.5) * Cylinder(
        SCREW_D / 2, WALL_H + 2,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    plate = plate - hole
    # Cross-head countersink slot
    slot = Pos(x, y, WALL_H - 1.0) * Box(
        SCREW_D * 2.5, 0.8, 1.5,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    plate = plate - slot

# Pinion shaft hole
pinion_hole = Pos(PINION_X, PINION_Y, -0.5) * Cylinder(
    PINION_D / 2, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
plate = plate - pinion_hole

# Verge shaft hole
verge_hole = Pos(VERGE_X, VERGE_Y, -0.5) * Cylinder(
    VERGE_D / 2, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
plate = plate - verge_hole

# Main shaft hole (keyhole shape)
shaft_hole = Pos(SHAFT_X, SHAFT_Y, -0.5) * Cylinder(
    SHAFT_D / 2, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
key_ext = Pos(SHAFT_X, SHAFT_Y - SHAFT_D / 2 - KEY_L / 2 + 1.0, -0.5) * Box(
    KEY_W, KEY_L, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
plate = plate - shaft_hole - key_ext

# Alignment pin holes
pin_positions = [
    (-2.0, -5.0),   # lower center-left
    (0.0, -8.0),    # lower center
    (-1.0, 3.0),    # mid left
]
for px, py in pin_positions:
    pin = Pos(px, py, -0.5) * Cylinder(
        PIN_D / 2, BASE_T + 2,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    plate = plate - pin

# Electrical feed-through holes (lower-left quadrant)
bottom_hole = Pos(-10.0, -10.0, -0.5) * Cylinder(
    3.0, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
plate = plate - bottom_hole

bottom_hole2 = Pos(-5.0, -13.0, -0.5) * Cylinder(
    2.0, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
plate = plate - bottom_hole2

# Clip everything to outer cylinder boundary
boundary = Pos(0, 0, -0.5) * Cylinder(
    OD / 2, WALL_H + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
plate = plate & boundary

plate.color = Color(0.75, 0.75, 0.72)  # light gray

export_step(plate, f"{OUTPUT_DIR}/back_plate.step")
print(f"Back plate exported. Volume: {plate.volume:.1f} mm³")
print(f"OD: {OD}mm, Wall height: {WALL_H}mm, Base thickness: {BASE_T}mm")
