"""
Hairspring - Timer Mechanism
==============================
Flat spiral spring attached to the verge shaft.
~6 turns, ~8mm OD, thin flat wire.
"""

from build123d import *
import math

SPRING_OD = 8.0
SPRING_TURNS = 6
SPRING_WIRE_D = 0.3   # approximate as round wire for sweep
SPRING_ID = 1.5

# Generate spiral points
num_segments = SPRING_TURNS * 24
points = []
for i in range(num_segments + 1):
    t = i / num_segments
    angle = t * SPRING_TURNS * 2 * math.pi
    r = SPRING_ID/2 + t * (SPRING_OD/2 - SPRING_ID/2)
    x = r * math.cos(angle)
    y = r * math.sin(angle)
    points.append(Vector(x, y, 0))

# Build spiral path using BuildLine with Spline
with BuildLine() as spiral:
    Spline(*points)

spiral_wire = spiral.line

# Sweep a small circle along the path
profile = Plane(origin=points[0], z_dir=spiral_wire.tangent_at(0)) * Circle(SPRING_WIRE_D / 2)

try:
    spring = sweep(profile, path=spiral_wire)
    spring.color = Color(0.6, 0.1, 0.5)
    export_step(spring, "/home/claude/timer_parts/hairspring.step")
    print(f"Hairspring exported. Volume: {spring.volume:.2f} mm3")
except Exception as e:
    print(f"Sweep failed: {e}")
    # Fallback: build as connected arcs
    print("Trying polygon tube fallback...")
    # Use a series of short cylinders along the path
    segments = []
    step = 4  # use every 4th point
    for i in range(0, len(points) - step, step):
        p1 = points[i]
        p2 = points[i + step]
        length = (p2 - p1).length
        if length < 0.01:
            continue
        mid = (p1 + p2) / 2
        direction = p2 - p1
        seg = Pos(mid.X, mid.Y, mid.Z) * Cylinder(SPRING_WIRE_D/2, length,
            align=(Align.CENTER, Align.CENTER, Align.CENTER))
        segments.append(seg)
    
    if segments:
        result = segments[0]
        for s in segments[1:]:
            result = result + s
        result.color = Color(0.6, 0.1, 0.5)
        export_step(result, "/home/claude/timer_parts/hairspring.step")
        print(f"Hairspring (fallback) exported.")
    else:
        print("Hairspring generation failed completely.")
