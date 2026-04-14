"""
Timer Mechanism Assembly
=========================
Places all individual parts in their correct positions
relative to the 40mm back plate, matching the layout visible
in the top-view CAD renders and photographs.

Coordinate system: 
- Origin at center of back plate
- Z up (away from back of plate)
- X right, Y up when viewed from front

Part positions estimated from the top-view CAD render (Image 4/6):
- Main gear: slightly right of center, dominates right half
- Pinion: upper-left quadrant, meshes with main gear
- Contact piece: center-left, overlaps gear train
- Verge: upper area, between pinion and main gear
- Hairspring: attached to verge shaft
"""

from build123d import *
import math

# Import all parts
back_plate = import_step("/home/claude/timer_parts/back_plate.step")
front_plate = import_step("/home/claude/timer_parts/front_plate.step")
main_gear = import_step("/home/claude/timer_parts/main_gear.step")
pinion = import_step("/home/claude/timer_parts/pinion_gear.step")
contact = import_step("/home/claude/timer_parts/contact_piece.step")
verge = import_step("/home/claude/timer_parts/verge.step")
hairspring = import_step("/home/claude/timer_parts/hairspring.step")
screw = import_step("/home/claude/timer_parts/screw.step")
pivot_pin = import_step("/home/claude/timer_parts/pivot_pin.step")
contact_spring = import_step("/home/claude/timer_parts/contact_spring.step")

# === POSITIONS (all Z values relative to back plate base at Z=0) ===
BASE_T = 1.5  # back plate base thickness - parts sit on this

# Back plate: at origin
back_plate_pos = Pos(0, 0, 0)

# Main gear: center is offset right and slightly up from plate center
# From the top-view render, the large gear center is at roughly (6, 2)
GEAR_Z = BASE_T + 0.2  # sits just above base plate
main_gear_pos = Pos(6.0, 2.0, GEAR_Z)

# Pinion: upper-left, meshes with main gear
# Center-to-center distance for meshing: (42+16)/2 * 0.75 = 21.75mm
# But from the images the pinion is closer than pure theoretical mesh
# Visual position from renders: roughly (-7, 8)
PINION_Z = BASE_T + 0.2
pinion_pos = Pos(-7.0, 8.0, PINION_Z)

# Contact piece: center-left area, sits on top of/alongside gear
CONTACT_Z = BASE_T + 0.3
# The contact piece center appears to be around (-1, 0) with the 
# narrow end pointing down
contact_pos = Pos(-1.0, -1.0, CONTACT_Z)

# Verge: upper center-right area, between pinion and main gear
VERGE_Z = BASE_T + 2.5  # sits above gear layer
# From renders, the verge is around (4, 10), angled ~30-40 degrees
verge_pos = Pos(4.0, 10.0, VERGE_Z) * Rot(0, 0, -30)

# Hairspring: attached to verge, sits to the side
SPRING_Z = BASE_T + 0.5
hairspring_pos = Pos(4.0, 10.0, SPRING_Z)

# Front plate: sits on top of everything
FRONT_Z = BASE_T + 3.5  # above the gear stack
front_plate_pos = Pos(0, 0, FRONT_Z)

# Screws: 4x around perimeter
SCREW_R = 18.0
SCREW_ANGLES = [30, 150, 210, 330]
SCREW_Z = -0.5  # inserted from bottom

# Pivot pins: at pinion and verge shaft locations
PIN_POSITIONS = [
    (-7.0, 8.0),   # pinion shaft
    (4.0, 10.0),   # verge shaft
    (-2.0, -5.0),  # alignment pin
]

# Contact spring: bottom of mechanism
SPRING_POS = (2.0, -12.0, BASE_T + 0.5)

# === BUILD ASSEMBLY ===
# Using Compound to group positioned parts

parts = []

# Back plate
p = back_plate_pos * back_plate
parts.append(p)

# Main gear
p = main_gear_pos * main_gear
parts.append(p)

# Pinion
p = pinion_pos * pinion
parts.append(p)

# Contact piece
p = contact_pos * contact
parts.append(p)

# Verge
p = verge_pos * verge
parts.append(p)

# Hairspring
p = hairspring_pos * hairspring
parts.append(p)

# Front plate
p = front_plate_pos * front_plate
parts.append(p)

# Screws
for angle in SCREW_ANGLES:
    x = SCREW_R * math.cos(math.radians(angle))
    y = SCREW_R * math.sin(math.radians(angle))
    p = Pos(x, y, SCREW_Z) * screw
    parts.append(p)

# Pivot pins
for px, py in PIN_POSITIONS:
    p = Pos(px, py, 0) * pivot_pin
    parts.append(p)

# Contact spring
p = Pos(*SPRING_POS) * contact_spring
parts.append(p)

# Combine into assembly
assembly = Compound(children=parts)

export_step(assembly, "/home/claude/timer_parts/timer_assembly.step")
print(f"Assembly exported with {len(parts)} parts")
print(f"Bounding box: {assembly.bounding_box()}")

# Also export a bill of materials
bom = """
Timer Mechanism - Bill of Materials
=====================================
Ref  Part              Qty  Material     Dimensions (mm)
---  ----------------  ---  ----------   ---------------
1    Back plate         1   Brass/Steel  40.0 OD x 5.0H
2    Front plate        1   Brass/Steel  40.0 OD x 1.5H
3    Main gear          1   Brass        33.0 tip dia, 42T, M0.75
4    Pinion gear        1   Brass        13.5 tip dia, 16T, M0.75
5    Contact piece      1   Brass        ~22 x 14 x 2.5
6    Verge/pallet       1   Steel        10 x 4 x 3
7    Hairspring          1   Spring steel 8.0 OD, 6 turns
8    Screw              4   Steel        2.4 head dia, 3.0L
9    Pivot pin          3   Steel        1.2 dia, 4.0L
10   Contact spring     1   Spring steel 3.0 OD, 5.0L

All dimensions estimated from photographs with 40mm back plate OD as reference.
Gear module: 0.75mm (both gears must match for mesh).
Gear ratio: 42:16 = 2.625:1

Notes:
- Tooth profiles are trapezoidal approximations, not true involute
- Hole positions estimated within ~1mm accuracy
- Contact piece outline is a polygon approximation
- Hairspring has slight helical pitch (0.35mm/turn) for CAD stability;
  real part is flat spiral
"""

with open("/home/claude/timer_parts/BOM.txt", "w") as f:
    f.write(bom)
print("BOM written")
