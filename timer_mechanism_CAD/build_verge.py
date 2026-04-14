"""
Verge / Pallet Piece - Timer Mechanism
========================================
The escapement component (purple/magenta in CAD renders).
This is the part that oscillates back and forth, controlled by
the hairspring, regulating the gear train speed.

From images:
- Rectangular body ~4mm x 10mm x 3mm
- Shaft hole through center
- Two pallet faces at angles (the surfaces that engage gear teeth)
- Attached coil spring (hairspring) visible in Image 3 and corroded unit
  - The spring is a flat spiral, ~8mm OD, ~6 turns

Proportions from 40mm housing reference:
- Body length ~10mm
- Body width ~4mm  
- Thickness ~3mm
"""

from build123d import *
import math

# Verge body
BODY_L = 10.0
BODY_W = 4.0
BODY_T = 3.0

# Shaft hole
SHAFT_D = 2.0

# Pallet faces - angled surfaces at each end
PALLET_ANGLE = 15  # degrees

# Build the verge body
with BuildPart() as part:
    # Main rectangular body
    Box(BODY_W, BODY_L, BODY_T)
    
    # Shaft hole through center
    with BuildSketch(Plane.XY) as s1:
        Circle(SHAFT_D / 2)
    extrude(amount=BODY_T, both=True, mode=Mode.SUBTRACT)
    
    # Pallet faces - angled cuts at each end
    # Top pallet
    with BuildSketch(Plane.XY.offset(BODY_T/2)) as s2:
        with Locations([(0, BODY_L/2 + 1.0)]):
            Rectangle(BODY_W + 2, 3.0)
    extrude(amount=-1.5, mode=Mode.SUBTRACT)
    
    # Bottom pallet  
    with BuildSketch(Plane.XY.offset(BODY_T/2)) as s3:
        with Locations([(0, -BODY_L/2 - 1.0)]):
            Rectangle(BODY_W + 2, 3.0)
    extrude(amount=-1.5, mode=Mode.SUBTRACT)

result = part.part
result.color = Color(0.6, 0.1, 0.5)  # purple/magenta

export_step(result, "/home/claude/timer_parts/verge.step")
print(f"Verge exported. Volume: {result.volume:.1f} mm3")


# === HAIRSPRING (separate part) ===
# Flat spiral spring, ~6 turns, attached to verge shaft
# This is the coiled spring visible at the bottom of Image 3 (magenta part)

SPRING_OD = 8.0
SPRING_TURNS = 6
SPRING_WIRE_W = 0.3   # wire width
SPRING_WIRE_T = 0.15  # wire thickness
SPRING_ID = 1.5

# Build spring as a series of arc segments
# Approximate the spiral with discrete arcs
points = []
num_segments = SPRING_TURNS * 36  # 36 points per turn
for i in range(num_segments + 1):
    t = i / num_segments  # 0 to 1
    angle = t * SPRING_TURNS * 2 * math.pi
    r = SPRING_ID/2 + t * (SPRING_OD/2 - SPRING_ID/2)
    x = r * math.cos(angle)
    y = r * math.sin(angle)
    points.append(Vector(x, y, 0))

# Create the spiral path
spring_path = Wire.make_spline(points)

# Create a small rectangular cross-section for the spring wire
spring_profile = Pos(points[0].X, points[0].Y, 0) * Rectangle(SPRING_WIRE_W, SPRING_WIRE_T)

try:
    spring = sweep(spring_profile, path=spring_path)
    spring.color = Color(0.6, 0.1, 0.5)
    export_step(spring, "/home/claude/timer_parts/hairspring.step")
    print(f"Hairspring exported. Volume: {spring.volume:.2f} mm3")
except Exception as e:
    print(f"Hairspring sweep failed ({e}), exporting path approximation instead")
    # Fallback: export as thin tube approximation
    spring_tube = sweep(Circle(SPRING_WIRE_W/2), path=spring_path)
    spring_tube.color = Color(0.6, 0.1, 0.5)
    export_step(spring_tube, "/home/claude/timer_parts/hairspring.step")
    print(f"Hairspring (tube approx) exported.")
