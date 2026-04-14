"""
Back Plate (Bottom Plate) - Timer Mechanism
============================================
The main circular chassis that holds the gear train.
OD = 40mm (given reference dimension)

Features visible from images:
- Circular plate, ~40mm OD, ~4mm thick rim, ~6mm total height (with raised wall)
- Raised cylindrical wall around perimeter (~2mm high above base)
- Large arc cutout on one side (gear/contact access)
- Pinion hole (upper left area, ~2.5mm dia)
- Verge hole (upper area, ~2mm dia)  
- Main shaft hole (center-right, ~5mm dia keyhole shape)
- Several smaller pin holes (~1.5mm)
- 4x screw holes around perimeter with countersink slots
- Internal shelf/step for gear train to sit on
"""

from build123d import *
import math

# === MASTER DIMENSIONS (scaled from 40mm OD) ===
OD = 40.0          # outer diameter
WALL_H = 5.0       # total wall height  
BASE_T = 1.5       # base plate thickness
WALL_T = 2.0       # wall thickness
IR = OD/2 - WALL_T # inner radius

# Screw hole locations (4x around perimeter, from top-view image)
# Positioned at roughly 45, 135, 225, 315 degrees but offset
SCREW_R = 18.0     # radius of screw hole centers
SCREW_D = 2.4      # screw hole diameter
SCREW_ANGLES = [30, 150, 210, 330]  # degrees from top view

# Pinion hole - upper left quadrant
PINION_X = -7.0
PINION_Y = 8.0
PINION_D = 2.5

# Verge hole - upper center-right  
VERGE_X = 4.0
VERGE_Y = 10.0
VERGE_D = 2.0

# Main shaft hole (center of large gear) - offset right of center
SHAFT_X = 6.0
SHAFT_Y = 2.0
SHAFT_D = 5.0

# Keyhole extension on shaft
KEY_W = 2.5
KEY_L = 4.0

# Large arc cutout (access opening) - right side
ARC_CENTER_X = 8.0
ARC_CENTER_Y = 0.0
ARC_R = 8.0

# Small alignment pin holes  
PIN_D = 1.2

# === BUILD ===

# Base cylinder
base = Cylinder(OD/2, BASE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Outer wall ring
wall_outer = Cylinder(OD/2, WALL_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
wall_inner = Cylinder(IR, WALL_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
wall_ring = wall_outer - wall_inner

# Combine base + wall
plate = base + wall_ring

# Large arc cutout on right side - the opening visible in the 3D view
# This is the gap in the wall where the contact/verge assembly interfaces
arc_cut = Pos(10.0, 3.0, 0) * Cylinder(7.0, WALL_H + 1, 
    align=(Align.CENTER, Align.CENTER, Align.MIN))
# Only cut through the wall, not the base
arc_wall_cut = Pos(10.0, 3.0, BASE_T) * Cylinder(7.0, WALL_H, 
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - arc_wall_cut

# Smaller notch cut on upper left for pinion access
notch_cut = Pos(-12.0, 10.0, BASE_T) * Cylinder(5.0, WALL_H,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - notch_cut

# Screw holes through the perimeter wall
for angle in SCREW_ANGLES:
    x = SCREW_R * math.cos(math.radians(angle))
    y = SCREW_R * math.sin(math.radians(angle))
    hole = Pos(x, y, -0.5) * Cylinder(SCREW_D/2, WALL_H + 2,
        align=(Align.CENTER, Align.CENTER, Align.MIN))
    plate = plate - hole
    # Countersink slot (cross shape visible in renders)
    slot = Pos(x, y, WALL_H - 1.0) * Box(SCREW_D * 2.5, 0.8, 1.5,
        align=(Align.CENTER, Align.CENTER, Align.MIN))
    plate = plate - slot

# Pinion shaft hole
pinion_hole = Pos(PINION_X, PINION_Y, -0.5) * Cylinder(PINION_D/2, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - pinion_hole

# Verge shaft hole
verge_hole = Pos(VERGE_X, VERGE_Y, -0.5) * Cylinder(VERGE_D/2, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - verge_hole

# Main shaft hole (keyhole shape)
shaft_hole = Pos(SHAFT_X, SHAFT_Y, -0.5) * Cylinder(SHAFT_D/2, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
# Keyhole extension
key_ext = Pos(SHAFT_X, SHAFT_Y - SHAFT_D/2 - KEY_L/2 + 1.0, -0.5) * Box(
    KEY_W, KEY_L, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - shaft_hole - key_ext

# Small pin holes (alignment/pivot pins visible in back plate photo)
pin_positions = [
    (-2.0, -5.0),   # lower center-left
    (0.0, -8.0),    # lower center
    (-1.0, 3.0),    # mid left
]
for px, py in pin_positions:
    pin = Pos(px, py, -0.5) * Cylinder(PIN_D/2, BASE_T + 2,
        align=(Align.CENTER, Align.CENTER, Align.MIN))
    plate = plate - pin

# Large hole at bottom left (visible in top-view CAD render)
bottom_hole = Pos(-10.0, -10.0, -0.5) * Cylinder(3.0, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - bottom_hole

# Second smaller hole at bottom
bottom_hole2 = Pos(-5.0, -13.0, -0.5) * Cylinder(2.0, BASE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - bottom_hole2

# Clip everything to the outer cylinder boundary
boundary = Cylinder(OD/2, WALL_H + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate & Pos(0, 0, -0.5) * boundary

# Color
plate.color = Color(0.75, 0.75, 0.72)  # light gray like the renders

# Export
export_step(plate, "/home/claude/timer_parts/back_plate.step")
print(f"Back plate exported. Volume: {plate.volume:.1f} mm³")
print(f"Bounding box: {plate.bounding_box()}")
