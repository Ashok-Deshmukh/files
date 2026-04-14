"""
Hairspring - Timer Mechanism
==============================
Flat Archimedean spiral spring attached to the verge shaft.
~6 turns, ~8mm OD, thin flat wire (~0.3mm dia approximation).

The real part is a flat spiral. We attempt a true flat spiral sweep;
if the kernel can't handle it, we add a minimal helical pitch (0.05mm/turn)
as a workaround — much less than the original 0.35mm/turn.
"""

from build123d import *
import math

SPRING_OD = 8.0
SPRING_ID = 1.5
SPRING_TURNS = 6
SPRING_WIRE_D = 0.3    # approximate round wire cross-section

# Helical pitch workaround (0 = true flat, increase if sweep fails)
HELICAL_PITCH = 0.05   # mm per turn (minimal workaround)

OUTPUT_DIR = "/home/user/files/timer_mechanism_CAD"

# Generate Archimedean spiral points
num_segments = SPRING_TURNS * 36  # 36 points per turn for smoothness
points = []
for i in range(num_segments + 1):
    t = i / num_segments  # 0 to 1
    angle = t * SPRING_TURNS * 2 * math.pi
    r = SPRING_ID / 2 + t * (SPRING_OD / 2 - SPRING_ID / 2)
    x = r * math.cos(angle)
    y = r * math.sin(angle)
    z = t * SPRING_TURNS * HELICAL_PITCH  # slight Z for CAD stability
    points.append(Vector(x, y, z))

# Build spiral path using Spline
with BuildLine() as spiral:
    Spline(*points)

# Extract Wire from Curve for sweep operations
spiral_wire = spiral.line.wires()[0]

# Sweep a small circle along the path
start_tangent = spiral_wire.tangent_at(0)
profile_plane = Plane(origin=points[0], z_dir=start_tangent)
profile = profile_plane * Circle(SPRING_WIRE_D / 2)

try:
    spring = sweep(profile, path=spiral_wire)
    spring.color = Color(0.6, 0.1, 0.5)  # purple/magenta (matches verge)
    export_step(spring, f"{OUTPUT_DIR}/hairspring.step")
    print(f"Hairspring exported. Volume: {spring.volume:.2f} mm³")
    print(f"OD: {SPRING_OD}mm, Turns: {SPRING_TURNS}, Wire: {SPRING_WIRE_D}mm")
except Exception as e:
    print(f"Flat spiral sweep failed ({e}), trying with increased pitch...")
    # Retry with larger pitch
    points2 = []
    pitch2 = 0.35  # fallback pitch
    for i in range(num_segments + 1):
        t = i / num_segments
        angle = t * SPRING_TURNS * 2 * math.pi
        r = SPRING_ID / 2 + t * (SPRING_OD / 2 - SPRING_ID / 2)
        x = r * math.cos(angle)
        y = r * math.sin(angle)
        z = t * SPRING_TURNS * pitch2
        points2.append(Vector(x, y, z))

    with BuildLine() as spiral2:
        Spline(*points2)

    spiral_wire2 = spiral2.line.wires()[0]
    tangent2 = spiral_wire2.tangent_at(0)
    profile2 = Plane(origin=points2[0], z_dir=tangent2) * Circle(SPRING_WIRE_D / 2)
    spring = sweep(profile2, path=spiral_wire2)
    spring.color = Color(0.6, 0.1, 0.5)
    export_step(spring, f"{OUTPUT_DIR}/hairspring.step")
    print(f"Hairspring (helical fallback, pitch={pitch2}mm/turn) exported.")
    print(f"Volume: {spring.volume:.2f} mm³")
