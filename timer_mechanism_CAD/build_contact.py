"""
Contact/Detent Piece - Timer Mechanism
========================================
The pivoting contact lever (tan/orange in CAD, brass in photos).
Bridges across the gear train; when the gear train runs, this piece
eventually rotates to close the alarm circuit.

Improved with smooth spline curves at neck-to-head transitions
instead of crude polygon approximation.

Proportions from 40mm reference:
- Overall length ~22mm
- Width of head ~14mm
- Width of neck ~8mm
- Thickness ~2.5mm
"""

from build123d import *
import math

THICK = 2.5

# Hole parameters
PIVOT_HOLE_D = 3.0      # pivot shaft hole
RESTRAINT_HOLE_D = 2.5  # restraint shaft hole
OPENING_D = 5.0         # large opening (labeled "opening width")
PIN_HOLE_D = 1.6        # small pin hole

OUTPUT_DIR = "/home/user/files/timer_mechanism_CAD"

# Build with BuildPart using spline-based outline for smooth curves
with BuildPart() as part:
    with BuildSketch() as sketch:
        with BuildLine():
            # Outline of the hammerhead/T-shape contact piece.
            # Using splines for the neck-to-head transitions.
            # Coordinates: Y-axis is the long axis, origin roughly at center.
            # The narrow neck is at the bottom, wide head at top.

            # Start at bottom-right of narrow neck
            # Bottom edge of neck
            Line((-4.0, -11.0), (4.0, -11.0))

            # Right side of neck going up
            Line((4.0, -11.0), (4.0, -3.0))

            # Smooth right transition from neck to head (spline curve)
            Spline(
                (4.0, -3.0),
                (5.5, -1.0),
                (7.0, 1.0),
                (7.0, 3.0),
                tangents=((0.3, 1), (0, 1)),
            )

            # Right side of head
            Line((7.0, 3.0), (7.0, 6.0))

            # Top-right curve of head
            Spline(
                (7.0, 6.0),
                (5.5, 8.5),
                (3.0, 9.5),
                tangents=((0, 1), (-1, 0.2)),
            )

            # Top edge across the head
            Line((3.0, 9.5), (-3.0, 9.5))

            # Top-left curve of head
            Spline(
                (-3.0, 9.5),
                (-5.5, 8.5),
                (-7.0, 6.0),
                tangents=((-1, -0.2), (0, -1)),
            )

            # Left side of head
            Line((-7.0, 6.0), (-7.0, 3.0))

            # Smooth left transition from head to neck (spline curve)
            Spline(
                (-7.0, 3.0),
                (-7.0, 1.0),
                (-5.5, -1.0),
                (-4.0, -3.0),
                tangents=((0, -1), (-0.3, -1)),
            )

            # Left side of neck going down
            Line((-4.0, -3.0), (-4.0, -11.0))

        make_face()
    extrude(amount=THICK)

    # Pivot shaft hole (upper area of head)
    with BuildSketch() as _:
        with Locations([(-1.5, 5.0)]):
            Circle(PIVOT_HOLE_D / 2)
    extrude(amount=THICK, mode=Mode.SUBTRACT)

    # Restraint shaft hole (mid area)
    with BuildSketch() as _:
        with Locations([(3.0, 3.0)]):
            Circle(RESTRAINT_HOLE_D / 2)
    extrude(amount=THICK, mode=Mode.SUBTRACT)

    # Large opening (the "opening width" feature)
    with BuildSketch() as _:
        with Locations([(0.0, -3.0)]):
            Circle(OPENING_D / 2)
    extrude(amount=THICK, mode=Mode.SUBTRACT)

    # Small pin hole
    with BuildSketch() as _:
        with Locations([(-3.5, 1.0)]):
            Circle(PIN_HOLE_D / 2)
    extrude(amount=THICK, mode=Mode.SUBTRACT)

result = part.part
result.color = Color(0.85, 0.70, 0.45)  # tan/bronze

export_step(result, f"{OUTPUT_DIR}/contact_piece.step")
print(f"Contact piece exported. Volume: {result.volume:.1f} mm³")
print(f"Bounding box: {result.bounding_box()}")
