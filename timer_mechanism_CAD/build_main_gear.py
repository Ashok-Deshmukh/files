"""
Main Gear Wheel - Timer Mechanism
==================================
42-tooth spur gear with true involute tooth profile.
Module 0.75mm, pressure angle 20°.
Central bore with D-flat, 3 through-holes.

All dimensions scaled from 40mm back plate OD reference.
"""

from build123d import *
import math

# ── Gear parameters ──────────────────────────────────────────────
NUM_TEETH = 42
MODULE = 0.75          # mm per tooth
PRESSURE_ANGLE = 20    # degrees (standard)
GEAR_T = 2.0           # thickness (mm)

# Standard gear geometry
PITCH_R = MODULE * NUM_TEETH / 2        # 15.75 mm
TIP_R = PITCH_R + MODULE                # 16.50 mm
ROOT_R = PITCH_R - 1.25 * MODULE        # 14.8125 mm
BASE_R = PITCH_R * math.cos(math.radians(PRESSURE_ANGLE))  # 14.80 mm

# Central hole with D-flat
CENTER_HOLE_D = 5.0
D_FLAT_DEPTH = 1.0   # depth of flat from bore wall

# Through holes (3, visible in brass gear photos)
HOLE_CONFIGS = [
    (5.0, 180, 3.0),   # (radius, angle_deg, diameter)
    (8.0, 240, 2.5),
    (5.5, 120, 2.0),
]

OUTPUT_DIR = "/home/user/files/timer_mechanism_CAD"


# ── Involute tooth profile generator ────────────────────────────
def involute_point(base_r, angle):
    """Return (x, y) on the involute curve at parameter angle (radians)."""
    x = base_r * (math.cos(angle) + angle * math.sin(angle))
    y = base_r * (math.sin(angle) - angle * math.cos(angle))
    return (x, y)


def involute_angle_at_r(base_r, r):
    """Involute parameter angle where the curve reaches radius r."""
    if r <= base_r:
        return 0.0
    return math.sqrt((r / base_r) ** 2 - 1)


def rotate_point(x, y, angle):
    """Rotate point (x,y) by angle radians around origin."""
    c, s = math.cos(angle), math.sin(angle)
    return (x * c - y * s, x * s + y * c)


def make_involute_gear_profile(num_teeth, module, pressure_angle_deg=20,
                                num_curve_pts=12):
    """
    Generate a closed 2D involute spur gear profile as a list of (x,y) points.

    Uses proper involute curves for tooth flanks with tip and root arcs.
    """
    pa = math.radians(pressure_angle_deg)
    pitch_r = module * num_teeth / 2
    tip_r = pitch_r + module
    root_r = pitch_r - 1.25 * module
    base_r = pitch_r * math.cos(pa)

    tooth_angle = 2 * math.pi / num_teeth

    # Tooth thickness at pitch circle (half the circular pitch for standard)
    circular_pitch = math.pi * module
    tooth_thick_pitch = circular_pitch / 2  # at pitch circle

    # Angular half-thickness at pitch circle
    half_thick_angle = tooth_thick_pitch / (2 * pitch_r)

    # Involute function: inv(α) = tan(α) - α
    inv_pa = math.tan(pa) - pa

    # Angular offset of involute at pitch circle
    inv_pitch = half_thick_angle + inv_pa

    # Generate one tooth profile (right flank = involute, left = mirror)
    # Involute from base circle to tip circle
    inv_angle_tip = involute_angle_at_r(base_r, tip_r)
    inv_angle_root = involute_angle_at_r(base_r, max(root_r, base_r))

    points = []

    for i in range(num_teeth):
        center_angle = i * tooth_angle

        # ── Root arc (between teeth) ──
        # End of previous tooth's trailing flank to start of this tooth's
        # leading flank
        root_start_angle = center_angle - tooth_angle / 2
        root_end_angle = center_angle - inv_pitch

        # Add root arc points
        num_root_pts = 3
        for j in range(num_root_pts):
            t = j / num_root_pts
            a = root_start_angle + t * (root_end_angle - root_start_angle)
            # Use root_r if base_r > root_r (undercut region simplified)
            r = root_r
            points.append((r * math.cos(a), r * math.sin(a)))

        # ── Leading (right) flank - involute curve ──
        for j in range(num_curve_pts + 1):
            t = j / num_curve_pts
            inv_a = inv_angle_root + t * (inv_angle_tip - inv_angle_root)
            px, py = involute_point(base_r, inv_a)
            # Rotate so tooth is centered at center_angle
            # The involute starts at angle 0 on the base circle
            # We need to rotate it so the pitch point aligns with our tooth center
            inv_at_pitch = involute_angle_at_r(base_r, pitch_r)
            pitch_angle_on_inv = math.atan2(
                *reversed(involute_point(base_r, inv_at_pitch))
            )
            rotation = center_angle + inv_pitch - pitch_angle_on_inv
            rx, ry = rotate_point(px, py, rotation)
            # Clip to tip radius
            r = math.sqrt(rx * rx + ry * ry)
            if r <= tip_r + 0.001:
                points.append((rx, ry))

        # ── Tip arc ──
        # Find angles of left and right involute at tip
        # Right flank tip point
        inv_a_tip = inv_angle_tip
        rpx, rpy = involute_point(base_r, inv_a_tip)
        inv_at_pitch = involute_angle_at_r(base_r, pitch_r)
        pitch_angle_on_inv = math.atan2(
            *reversed(involute_point(base_r, inv_at_pitch))
        )
        rotation_r = center_angle + inv_pitch - pitch_angle_on_inv
        rtx, rty = rotate_point(rpx, rpy, rotation_r)
        right_tip_angle = math.atan2(rty, rtx)

        # Left flank is mirror of right about the tooth center line
        # Mirror the involute point about the center angle
        lpx, lpy = involute_point(base_r, inv_a_tip)
        lpy = -lpy  # mirror
        rotation_l = center_angle - inv_pitch + pitch_angle_on_inv
        ltx, lty = rotate_point(lpx, lpy, rotation_l)
        left_tip_angle = math.atan2(lty, ltx)

        # Tip arc from right to left
        tip_arc_span = left_tip_angle - right_tip_angle
        if tip_arc_span < 0:
            tip_arc_span += 2 * math.pi
        if tip_arc_span > tooth_angle:
            tip_arc_span -= 2 * math.pi

        num_tip_pts = 3
        for j in range(1, num_tip_pts):
            t = j / num_tip_pts
            a = right_tip_angle + t * tip_arc_span
            points.append((tip_r * math.cos(a), tip_r * math.sin(a)))

        # ── Trailing (left) flank - mirrored involute ──
        for j in range(num_curve_pts, -1, -1):
            t = j / num_curve_pts
            inv_a = inv_angle_root + t * (inv_angle_tip - inv_angle_root)
            px, py = involute_point(base_r, inv_a)
            py = -py  # mirror for opposite flank
            rotation = center_angle - inv_pitch + pitch_angle_on_inv
            rx, ry = rotate_point(px, py, rotation)
            r = math.sqrt(rx * rx + ry * ry)
            if r <= tip_r + 0.001:
                points.append((rx, ry))

    return points


# ── Build the gear ──────────────────────────────────────────────
pts = make_involute_gear_profile(NUM_TEETH, MODULE, PRESSURE_ANGLE)

gear_wire = Wire.make_polygon(
    [Vector(p[0], p[1], 0) for p in pts],
    close=True,
)
gear_face = make_face(gear_wire)
gear = extrude(gear_face, amount=GEAR_T)

# Central shaft hole with D-flat
center_hole = Pos(0, 0, -0.5) * Cylinder(
    CENTER_HOLE_D / 2, GEAR_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
d_flat = Pos(CENTER_HOLE_D / 2 - D_FLAT_DEPTH / 2, 0, -0.5) * Box(
    D_FLAT_DEPTH + 0.5, CENTER_HOLE_D * 0.7, GEAR_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN),
)
gear = gear - center_hole - d_flat

# Through holes (3, visible in brass gear photos)
for r, angle_deg, d in HOLE_CONFIGS:
    x = r * math.cos(math.radians(angle_deg))
    y = r * math.sin(math.radians(angle_deg))
    h = Pos(x, y, -0.5) * Cylinder(
        d / 2, GEAR_T + 2,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    gear = gear - h

gear.color = Color(0.85, 0.75, 0.30)  # brass/gold

export_step(gear, f"{OUTPUT_DIR}/main_gear.step")
print(f"Main gear exported. Volume: {gear.volume:.1f} mm³")
print(f"Pitch diameter: {PITCH_R*2:.1f}mm, Tip diameter: {TIP_R*2:.1f}mm")
print(f"Teeth: {NUM_TEETH}, Module: {MODULE}, Pressure angle: {PRESSURE_ANGLE}°")
print(f"Base circle radius: {BASE_R:.2f}mm")
