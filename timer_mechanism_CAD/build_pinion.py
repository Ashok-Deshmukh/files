"""
Pinion Gear - Timer Mechanism
==============================
16-tooth spur gear with true involute tooth profile.
Module 0.75mm (matches main gear for mesh), pressure angle 20°.
Internal star/spline bore pattern.

All dimensions scaled from 40mm back plate OD reference.
"""

from build123d import *
import math

# ── Gear parameters ──────────────────────────────────────────────
NUM_TEETH = 16
MODULE = 0.75          # must match main gear
PRESSURE_ANGLE = 20    # degrees
GEAR_T = 2.5           # slightly thicker than main gear

# Standard gear geometry
PITCH_R = MODULE * NUM_TEETH / 2        # 6.0 mm
TIP_R = PITCH_R + MODULE                # 6.75 mm
ROOT_R = PITCH_R - 1.25 * MODULE        # 5.0625 mm
BASE_R = PITCH_R * math.cos(math.radians(PRESSURE_ANGLE))  # 5.638 mm

# Internal spline (star-shaped bore visible in exploded view)
SPLINE_TEETH = 8
SPLINE_OD = 3.5
SPLINE_ID = 2.5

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
    """Generate a closed 2D involute spur gear profile."""
    pa = math.radians(pressure_angle_deg)
    pitch_r = module * num_teeth / 2
    tip_r = pitch_r + module
    root_r = pitch_r - 1.25 * module
    base_r = pitch_r * math.cos(pa)

    tooth_angle = 2 * math.pi / num_teeth
    circular_pitch = math.pi * module
    tooth_thick_pitch = circular_pitch / 2
    half_thick_angle = tooth_thick_pitch / (2 * pitch_r)
    inv_pa = math.tan(pa) - pa
    inv_pitch = half_thick_angle + inv_pa

    inv_angle_tip = involute_angle_at_r(base_r, tip_r)
    inv_angle_root = involute_angle_at_r(base_r, max(root_r, base_r))

    points = []

    for i in range(num_teeth):
        center_angle = i * tooth_angle

        root_start_angle = center_angle - tooth_angle / 2
        root_end_angle = center_angle - inv_pitch

        num_root_pts = 3
        for j in range(num_root_pts):
            t = j / num_root_pts
            a = root_start_angle + t * (root_end_angle - root_start_angle)
            r = root_r
            points.append((r * math.cos(a), r * math.sin(a)))

        inv_at_pitch = involute_angle_at_r(base_r, pitch_r)
        pitch_angle_on_inv = math.atan2(
            *reversed(involute_point(base_r, inv_at_pitch))
        )

        # Leading flank
        for j in range(num_curve_pts + 1):
            t = j / num_curve_pts
            inv_a = inv_angle_root + t * (inv_angle_tip - inv_angle_root)
            px, py = involute_point(base_r, inv_a)
            rotation = center_angle + inv_pitch - pitch_angle_on_inv
            rx, ry = rotate_point(px, py, rotation)
            r = math.sqrt(rx * rx + ry * ry)
            if r <= tip_r + 0.001:
                points.append((rx, ry))

        # Tip arc
        inv_a_tip = inv_angle_tip
        rpx, rpy = involute_point(base_r, inv_a_tip)
        rotation_r = center_angle + inv_pitch - pitch_angle_on_inv
        rtx, rty = rotate_point(rpx, rpy, rotation_r)
        right_tip_angle = math.atan2(rty, rtx)

        lpx, lpy = involute_point(base_r, inv_a_tip)
        lpy = -lpy
        rotation_l = center_angle - inv_pitch + pitch_angle_on_inv
        ltx, lty = rotate_point(lpx, lpy, rotation_l)
        left_tip_angle = math.atan2(lty, ltx)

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

        # Trailing flank (mirrored involute)
        for j in range(num_curve_pts, -1, -1):
            t = j / num_curve_pts
            inv_a = inv_angle_root + t * (inv_angle_tip - inv_angle_root)
            px, py = involute_point(base_r, inv_a)
            py = -py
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

# Internal spline hole (star pattern visible in exploded view)
spline_angle = 2 * math.pi / SPLINE_TEETH
or_ = SPLINE_OD / 2
ir = SPLINE_ID / 2
spline_pts = []
for i in range(SPLINE_TEETH):
    angle = i * spline_angle
    spline_pts.append((or_ * math.cos(angle), or_ * math.sin(angle)))
    mid_angle = angle + spline_angle / 2
    spline_pts.append((ir * math.cos(mid_angle), ir * math.sin(mid_angle)))

spline_wire = Wire.make_polygon(
    [Vector(p[0], p[1], 0) for p in spline_pts], close=True
)
spline_face = make_face(spline_wire)
spline_cut = extrude(spline_face, amount=GEAR_T + 2)
spline_cut = Pos(0, 0, -0.5) * spline_cut

gear = gear - spline_cut

gear.color = Color(0.90, 0.70, 0.55)  # salmon/orange

export_step(gear, f"{OUTPUT_DIR}/pinion_gear.step")
print(f"Pinion exported. Volume: {gear.volume:.1f} mm³")
print(f"Pitch diameter: {PITCH_R*2:.1f}mm, Tip diameter: {TIP_R*2:.1f}mm")
print(f"Teeth: {NUM_TEETH}, Module: {MODULE}, Pressure angle: {PRESSURE_ANGLE}°")
print(f"Gear ratio with 42T main: {42/NUM_TEETH:.3f}:1")
