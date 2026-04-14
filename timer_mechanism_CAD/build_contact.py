"""
Contact/Detent Piece - Timer Mechanism
========================================
The irregular shaped piece (tan/orange in CAD, brass in photos).
This is the "hammer" or "contact" that pivots to make/break 
the alarm circuit.

From the exploded view (Image 3, top left):
- T-shaped or hammerhead profile
- Has labeled dimensions: Diameter, Contact radius, 
  Contact outer width, Contact inner width, Opening width
- Two through-holes (shaft holes for pivot and restraint)
- One larger hole (opening width)
- Thickness ~2.5mm

From Image 3 bottom right, labeled as having:
- Shaft Hole Diameter
- Multiple mounting holes

Proportions from 40mm reference:
- Overall length ~22mm
- Width of head ~14mm  
- Width of neck ~8mm
- Thickness ~2.5mm
"""

from build123d import *
import math

THICK = 2.5

# Build using 2D sketch approach
# The part has a complex outline - approximate from images

# Main body - the "head" portion (larger end)
# Roughly a rounded rectangle with one side curved
with BuildPart() as part:
    # Start with the main body shape
    with BuildSketch() as sketch:
        # Head section - wider part
        with BuildLine():
            # Build the outline of the hammerhead shape
            # Start at bottom-left of the narrow neck
            l1 = Line((-4.0, -10.0), (-4.0, -2.0))
            # Widen out to the left for the head
            l2 = Line((-4.0, -2.0), (-7.0, 0.0))
            # Curved head top
            l3 = Line((-7.0, 0.0), (-7.0, 6.0))
            # Round the top
            l4 = Line((-7.0, 6.0), (-3.0, 9.0))
            # Cross over to the right lobe
            l5 = Line((-3.0, 9.0), (5.0, 9.0))
            # Right lobe down
            l6 = Line((5.0, 9.0), (7.0, 6.0))
            l7 = Line((7.0, 6.0), (7.0, 1.0))
            # Narrow back for the neck
            l8 = Line((7.0, 1.0), (4.0, -2.0))
            l9 = Line((4.0, -2.0), (4.0, -10.0))
            # Close bottom
            l10 = Line((4.0, -10.0), (-4.0, -10.0))
        make_face()
    extrude(amount=THICK)
    
    # Shaft hole 1 (pivot) - upper area
    with BuildSketch() as s2:
        with Locations([(-2.0, 5.0)]):
            Circle(1.5)
    extrude(amount=THICK, mode=Mode.SUBTRACT)
    
    # Shaft hole 2 (restraint) - mid area
    with BuildSketch() as s3:
        with Locations([(3.0, 3.0)]):
            Circle(1.25)
    extrude(amount=THICK, mode=Mode.SUBTRACT)
    
    # Large opening (visible as the oval/circle opening)
    with BuildSketch() as s4:
        with Locations([(0.0, -3.0)]):
            Circle(2.5)
    extrude(amount=THICK, mode=Mode.SUBTRACT)
    
    # Small pin hole
    with BuildSketch() as s5:
        with Locations([(-3.0, 1.0)]):
            Circle(0.8)
    extrude(amount=THICK, mode=Mode.SUBTRACT)

result = part.part
result.color = Color(0.85, 0.70, 0.45)  # tan/bronze

export_step(result, "/home/claude/timer_parts/contact_piece.step")
print(f"Contact piece exported. Volume: {result.volume:.1f} mm³")
