"""
Verge / Pallet Piece - Timer Mechanism
========================================
The escapement component (purple/magenta in CAD renders).
Oscillates back and forth on its shaft, regulated by the hairspring.
Two pallet faces at ~15° engage the escape wheel teeth.

Improved: proper angled pallet faces cut at 15° from perpendicular.

Proportions from 40mm housing reference:
- Body length ~10mm
- Body width ~4mm
- Thickness ~3mm
"""

from build123d import *
import math

# Verge body dimensions
BODY_L = 10.0
BODY_W = 4.0
BODY_T = 3.0

# Shaft hole
SHAFT_D = 2.0

# Pallet face parameters
PALLET_ANGLE = 15     # degrees off perpendicular
PALLET_DEPTH = 1.2    # depth of pallet cut into body
PALLET_WIDTH = 2.0    # width of pallet face along body axis

OUTPUT_DIR = "/home/user/files/timer_mechanism_CAD"

with BuildPart() as part:
    # Main rectangular body
    Box(BODY_W, BODY_L, BODY_T)

    # Shaft hole through center (Z axis)
    with BuildSketch(Plane.XY) as _:
        Circle(SHAFT_D / 2)
    extrude(amount=BODY_T, both=True, mode=Mode.SUBTRACT)

    # ── Top pallet face (angled cut) ──
    # The pallet is an angled face near the top end of the body.
    # It engages teeth on one side. Cut at PALLET_ANGLE from the
    # perpendicular (i.e., the face is tilted).
    # We model this as a rotated box subtraction at each end.

    # Top pallet: angled cut on +X side of top end
    top_pallet = Pos(BODY_W / 2 + 0.3, BODY_L / 2 - PALLET_WIDTH / 2, 0) * Rot(
        0, 0, PALLET_ANGLE
    ) * Box(
        PALLET_DEPTH * 2, PALLET_WIDTH * 1.5, BODY_T + 1,
        align=(Align.CENTER, Align.CENTER, Align.CENTER),
    )
    part_obj = part.part - top_pallet

    # Bottom pallet: angled cut on -X side of bottom end (opposite side)
    bottom_pallet = Pos(-BODY_W / 2 - 0.3, -BODY_L / 2 + PALLET_WIDTH / 2, 0) * Rot(
        0, 0, -PALLET_ANGLE
    ) * Box(
        PALLET_DEPTH * 2, PALLET_WIDTH * 1.5, BODY_T + 1,
        align=(Align.CENTER, Align.CENTER, Align.CENTER),
    )
    part_obj = part_obj - bottom_pallet

result = part_obj
result.color = Color(0.6, 0.1, 0.5)  # purple/magenta

export_step(result, f"{OUTPUT_DIR}/verge.step")
print(f"Verge exported. Volume: {result.volume:.1f} mm³")
print(f"Body: {BODY_W}x{BODY_L}x{BODY_T}mm, Pallet angle: {PALLET_ANGLE}°")
