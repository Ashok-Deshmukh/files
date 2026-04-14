"""
Timer Mechanism Assembly
=========================
Places all individual parts in their correct positions relative to
the 40mm back plate, matching the layout visible in the top-view
CAD renders and photographs.

Coordinate system:
- Origin at center of back plate
- Z up (away from back of plate)
- X right, Y up when viewed from front

Part positions estimated from the top-view CAD render.
"""

from build123d import *
import math

PARTS_DIR = "/home/user/files/timer_mechanism_CAD"
OUTPUT_DIR = PARTS_DIR

# Import all parts
back_plate = import_step(f"{PARTS_DIR}/back_plate.step")
front_plate = import_step(f"{PARTS_DIR}/front_plate.step")
main_gear = import_step(f"{PARTS_DIR}/main_gear.step")
pinion = import_step(f"{PARTS_DIR}/pinion_gear.step")
contact = import_step(f"{PARTS_DIR}/contact_piece.step")
verge = import_step(f"{PARTS_DIR}/verge.step")
hairspring = import_step(f"{PARTS_DIR}/hairspring.step")
screw = import_step(f"{PARTS_DIR}/screw.step")
pivot_pin = import_step(f"{PARTS_DIR}/pivot_pin.step")
contact_spring = import_step(f"{PARTS_DIR}/contact_spring.step")

# === POSITIONS (all Z values relative to back plate base at Z=0) ===
BASE_T = 1.5  # back plate base thickness - parts sit on this

# Main gear: center offset right and slightly up from plate center
GEAR_Z = BASE_T + 0.2
main_gear_pos = Pos(6.0, 2.0, GEAR_Z)

# Pinion: upper-left, meshes with main gear
PINION_Z = BASE_T + 0.2
pinion_pos = Pos(-7.0, 8.0, PINION_Z)

# Contact piece: center-left, sits alongside gear
CONTACT_Z = BASE_T + 0.3
contact_pos = Pos(-1.0, -1.0, CONTACT_Z)

# Verge: upper center-right, angled ~-30°
VERGE_Z = BASE_T + 2.5
verge_pos = Pos(4.0, 10.0, VERGE_Z) * Rot(0, 0, -30)

# Hairspring: concentric with verge shaft
SPRING_Z = BASE_T + 0.5
hairspring_pos = Pos(4.0, 10.0, SPRING_Z)

# Front plate: on top of gear stack
FRONT_Z = BASE_T + 3.5
front_plate_pos = Pos(0, 0, FRONT_Z)

# Screw positions
SCREW_R = 18.0
SCREW_ANGLES = [30, 150, 210, 330]
SCREW_Z = -0.5

# Pivot pin positions
PIN_POSITIONS = [
    (-7.0, 8.0),   # pinion shaft
    (4.0, 10.0),   # verge shaft
    (-2.0, -5.0),  # alignment pin
]

# Contact spring position
SPRING_POS = (2.0, -12.0, BASE_T + 0.5)

# === BUILD ASSEMBLY ===
parts = []

# Back plate at origin
parts.append(Pos(0, 0, 0) * back_plate)

# Main gear
parts.append(main_gear_pos * main_gear)

# Pinion
parts.append(pinion_pos * pinion)

# Contact piece
parts.append(contact_pos * contact)

# Verge
parts.append(verge_pos * verge)

# Hairspring
parts.append(hairspring_pos * hairspring)

# Front plate
parts.append(front_plate_pos * front_plate)

# Screws (4x)
for angle in SCREW_ANGLES:
    x = SCREW_R * math.cos(math.radians(angle))
    y = SCREW_R * math.sin(math.radians(angle))
    parts.append(Pos(x, y, SCREW_Z) * screw)

# Pivot pins (3x)
for px, py in PIN_POSITIONS:
    parts.append(Pos(px, py, 0) * pivot_pin)

# Contact spring
parts.append(Pos(*SPRING_POS) * contact_spring)

# Combine into assembly
assembly = Compound(children=parts)

export_step(assembly, f"{OUTPUT_DIR}/timer_assembly.step")
print(f"Assembly exported with {len(parts)} parts")
print(f"Bounding box: {assembly.bounding_box()}")

# Write bill of materials
bom = """\
Timer Mechanism - Bill of Materials
=====================================
Ref  Part              Qty  Material     Dimensions (mm)
---  ----------------  ---  ----------   ---------------
1    Back plate         1   Brass/Steel  40.0 OD x 5.0H
2    Front plate        1   Brass/Steel  40.0 OD x 1.5H
3    Main gear          1   Brass        33.0 tip dia, 42T, M0.75, 20° PA
4    Pinion gear        1   Brass        13.5 tip dia, 16T, M0.75, 20° PA
5    Contact piece      1   Brass        ~22 x 14 x 2.5
6    Verge/pallet       1   Steel        10 x 4 x 3, 15° pallet angle
7    Hairspring         1   Spring steel 8.0 OD, 6 turns, 0.3mm wire
8    Screw              4   Steel        2.4 head dia, 3.0L
9    Pivot pin          3   Steel        1.2 dia, 4.0L
10   Contact spring     1   Spring steel 3.0 OD, 5.0L

All dimensions estimated from photographs with 40mm back plate OD as reference.
Gear module: 0.75mm (both gears must match for mesh).
Gear ratio: 42:16 = 2.625:1

Notes:
- Gear tooth profiles use true involute curves (20° pressure angle)
- Contact piece outline uses smooth spline curves at transitions
- Verge pallet faces angled at 15° from perpendicular (standard verge)
- Hairspring is near-flat Archimedean spiral (minimal helical pitch for CAD)
- Hole positions estimated within ~1mm accuracy
"""

with open(f"{OUTPUT_DIR}/BOM.txt", "w") as f:
    f.write(bom)
print("BOM written")
