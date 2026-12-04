import FreeCAD
import sys

def mitre_frame(
    doc,
    overall_width,
    overall_height,
    thickness,
    depth,
    bevel = (True, 15)
) -> None:

    assembly = doc.addObject("Assembly::AssemblyObject", "Mitre Frame")
    create_frame(doc, assembly, overall_width, overall_height, thickness, depth, bevel)
    doc.recompute()
    FreeCAD.Console.PrintMessage("End of mitre_frame\n\n\n")

def create_frame(doc, assembly, overall_width, overall_height, thickness, depth, bevel):
    """Create the mitre frame"""
    # bottom at 0,0
    bottom = doc.addObject("PartDesign::Body", "Bottom")
    assembly.addObject(bottom)
    bottom_frame = doc.addObject("PartDesign::AdditiveBox", "Frame Bottom")
    bottom_frame.Width = thickness
    bottom_frame.Length = overall_height - 2 * thickness
    bottom_frame.Height = depth
    bottom.addObject(bottom_frame)
    bottom.Placement.Base.x = thickness

    right_draft = (2,12,6,0)
    create_mitre(doc, bottom, bottom_frame, right_draft, "Right")
    left_draft = (1,12,2,0)
    create_mitre(doc, bottom, bottom_frame, left_draft, "Left")


    top_bevel, angle = bevel
    if top_bevel:
        create_chamfer(doc, bottom, 6, angle)


    # Top Frame
    top = doc.addObject("PartDesign::Body", "Top")
    assembly.addObject(top)
    top_frame = doc.addObject("PartDesign::AdditiveBox", "Frame Top")
    top_frame.Width = thickness
    top_frame.Length = overall_height - 2 * thickness
    top_frame.Height = depth
    top.addObject(top_frame)
    top.Placement.Base.y = overall_width - thickness
    top.Placement.Base.x = thickness

    right_draft = (1,10,2,1)
    create_mitre(doc, top, top_frame, right_draft, "Right")
    left_draft = (2,10,6,1)
    create_mitre(doc, top, top_frame, left_draft, "Left")

    # Left Frame
    left = doc.addObject("PartDesign::Body", "Left")
    assembly.addObject(left)
    left_frame = doc.addObject("PartDesign::AdditiveBox", "Frame Left")
    left_frame.Width = overall_width - 2 * thickness
    left_frame.Length = thickness
    left_frame.Height = depth
    left.addObject(left_frame)
    left.Placement.Base.y = thickness
    top_draft = (4,6,12,0)
    create_mitre(doc, left, left_frame, top_draft, "Top")
    bottom_draft = (3,6,10,0)
    create_mitre(doc, left, left_frame, bottom_draft, "Bottom")



    # Right Frame
    right = doc.addObject("PartDesign::Body", "Right")
    assembly.addObject(right)
    right_frame = doc.addObject("PartDesign::AdditiveBox", "Frame Right")
    right_frame.Width = overall_width - 2 * thickness
    right_frame.Length = thickness
    right_frame.Height = depth
    right.addObject(right_frame)
    right.Placement.Base.x = overall_height - thickness
    right.Placement.Base.y = thickness
    top_draft = (4,2,12,1)
    create_mitre(doc, right, right_frame, top_draft, "Top")
    bottom_draft = (3,2,10,1)
    create_mitre(doc, right, right_frame, bottom_draft, "Bottom")
    doc.recompute()


def create_mitre(doc, base, body, draft, label):
    """Make the mitre cuts on the body"""
    face, natural, pull, reverse = draft
    mitre = doc.addObject("PartDesign::Draft", f"{body.Label} {label} Mitre")
    mitre.Base = (body,[f"Face{face}"],)
    mitre.Angle = 45
    mitre.Reversed = reverse
    mitre.NeutralPlane = (body, [f'Edge{natural}'])
    mitre.PullDirection = (body, [f'Edge{pull}'])
    base.addObject(mitre)

def create_chamfer(doc, body, edge, angle):
    """Chamfer one edge of the frame"""

    # chmfr = doc.addObject("Part::Chamfer", f"{body.Label} Chamfer")
    # chmfr.Base = body
    # chmfr_edges = []
    # for edge in edges:
    #     chmfr_edges.append((edge, distance - 0.01, distance - 0.01)) # (edge number, chamfer start length, chamfer end length)
    # chmfr.Edges = chmfr_edges
    # # FIXME: chamfer creates new objects, should be part of the original body (and assembly)
    # body.Visibility = False
