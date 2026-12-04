import FreeCAD
import sys
# import pdb

def input(
    overall_height=450,
    overall_width=500,
    overall_depth=700,

    outer_thickness=30,
    outer_upright_width=60,
    outer_rail_width=30,

    inner_thickness=30,
    inner_upright_width=60,
    inner_rail_width=30,

    inter_uprights=1,
    inter_rails=2,

    inner_front="Rail",
    outer_front="Upright",

):
    """Return frame settings, using defaults for any omitted values."""

    # derived values

    upright_centres = calc_centres(inter_uprights, inner_upright_width, outer_upright_width, overall_width)
    FreeCAD.Console.PrintMessage(f"Upright Centres: {upright_centres}\n")

    rail_centres = calc_centres(inter_rails, inner_rail_width, outer_rail_width, overall_height)
    FreeCAD.Console.PrintMessage(f"Rail Centres: {rail_centres}\n")



    return (
        overall_height,
        overall_width,
        overall_depth,
        outer_thickness,
        outer_upright_width,
        outer_rail_width,
        inner_thickness,
        inner_upright_width,
        inner_rail_width,
        inner_front,
        outer_front,
        upright_centres,
        rail_centres,
    )

def grid_frame(
    doc,
    overall_width,
    overall_height,
    overall_depth,
    outer_thickness,
    outer_upright_width,
    outer_rail_width,
    inner_thickness,
    inner_upright_width,
    inner_rail_width,
    inter_rails,
    inter_uprights,
    inner_front,
    outer_front,
    upright_centres,
    rail_centres
) -> None:

    print("Start script: ladder_frame.py")
    # FreeCAD.Console.PrintMessage(f"Outer front: {outer_front}\n")


    assembly = doc.addObject("Assembly::AssemblyObject", "Front Panel")


    create_outer_frame(doc, assembly, outer_upright_width, overall_height,
    outer_thickness, inner_upright_width, upright_centres, inner_rail_width, rail_centres, inner_thickness, outer_rail_width,
    overall_width, inner_front, outer_front
    )
    create_inner_frame(
        doc, assembly, upright_centres, inner_upright_width, outer_upright_width, overall_height,
        inner_thickness, rail_centres, inner_rail_width, outer_rail_width, overall_width, inner_front, outer_front
    )


    doc.recompute()
    FreeCAD.Console.PrintMessage("End of ladder_frame\n\n\n")


def create_outer_frame(
    doc, assembly, outer_upright_width, overall_height,
    outer_thickness, inner_upright_width, upright_centres, inner_rail_width, rail_centres, inner_thickness, outer_rail_width,
    overall_width, inner_front, outer_front
):
    """Create the end uprights and top/bottom rails with outer-frame laps."""
    if outer_thickness < inner_thickness:
        raise ValueError("Outer frame thickness cannot be less than inner thickness")

    frame_uprights = []
    for name in ["Frame Left", "Frame Right"]:
        body = doc.addObject("PartDesign::Body", name)
        assembly.addObject(body)
        body.addObject(
            create_upright(doc, "Upright", outer_thickness, outer_upright_width, overall_height)
        )
        placement_x = 0 if name == "Frame Left" else overall_width - outer_upright_width
        body.Placement.Base.x = placement_x
        frame_uprights.append((body, name))

    frame_rails = []
    for name in ["Frame Bottom", "Frame Top"]:
        body = doc.addObject("PartDesign::Body", name)
        assembly.addObject(body)
        body.addObject(
            create_rail(doc, "Rail", outer_thickness, outer_rail_width, overall_width)
        )
        placement_z = 0 if name == "Frame Bottom" else overall_height - outer_rail_width
        body.Placement.Base.z = placement_z
        frame_rails.append((body, name))

    outer_lap_depth = outer_thickness / 2
    inner_lap_depth = inner_thickness / 2

    FreeCAD.Console.PrintMessage(f"Outer Face: {outer_front}\n")
    FreeCAD.Console.PrintMessage(f"Inner Face: {inner_front}\n")

    for (body, name) in frame_uprights:
        for i in range(2):
            # create half-laps in the outer uprights for the outer top and bottom rails
            pocket = doc.addObject("PartDesign::SubtractiveBox", f"Outer Upright Lap {name}")
            pocket.Length = outer_upright_width
            pocket.Width = outer_lap_depth
            pocket.Height = outer_rail_width
            pocket.Placement.Base.y = (
                outer_thickness - outer_lap_depth if outer_front == "Upright" else 0
            )
            pocket.Placement.Base.z = 0 if i == 0 else overall_height - outer_rail_width
            body.addObject(pocket)
            if len(rail_centres) > 2:

                # create half-laps in the outer uprights for the inner rails. Always on the front face of the outer upright
                inner_rail_centres = rail_centres[1:-1]
                for i in inner_rail_centres:
                    pocket = doc.addObject("PartDesign::SubtractiveBox", f"Outer Upright Lap {name}")
                    pocket.Length = outer_upright_width
                    pocket.Width = inner_lap_depth
                    pocket.Height = inner_rail_width
                    pocket.Placement.Base.y = 0
                    pocket.Placement.Base.z = i - inner_rail_width / 2
                    body.addObject(pocket)





    for (body, name) in frame_rails:
        for i in range(2):
            # create half-laps in the outer rails for the Left and Right Uprights
            pocket = doc.addObject("PartDesign::SubtractiveBox", f"Outer Rail Lap {name}")
            pocket.Length = outer_upright_width
            pocket.Width = outer_lap_depth
            pocket.Height = outer_rail_width
            pocket.Placement.Base.y = (
                outer_thickness - outer_lap_depth if outer_front == "Rail" else 0
            )
            pocket.Placement.Base.x = 0 if i == 0 else overall_width - outer_upright_width
            body.addObject(pocket)

            if len(upright_centres) > 2:
                # create half-laps in the outer rails for the inner uprights (always on the front face of the outer rail)
                inner_upright_centres = upright_centres[1:-1]
                for i in inner_upright_centres:
                    pocket = doc.addObject("PartDesign::SubtractiveBox", f"Outer Upright Lap {name}")
                    pocket.Length = inner_upright_width
                    pocket.Width = inner_lap_depth
                    pocket.Height = outer_rail_width
                    pocket.Placement.Base.y = 0
                    pocket.Placement.Base.x = i - inner_upright_width / 2
                    body.addObject(pocket)


def create_inner_frame(
    doc, assembly, upright_centres, inner_upright_width, outer_upright_width, overall_height,
    thickness, rail_centres, inner_rail_width, outer_rail_width, overall_width, inner_front, outer_front
):
    """Create intermediate uprights/rails and their matching half-lap joints."""

    inner_uprights = []
    inner_rails = []

    inner_upright_centres = upright_centres[1:-1] if len(upright_centres) > 2 else None
    inner_rail_centres = rail_centres[1:-1] if len(rail_centres) > 2 else None

    # FIXME: deeply nested
    if inner_upright_centres:
        # create the uprights
        for index, centre in enumerate(inner_upright_centres, start=1):
            body = doc.addObject("PartDesign::Body", f"Upright {index + 1}")
            assembly.addObject(body)
            body.addObject(
                create_upright(doc, "Upright", thickness, inner_upright_width, overall_height)
            )
            body.Placement.Base.x = centre - inner_upright_width / 2
            inner_uprights.append((body, index))

            # create the lap pockets in the uprights for the top and bottom rails
            for index in range(2):
                pocket = doc.addObject("PartDesign::SubtractiveBox", f"Inner Upright Lap {"bottom" if index == 0 else "top"}")
                pocket.Length = inner_upright_width
                pocket.Width = thickness / 2
                pocket.Height = outer_rail_width
                pocket.Placement.Base.y = thickness / 2
                pocket.Placement.Base.z = 0 if index == 0 else overall_height - outer_rail_width
                body.addObject(pocket)

            # create the lap pockets in the uprights for the inner rails
            if inner_rail_centres:
                for body, upright_index in inner_uprights:
                    for rail_index, rail_centre in enumerate(inner_rail_centres, start=1):
                        pocket = doc.addObject("PartDesign::SubtractiveBox", f"Inner Upright Lap {upright_index}_{rail_index}")
                        pocket.Length = inner_upright_width
                        pocket.Width = thickness / 2
                        pocket.Height = inner_rail_width
                        pocket.Placement.Base.y = thickness / 2 if inner_front == "Upright" else 0
                        pocket.Placement.Base.z = rail_centre - inner_rail_width / 2
                        body.addObject(pocket)



    # FIXME: deeply nested
    if inner_rail_centres:
        # create the rails
        for index, centre in enumerate(inner_rail_centres, start=1):
            body = doc.addObject("PartDesign::Body", f"Rail {index + 1}")
            assembly.addObject(body)
            body.addObject(
                create_rail(doc, "Rail", thickness, inner_rail_width, overall_width)
            )
            body.Placement.Base.z = centre - inner_rail_width / 2
            inner_rails.append((body, index))

            # create the lap pockets in the rails for the left and right uprights
            for index in range(2):
                pocket = doc.addObject("PartDesign::SubtractiveBox", f"Inner Rail Lap {"left" if index == 0 else "right"}")
                pocket.Length = outer_upright_width
                pocket.Width = thickness / 2
                pocket.Height = inner_rail_width
                pocket.Placement.Base.y = thickness / 2
                pocket.Placement.Base.x = 0 if index == 0 else overall_width - outer_upright_width
                body.addObject(pocket)




            if inner_upright_centres:
                # create the lap pockets in the rails
                for body, rail_index in inner_rails:
                    for upright_index, centre in enumerate(inner_upright_centres, start=1):
                        pocket = doc.addObject("PartDesign::SubtractiveBox", f"Inner Rail Lap {rail_index}_{upright_index}")
                        pocket.Length = inner_upright_width
                        pocket.Width = thickness / 2
                        pocket.Height = inner_rail_width
                        pocket.Placement.Base.x = centre - inner_upright_width / 2
                        pocket.Placement.Base.y = thickness / 2 if inner_front == "Rail" else 0
                        body.addObject(pocket)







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



def calc_centres(inter, inner_width, outer_width, overall):
    """Return end and intermediate piece centers evenly spaced across a dimension."""
    if inter < 0:
        raise ValueError("inter must be non-negative")

    first_centre = outer_width / 2
    last_centre = overall - outer_width / 2
    spacing = (last_centre - first_centre) / (inter + 1)
    # FIXME: ignore first and last centre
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
        overall_depth
    )

if __name__=='__main__':
   main()
