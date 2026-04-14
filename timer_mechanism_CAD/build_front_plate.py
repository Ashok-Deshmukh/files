"""
Front Plate - Timer Mechanism
==============================
The flat disc that sits on top of the gear train.
Same OD as back plate (40mm), thinner (~1.5mm)

Visible features from exploded view (Image 3 bottom center):
- 40mm OD flat disc
- Pinion hole (keyhole shaped, upper area)
- Verge hole (offset, with keyhole extension)  
- Several small pin/alignment holes
- Screw holes matching back plate
"""

from build123d import *
import math

OD = 40.0
PLATE_T = 1.5

SCREW_R = 18.0
SCREW_D = 2.4
SCREW_ANGLES = [30, 150, 210, 330]

# Main disc
plate = Cylinder(OD/2, PLATE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Screw holes
for angle in SCREW_ANGLES:
    x = SCREW_R * math.cos(math.radians(angle))
    y = SCREW_R * math.sin(math.radians(angle))
    hole = Pos(x, y, -0.5) * Cylinder(SCREW_D/2, PLATE_T + 2,
        align=(Align.CENTER, Align.CENTER, Align.MIN))
    plate = plate - hole

# Pinion hole (keyhole shape in front plate - visible in bottom-center of exploded view)
PINION_X = -7.0
PINION_Y = 8.0
pinion_main = Pos(PINION_X, PINION_Y, -0.5) * Cylinder(2.0, PLATE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
# Keyhole slot extension
pinion_key = Pos(PINION_X + 1.5, PINION_Y, -0.5) * Box(3.0, 1.5, PLATE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - pinion_main - pinion_key

# Verge hole (keyhole shape)
VERGE_X = 4.0
VERGE_Y = 10.0
verge_main = Pos(VERGE_X, VERGE_Y, -0.5) * Cylinder(1.8, PLATE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
verge_key = Pos(VERGE_X - 1.5, VERGE_Y, -0.5) * Box(3.0, 1.2, PLATE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - verge_main - verge_key

# Main shaft hole
SHAFT_X = 6.0
SHAFT_Y = 2.0
shaft_hole = Pos(SHAFT_X, SHAFT_Y, -0.5) * Cylinder(2.5, PLATE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - shaft_hole

# Small pin holes
pin_positions = [
    (-2.0, -5.0),
    (0.0, -8.0),
    (-1.0, 3.0),
    (-10.0, -2.0),
    (2.0, -12.0),
]
for px, py in pin_positions:
    pin = Pos(px, py, -0.5) * Cylinder(0.6, PLATE_T + 2,
        align=(Align.CENTER, Align.CENTER, Align.MIN))
    plate = plate - pin

# Large hole at bottom left (matches back plate)
bottom_hole = Pos(-10.0, -10.0, -0.5) * Cylinder(3.0, PLATE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - bottom_hole

bottom_hole2 = Pos(-5.0, -13.0, -0.5) * Cylinder(2.0, PLATE_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
plate = plate - bottom_hole2

plate.color = Color(0.75, 0.75, 0.72)

export_step(plate, "/home/claude/timer_parts/front_plate.step")
print(f"Front plate exported. Volume: {plate.volume:.1f} mm³")
