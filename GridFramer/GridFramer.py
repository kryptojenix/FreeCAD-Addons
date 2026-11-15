import sys

import FreeCAD
# import pdb

def ladder_frame(doc):
    print("Start script: ladder_frame.py")

    # Cabinet Size
    overall_height = 450
    overall_width = 500  # this side will be created to the full width
    overall_depth =700 # this side will be inset from the front (shorter by 2 vert thicknesses)

    # Timber Dimensions
    upright_thickness = 30
    upright_width = 60
    rail_thickness = 30
    rail_width = 30


    # Joinery
    rebate_depth = 15
    dowel_diam = 6

    # layout
    inter_uprights = 1
    inter_rails = 2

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


    create_front_panel(doc, rebate_depth, upright_thickness, upright_width, upright_centres, rail_thickness, rail_width, rail_centres, rail_length, overall_height, overall_width)

    doc.recompute()
    FreeCAD.Console.PrintMessage("End of ladder_frame\n\n\n")

def create_front_panel(doc, rebate_depth, upright_thickness, upright_width, upright_centres, rail_thickness, rail_width, rail_centres, rail_length, overall_height, overall_width):
    front_panel = doc.addObject("Assembly::AssemblyObject", "Front Panel")

    # Create the upright bodies
    left_upright = doc.addObject("PartDesign::Body", "Upright A")
    # left upright
    front_panel.addObject(left_upright)
    left_upright_box = create_upright(doc, "Upright", upright_thickness, upright_width, overall_height)
    left_upright.addObject(left_upright_box)
    right_upright = doc.addObject("PartDesign::Body", "Upright Z")
    # intermediate uprights
    if len(upright_centres) > 2:
        inter_upright_1 = doc.addObject("PartDesign::Body", "Upright B")
        front_panel.addObject(inter_upright_1)
        inter_upright_box = create_upright(doc, "Upright", upright_thickness, upright_width, overall_height)
        inter_upright_1.addObject(inter_upright_box)
        inter_upright_1.Placement.Base.x += upright_centres[1] - upright_width / 2
    # right upright
    front_panel.addObject(right_upright)
    right_upright_box = create_upright(doc, "Upright", upright_thickness, upright_width, overall_height)
    right_upright.addObject(right_upright_box)
    right_upright.Placement.Base.x += upright_centres[-1] - upright_width/2

    # The uprights get rebates
    right_rebate(doc, left_upright, rebate_depth, rail_thickness, rail_width, upright_width, upright_centres, rail_centres)
    left_rebate(doc, right_upright, rebate_depth, rail_thickness, rail_width, upright_width, upright_centres, rail_centres)
    if len(upright_centres) > 2:
        right_rebate(doc, inter_upright_1, rebate_depth, rail_thickness, rail_width, upright_width, upright_centres, rail_centres)
        left_rebate(doc, inter_upright_1, rebate_depth, rail_thickness, rail_width, upright_width, upright_centres, rail_centres)

    # rail loop for each grid column
    for i in range(len(upright_centres) -1):

        # Bottom Rail
        name = f"Rail A{i}"
        bottom_rail = doc.addObject("PartDesign::Body", name)
        front_panel.addObject(bottom_rail)
        bottom_rail_box = create_rail(doc, "Rail", rail_thickness, rail_width, rail_length)
        bottom_rail.addObject(bottom_rail_box)
        bottom_rail.Placement.Base.x += upright_centres[i] + upright_width/2 - rebate_depth
        bottom_rail.Placement.Base.z += rail_centres[0] - rail_width/2
        # Intermediate Rails
        if len(rail_centres) > 2:
            name = f"Rail B{i}"
            inter_rail = doc.addObject("PartDesign::Body", name)
            front_panel.addObject(inter_rail)
            inter_rail_box = create_rail(doc, "Rail", rail_thickness, rail_width, rail_length)
            inter_rail.addObject(inter_rail_box)
            inter_rail.Placement.Base.x += upright_centres[i] + upright_width/2 - rebate_depth
            inter_rail.Placement.Base.z += rail_centres[1] - rail_width/2
        if len(rail_centres) > 3:
            name = f"Rail C{i}"
            inter_rail = doc.addObject("PartDesign::Body", name)
            front_panel.addObject(inter_rail)
            inter_rail_box = create_rail(doc, "Rail", rail_thickness, rail_width, rail_length)
            inter_rail.addObject(inter_rail_box)
            inter_rail.Placement.Base.x += upright_centres[i] + upright_width/2 - rebate_depth
            inter_rail.Placement.Base.z += rail_centres[2] - rail_width/2
        # Top Rail
        name = f"Rail Z{i}"
        top_rail = doc.addObject("PartDesign::Body", name)
        front_panel.addObject(top_rail)
        top_rail_box = create_rail(doc, "Rail", rail_thickness, rail_width, rail_length)
        top_rail.addObject(top_rail_box)
        top_rail.Placement.Base.x += upright_centres[i] + upright_width/2 - rebate_depth
        top_rail.Placement.Base.z += rail_centres[-1] - rail_width/2

    doc.recompute()






def create_upright(doc, name, upright_thickness, upright_width, overall_height):

    upright = doc.addObject("PartDesign::AdditiveBox", name)
    # print(left_upright.PropertiesList)
    FreeCAD.Console.PrintMessage(f"Added Object {upright.Name}\n")

    # Set the dimensions
    upright.Length = upright_width
    upright.Width = upright_thickness
    upright.Height = overall_height

    return upright

def create_rail(doc, name, rail_thickness, rail_width, rail_length):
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
    centres = [width / 2, overall - width / 2]
    if inter == 1:
        centres.insert(1, overall / 2)
    elif inter == 2:
        centres.insert(1, overall * 2 / 3)
        centres.insert(1, overall * 1 / 3)


    return centres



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

    # Create the part
    ladder_frame(doc)

if __name__=='__main__':
   main()
