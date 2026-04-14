"""
Main Gear Wheel - Timer Mechanism
==================================
The large spur gear (gold/brass in photos, gray in CAD renders).
From proportions relative to 40mm housing:
- Gear OD ~34mm (tip diameter), fits inside 40mm housing with clearance
- ~42 teeth (counted from clear photos)  
- Thickness ~2mm
- Central shaft hole ~5mm with D-flat
- Module ≈ 0.75 (from OD/teeth: ~34/44 ≈ 0.77)
- Several through-holes visible in the brass gear photos

Using involute gear profile approximation.
"""

from build123d import *
import math

# Gear parameters
NUM_TEETH = 42
MODULE = 0.75  # mm per tooth
GEAR_T = 2.0   # thickness

# Standard gear geometry
PITCH_D = MODULE * NUM_TEETH        # 31.5mm pitch diameter
TIP_D = PITCH_D + 2 * MODULE        # 33.0mm tip diameter
ROOT_D = PITCH_D - 2.5 * MODULE     # 29.625mm root diameter

PRESSURE_ANGLE = 20  # degrees, standard

# Central hole
CENTER_HOLE_D = 5.0
# D-flat on center hole (visible in photos - square-ish cutout)
D_FLAT_DEPTH = 1.0

# Through holes visible in the brass gear (3 holes)
HOLE1_R = 5.0    # distance from center
HOLE1_D = 3.0    # diameter
HOLE2_R = 8.0
HOLE2_D = 2.5
HOLE3_R = 5.5
HOLE3_D = 2.0

def make_gear_profile(num_teeth, module, pressure_angle_deg=20):
    """Create a 2D gear profile using approximated involute teeth."""
    pa = math.radians(pressure_angle_deg)
    pitch_r = module * num_teeth / 2
    tip_r = pitch_r + module
    root_r = pitch_r - 1.25 * module
    base_r = pitch_r * math.cos(pa)
    
    tooth_angle = 2 * math.pi / num_teeth
    
    # Build gear as root circle + tooth additions
    points = []
    for i in range(num_teeth):
        angle = i * tooth_angle
        
        # Tooth profile approximated as trapezoid
        # tooth width at pitch circle
        tooth_thick_angle = tooth_angle / 2  # half the pitch = tooth width
        
        # Root point before tooth
        a0 = angle - tooth_thick_angle * 0.45
        points.append((root_r * math.cos(a0), root_r * math.sin(a0)))
        
        # Rise to tip - leading flank
        a1 = angle - tooth_thick_angle * 0.22
        points.append((tip_r * math.cos(a1), tip_r * math.sin(a1)))
        
        # Tip 
        a2 = angle + tooth_thick_angle * 0.22
        points.append((tip_r * math.cos(a2), tip_r * math.sin(a2)))
        
        # Fall back to root - trailing flank
        a3 = angle + tooth_thick_angle * 0.45
        points.append((root_r * math.cos(a3), root_r * math.sin(a3)))
    
    return points

# Build gear profile as a polygon
pts = make_gear_profile(NUM_TEETH, MODULE, PRESSURE_ANGLE)

# Create the gear body using make_face from wire
gear_wire = Wire.make_polygon(
    [Vector(p[0], p[1], 0) for p in pts],
    close=True
)
gear_face = make_face(gear_wire)
gear = extrude(gear_face, amount=GEAR_T)

# Central shaft hole with D-flat
center_hole = Cylinder(CENTER_HOLE_D / 2, GEAR_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))
center_hole = Pos(0, 0, -0.5) * center_hole

# D-flat cut
d_flat = Pos(CENTER_HOLE_D/2 - D_FLAT_DEPTH/2, 0, -0.5) * Box(
    D_FLAT_DEPTH + 0.5, CENTER_HOLE_D * 0.7, GEAR_T + 2,
    align=(Align.CENTER, Align.CENTER, Align.MIN))

gear = gear - center_hole - d_flat

# Through holes (visible in brass gear photos)
# These are the 3 holes arranged around the center
hole_configs = [
    (HOLE1_R, 180, HOLE1_D),   # upper left
    (HOLE2_R, 240, HOLE2_D),   # lower
    (HOLE3_R, 120, HOLE3_D),   # upper right
]
for r, angle, d in hole_configs:
    x = r * math.cos(math.radians(angle))
    y = r * math.sin(math.radians(angle))
    h = Pos(x, y, -0.5) * Cylinder(d/2, GEAR_T + 2,
        align=(Align.CENTER, Align.CENTER, Align.MIN))
    gear = gear - h

gear.color = Color(0.85, 0.75, 0.30)  # brass/gold

export_step(gear, "/home/claude/timer_parts/main_gear.step")
print(f"Main gear exported. Volume: {gear.volume:.1f} mm³")
print(f"Pitch diameter: {PITCH_D:.1f}mm, Tip diameter: {TIP_D:.1f}mm")
print(f"Teeth: {NUM_TEETH}, Module: {MODULE}")
