"""
Pinion Gear - Timer Mechanism
==============================
Small spur gear (salmon/orange in CAD renders, brass in photos).
From proportions relative to 40mm housing:
- ~16 teeth (counted from exploded view Image 3)
- Same module as main gear (0.75) for mesh compatibility
- Thickness ~2.5mm (slightly thicker to overlap main gear)
- Central shaft hole with internal spline/star pattern (visible in exploded view)
- OD ≈ 13.5mm
"""

from build123d import *
import math

NUM_TEETH = 16
MODULE = 0.75
GEAR_T = 2.5

PITCH_D = MODULE * NUM_TEETH        # 12.0mm
TIP_D = PITCH_D + 2 * MODULE        # 13.5mm
ROOT_D = PITCH_D - 2.5 * MODULE     # 10.125mm

CENTER_HOLE_D = 2.5  # shaft bore
SPLINE_TEETH = 8     # internal spline teeth visible in exploded view
SPLINE_OD = 3.5      # outer diameter of spline cutout

def make_gear_profile(num_teeth, module, pressure_angle_deg=20):
    pa = math.radians(pressure_angle_deg)
    pitch_r = module * num_teeth / 2
    tip_r = pitch_r + module
    root_r = pitch_r - 1.25 * module
    
    tooth_angle = 2 * math.pi / num_teeth
    points = []
    for i in range(num_teeth):
        angle = i * tooth_angle
        tooth_thick_angle = tooth_angle / 2
        
        a0 = angle - tooth_thick_angle * 0.45
        points.append((root_r * math.cos(a0), root_r * math.sin(a0)))
        a1 = angle - tooth_thick_angle * 0.22
        points.append((tip_r * math.cos(a1), tip_r * math.sin(a1)))
        a2 = angle + tooth_thick_angle * 0.22
        points.append((tip_r * math.cos(a2), tip_r * math.sin(a2)))
        a3 = angle + tooth_thick_angle * 0.45
        points.append((root_r * math.cos(a3), root_r * math.sin(a3)))
    
    return points

def make_internal_spline(num_teeth, od, id_, depth):
    """Create internal spline (star-shaped hole)."""
    tooth_angle = 2 * math.pi / num_teeth
    or_ = od / 2
    ir = id_ / 2
    points = []
    for i in range(num_teeth):
        angle = i * tooth_angle
        # Outer point (tip of spline tooth)
        points.append((or_ * math.cos(angle), or_ * math.sin(angle)))
        # Inner point (root between teeth)
        mid_angle = angle + tooth_angle / 2
        points.append((ir * math.cos(mid_angle), ir * math.sin(mid_angle)))
    return points

# Build gear
pts = make_gear_profile(NUM_TEETH, MODULE)
gear_wire = Wire.make_polygon(
    [Vector(p[0], p[1], 0) for p in pts], close=True
)
gear_face = make_face(gear_wire)
gear = extrude(gear_face, amount=GEAR_T)

# Internal spline hole (star pattern visible in exploded view)
spline_pts = make_internal_spline(SPLINE_TEETH, SPLINE_OD, CENTER_HOLE_D, GEAR_T)
spline_wire = Wire.make_polygon(
    [Vector(p[0], p[1], 0) for p in spline_pts], close=True
)
spline_face = make_face(spline_wire)
spline_cut = extrude(spline_face, amount=GEAR_T + 2)
spline_cut = Pos(0, 0, -0.5) * spline_cut

gear = gear - spline_cut

gear.color = Color(0.90, 0.70, 0.55)  # salmon/orange

export_step(gear, "/home/claude/timer_parts/pinion_gear.step")
print(f"Pinion exported. Volume: {gear.volume:.1f} mm³")
print(f"Pitch diameter: {PITCH_D:.1f}mm, Tip diameter: {TIP_D:.1f}mm")
print(f"Teeth: {NUM_TEETH}, Module: {MODULE}")
