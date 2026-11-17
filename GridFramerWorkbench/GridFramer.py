import sys

import FreeCAD
# import pdb

def input(
    overall_height=450,
    overall_width=500,
    overall_depth=700,
    upright_thickness=30,
    upright_width=60,
    rail_thickness=30,
    rail_width=30,
    rebate_depth=15,
    dowel_diam=6,
    inter_uprights=1,
    inter_rails=2,
):
    """Return frame settings, using defaults for any omitted values."""

    # derived values

    upright_centres = calc_centres(inter_uprights, upright_width, overall_width)
    FreeCAD.Console.PrintMessage(f"Upright Centres: {upright_centres}\n")
    rail_centres = calc_centres(inter_rails, rail_width, overall_height)
    FreeCAD.Console.PrintMessage(f"Rail Centres: {rail_centres}\n")

    # if inset:
    #     inset_width = overall_width - 2 * upright_thickness
    #
    upright_space = overall_width - (2 + inter_uprights) * upright_width
    upright_space = upright_space / (1 + inter_uprights)
    FreeCAD.Console.PrintMessage(f"Upright Spacing: {upright_space}\n")
    rail_length = upright_space + 2 * rebate_depth

    return (
        overall_height,
        overall_width,
        overall_depth,
        upright_thickness,
        upright_width,
        rail_thickness,
        rail_width,
        rebate_depth,
        dowel_diam,
        inter_uprights,
        inter_rails,
        upright_centres,
        rail_centres,
        rail_length,
    )

def grid_frame(
    doc,
    rebate_depth,
    dowel_diam,
    upright_thickness,
    upright_width,
    upright_centres,
    rail_thickness,
    rail_width,
    rail_centres,
    rail_length,
    overall_height,
    overall_width,
    overall_depth

    ) -> None:
    print("Start script: ladder_frame.py")
    create_front_panel(doc, rebate_depth, upright_thickness, upright_width, upright_centres, rail_thickness, rail_width, rail_centres, rail_length, overall_height, overall_width, overall_depth)

    doc.recompute()
    FreeCAD.Console.PrintMessage("End of ladder_frame\n\n\n")

def create_front_panel(doc,
        rebate_depth,
        upright_thickness,
        upright_width,
        upright_centres,
        rail_thickness,
        rail_width,
        rail_centres,
        rail_length,
        overall_height,
        overall_width,
        overall_depth,
    ) -> None:
    front_panel = doc.addObject("Assembly::AssemblyObject", "Front Panel")

    # Create the upright bodies
    left_upright = doc.addObject("PartDesign::Body", "Upright A")
    # left upright
    front_panel.addObject(left_upright)


    left_upright_box = create_upright(doc, "Upright", upright_thickness, upright_width, overall_height)
    left_upright.addObject(left_upright_box)
    right_upright = doc.addObject("PartDesign::Body", "Upright Z")
    # Intermediate uprights (all centres between the two end uprights).
    intermediate_uprights = []
    for index, centre in enumerate(upright_centres[1:-1], start=1):
        intermediate_upright = doc.addObject(
            "PartDesign::Body", f"Upright {index + 1}"
        )
        front_panel.addObject(intermediate_upright)
        intermediate_upright_box = create_upright(
            doc, "Upright", upright_thickness, upright_width, overall_height
        )
        intermediate_upright.addObject(intermediate_upright_box)
        intermediate_upright.Placement.Base.x += centre - upright_width / 2
        intermediate_uprights.append(intermediate_upright)
    # right upright
    front_panel.addObject(right_upright)
    right_upright_box = create_upright(doc, "Upright", upright_thickness, upright_width, overall_height)
    right_upright.addObject(right_upright_box)
    right_upright.Placement.Base.x += upright_centres[-1] - upright_width/2


    # The uprights get rebates
    right_rebate(doc, left_upright, rebate_depth, rail_thickness, rail_width, upright_width, upright_centres, rail_centres)
    left_rebate(doc, right_upright, rebate_depth, rail_thickness, rail_width, upright_width, upright_centres, rail_centres)
    for intermediate_upright in intermediate_uprights:
        right_rebate(
            doc, intermediate_upright, rebate_depth, rail_thickness, rail_width,
            upright_width, upright_centres, rail_centres
        )
        left_rebate(
            doc, intermediate_upright, rebate_depth, rail_thickness, rail_width,
            upright_width, upright_centres, rail_centres
        )

    # Create a rail at every rail centre in each bay between uprights.
    for bay_index in range(len(upright_centres) - 1):
        for rail_index, rail_centre in enumerate(rail_centres):
            if rail_index == 0:
                rail_label = "A"
            elif rail_index == len(rail_centres) - 1:
                rail_label = "Z"
            else:
                rail_label = f"{rail_index}"

            rail_body = doc.addObject(
                "PartDesign::Body", f"Rail {rail_label}{bay_index}"
            )
            front_panel.addObject(rail_body)
            rail_box = create_rail(
                doc, "Rail", rail_thickness, rail_width, rail_length
            )
            rail_body.addObject(rail_box)
            rail_body.Placement.Base.x += (
                upright_centres[bay_index] + upright_width / 2 - rebate_depth
            )
            rail_body.Placement.Base.z += rail_centre - rail_width / 2

    doc.recompute()






def create_upright(doc,
        name,
        upright_thickness,
        upright_width,
        overall_height,
    ):
    """Create an upright body."""
    upright = doc.addObject("PartDesign::AdditiveBox", name)
    # print(left_upright.PropertiesList)
    FreeCAD.Console.PrintMessage(f"Added Object {upright.Name}\n")

    # Set the dimensions
    upright.Length = upright_width
    upright.Width = upright_thickness
    upright.Height = overall_height

    return upright

def create_rail(doc,
        name,
        rail_thickness,
        rail_width,
        rail_length,
    ):
    """Create a rail body."""
    rail = doc.addObject("PartDesign::AdditiveBox", name)
    # print(left_upright.PropertiesList)
    FreeCAD.Console.PrintMessage(f"Added Object {rail.Name}\n")

    # Set the dimensions
    rail.Length = rail_length
    rail.Width = rail_thickness
    rail.Height = rail_width

    return rail

def create_rebate(doc, name, rebate_depth, rail_thickness, rail_width):

    pocket = doc.addObject("PartDesign::SubtractiveBox", name)
    pocket.Length = rebate_depth
    pocket.Width = rail_thickness
    pocket.Height = rail_width
    return pocket

def left_rebate(doc, body, rebate_depth, rail_thickness, rail_width, upright_width, upright_centres, rail_centres):
    """Put rebates on the left side of the upright body"""

    left_top_rebate_box = create_rebate(doc, "Rebate 1", rebate_depth, rail_thickness, rail_width)
    left_top_rebate_box.Placement.Base.z += rail_centres[-1] - rail_width / 2
    body.addObject(left_top_rebate_box)

    left_bottom_rebate_box = create_rebate(doc, "Rebate 0", rebate_depth, rail_thickness, rail_width)
    body.addObject(left_bottom_rebate_box)

    if len(rail_centres) > 2:
        left_inter1_rebate_box = create_rebate(doc, "Rebate 2", rebate_depth, rail_thickness, rail_width)
        left_inter1_rebate_box.Placement.Base.z += rail_centres[1] - rail_width / 2
        body.addObject(left_inter1_rebate_box)

    if len(rail_centres) > 3:
        right_inter1_rebate_box = create_rebate(doc, "Rebate 3", rebate_depth, rail_thickness, rail_width)
        right_inter1_rebate_box.Placement.Base.z += rail_centres[2] - rail_width / 2
        body.addObject(right_inter1_rebate_box)

def right_rebate(doc, body, rebate_depth, rail_thickness, rail_width, upright_width, upright_centres, rail_centres):
    """Put rebates on the right side of the upright body"""
    right_top_rebate_box = create_rebate(doc, "Rebate 1", rebate_depth, rail_thickness, rail_width)
    right_top_rebate_box.Placement.Base.z += rail_centres[-1] - rail_width / 2
    right_top_rebate_box.Placement.Base.x += upright_width - rebate_depth
    body.addObject(right_top_rebate_box)

    right_bottom_rebate_box = create_rebate(doc, "Rebate 0", rebate_depth, rail_thickness, rail_width)
    right_bottom_rebate_box.Placement.Base.x += upright_width - rebate_depth
    body.addObject(right_bottom_rebate_box)

    if len(rail_centres) > 2:
        right_inter1_rebate_box = create_rebate(doc, "Rebate 2", rebate_depth, rail_thickness, rail_width)
        right_inter1_rebate_box.Placement.Base.x += upright_width - rebate_depth
        right_inter1_rebate_box.Placement.Base.z += rail_centres[1] - rail_width / 2
        body.addObject(right_inter1_rebate_box)

    if len(rail_centres) > 3:
        right_inter1_rebate_box = create_rebate(doc, "Rebate 3", rebate_depth, rail_thickness, rail_width)
        right_inter1_rebate_box.Placement.Base.x += upright_width - rebate_depth
        right_inter1_rebate_box.Placement.Base.z += rail_centres[2] - rail_width / 2
        body.addObject(right_inter1_rebate_box)



def calc_centres(inter, width, overall):
    """Return end and intermediate piece centers evenly spaced across a dimension."""
    if inter < 0:
        raise ValueError("inter must be non-negative")

    first_centre = width / 2
    last_centre = overall - width / 2
    spacing = (last_centre - first_centre) / (inter + 1)

    return [first_centre + i * spacing for i in range(inter + 2)]



def main():
    FREECADPATH = '/usr/lib/freecad/lib/' # path to your FreeCAD.so or FreeCAD.pyd file,
    # for Windows you must either use \\ or / in the path, using a single \ is problematic
    # FREECADPATH = 'C:\\FreeCAD\\bin'
    try:
        sys.path.append(FREECADPATH)
        print(f"Set FreeCAD path to {FREECADPATH}")

    except Exception as e:
        print(f"Error! did not find FreeCAD: {e}")
        raise


    try:
        import FreeCAD
    except Exception as e:
        print(f"Error! could not import FreeCAD: {e}")
        raise


    try:
        import FreeCADGui
    except Exception as e:
        print(f"Error! could not import FreeCADGui: {e}")
        raise

    try:
        import Part
    except Exception as e:
        print(f"Error! could not import Part: {e}")
        raise

    print("Start script: ladder_frame.py")
    # Get a document


    # check if FreeCAD is running
    if FreeCAD.GuiUp:
        print("GUI is up")
    if FreeCAD.Version:
        print(f"Version Check {FreeCAD.Version()}")


    # doc = FreeCAD.activeDocument
    doc = FreeCAD.ActiveDocument
    # or create one
    if doc is None:
        doc = FreeCAD.newDocument("test")
    else:
        print(f"Existing document: {doc.Name}")



    print(f"Active Document: {doc.Name}")

    FreeCAD.Console.PrintMessage(f"Active Document: {FreeCAD.activeDocument}")
    FreeCAD.Console.PrintMessage("Start script: ladder_frame.py")


    #  get input
    (
        overall_height,
        overall_width,
        overall_depth,
        upright_thickness,
        upright_width,
        rail_thickness,
        rail_width,
        rebate_depth,
        dowel_diam,
        inter_uprights,
        inter_rails,
        upright_centres,
        rail_centres,
        rail_length,
    ) = input()

    # Create the part
    grid_frame(
        doc,
        rebate_depth,
        upright_thickness,
        upright_width,
        upright_centres,
        rail_thickness,
        rail_width,
        rail_centres,
        rail_length,
        overall_height,
        overall_width,
    )

if __name__=='__main__':
   main()
