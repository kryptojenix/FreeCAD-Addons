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

    panels = [[True, True],[True, True]]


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
        panels
    )

def calc_centres(inter, outer_width, overall):
    """Return end and intermediate piece centers evenly spaced across a dimension."""
    if inter < 0:
        raise ValueError("inter must be non-negative")

    first_centre = outer_width / 2
    last_centre = overall - outer_width / 2
    spacing = (last_centre - first_centre) / (inter + 1)
    # FIXME: ignore first and last centre
    return [first_centre + i * spacing for i in range(inter + 2)]

def calc_positions(centres, outer_width, inner_width):
    """
        Return the start and end positions of an upright or rail,
        both outer and inner, calculated from the centres
    """
    positions = []
    for i, centre in enumerate(centres):
        if i == 0 or i == len(centres) - 1:
            offset = outer_width / 2
        else:
            offset = inner_width / 2

        start = centre - offset
        end = centre + offset
        positions.append([start, centre, end])
    return positions


def lap_grid(
    doc,
    overall_height,
    overall_width,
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
    panels,
    router_bit,
    router_bearing,
    router_depth

) -> None:

    assembly = doc.addObject("Assembly::AssemblyObject", "Front Panel")

    create_outer_frame(doc, assembly, outer_upright_width, overall_height,
    outer_thickness, inner_upright_width, upright_centres, inner_rail_width, rail_centres, inner_thickness, outer_rail_width,
    overall_width, inner_front, outer_front
    )

    create_inner_frame(
        doc, assembly, upright_centres, inner_upright_width, outer_upright_width, overall_height,
        inner_thickness, rail_centres, inner_rail_width, outer_rail_width, overall_width, inner_front, outer_front
    )

    # Create the panel pockets
    rail_positions = calc_positions(rail_centres, outer_rail_width, inner_rail_width)
    FreeCAD.Console.PrintMessage(f"Rail Positions: {rail_positions}\n")

    upright_positions = calc_positions(upright_centres, outer_upright_width, inner_upright_width)
    FreeCAD.Console.PrintMessage(f"Upright Positions: {upright_positions}\n")
    FreeCAD.Console.PrintMessage(f"Panels: {panels}\n")

    # Iterate the panels array and create the selected panels
    col_count = len(panels[0])  # how many columns (panels across)
    row_count = len(panels)     # how many rows (panels up)


    step_size = router_bit - router_bearing
    depth = router_depth

    place_x = 0
    place_z = 0



    for col in range(col_count):  # iterate columns
        for row in range(row_count): # interate rows

            if panels[row_count - 1 - row][col]:  # rows are created bottom to top, this fixes the top-to-bottom input
                # use absolute positions to calculate size of panel
                left = upright_positions[col][2]
                right = upright_positions[col+1][0]
                bottom = rail_positions[row][2]
                top = rail_positions[row+1][0]
                length = right - left + 2 * step_size
                height = top - bottom + 2 * step_size

                panel_x = upright_positions[col][2] - step_size
                panel_z = rail_positions[row][2] - step_size
                create_panel(
                        doc,
                        assembly,
                        row,
                        col,
                        length,
                        height,
                        depth,
                        router_bit,
                        panel_x,
                        panel_z
                    )



                # deal with the outer frame
                if col == 0:
                    FreeCAD.Console.PrintMessage(f"Left Panel: {col}, {row}\n")
                    body = assembly.getObject("Frame_Left")
                    corners = []
                    corners.append((outer_upright_width + router_bearing, rail_positions[row][2] + router_bearing))
                    corners.append((outer_upright_width + router_bearing, rail_positions[row + 1][0] - router_bearing))
                    create_router_corners(
                        doc,
                        body,
                        depth,
                        router_bit,
                        corners
                    )

                    # right side of Frame_Left
                    place_x = outer_upright_width - step_size
                    place_z = rail_positions[row][2] + router_bearing
                    create_router_edge(
                        doc,
                        body,
                        place_x,
                        place_z,
                        step_size,
                        height - 2 * router_bit,
                        depth,
                        )

                    if col_count > 1:
                        body = assembly.getObject(f"Upright_{col + 2}")
                        corners = []
                        corners.append((- router_bearing, rail_positions[row][2] + router_bearing))
                        corners.append((- router_bearing, rail_positions[row + 1][0] - router_bearing))
                        create_router_corners(
                            doc,
                            body,
                            depth,
                            router_bit,
                            corners
                        )

                        # left side of upright
                        place_x = 0
                        place_z = rail_positions[row][2] + router_bearing
                        create_router_edge(
                            doc,
                            body,
                            place_x,
                            place_z,
                            step_size,
                            height - 2 * router_bit,
                            depth,
                            )

                if col == col_count - 1:
                    FreeCAD.Console.PrintMessage(f"Right Panel: {col}, {row}\n")
                    body = assembly.getObject("Frame_Right")
                    corners = []
                    corners.append((- router_bearing, rail_positions[row][2] + router_bearing))
                    corners.append((- router_bearing, rail_positions[row + 1][0] - router_bearing))
                    create_router_corners(
                        doc,
                        body,
                        depth,
                        router_bit,
                        corners
                    )

                    # left side of Frame_Right
                    place_x = 0
                    place_z = rail_positions[row][2] + router_bearing
                    create_router_edge(
                        doc,
                        body,
                        place_x,
                        place_z,
                        step_size,
                        height - 2 * router_bit,
                        depth,
                    )

                    if col_count > 1:
                        body = assembly.getObject(f"Upright_{col_count}")
                        corners = []
                        corners.append((inner_rail_width + router_bearing, rail_positions[row][2] + router_bearing))
                        corners.append((inner_rail_width + router_bearing, rail_positions[row + 1][0] - router_bearing))
                        FreeCAD.Console.PrintMessage(f"Corners {corners}\n")
                        create_router_corners(
                            doc,
                            body,
                            depth,
                            router_bit,
                            corners
                        )

                        # right side of upright
                        place_x = inner_upright_width - step_size
                        place_z = rail_positions[row][2] + router_bearing
                        create_router_edge(
                            doc,
                            body,
                            place_x,
                            place_z,
                            step_size,
                            height - 2 * router_bit,
                            depth,
                        )

                if col > 0 and col < col_count - 1:
                    FreeCAD.Console.PrintMessage(f"Inter Panel Column: {col}, {row}\n")
                    body = assembly.getObject(f"Upright_{col + 1}")
                    corners = []
                    corners.append((inner_rail_width + router_bearing, rail_positions[row][2] + router_bearing))
                    corners.append((inner_rail_width + router_bearing, rail_positions[row + 1][0] - router_bearing))
                    FreeCAD.Console.PrintMessage(f"Upright Name: Upright_{col + 1}\n")
                    FreeCAD.Console.PrintMessage(f"Corners {corners}\n")
                    create_router_corners(
                        doc,
                        body,
                        depth,
                        router_bit,
                        corners
                    )

                    # right side of upright
                    place_x = inner_upright_width - step_size
                    place_z = rail_positions[row][2] + router_bearing
                    create_router_edge(
                        doc,
                        body,
                        place_x,
                        place_z,
                        step_size,
                        height - 2 * router_bit,
                        depth,
                        )

                    body = assembly.getObject(f"Upright_{col + 2}")
                    corners = []
                    corners.append((- router_bearing, rail_positions[row][2] + router_bearing))
                    corners.append((- router_bearing, rail_positions[row + 1][0] - router_bearing))
                    FreeCAD.Console.PrintMessage(f"Upright Name: Upright_{col + 2}\n")
                    FreeCAD.Console.PrintMessage(f"Corners {corners}\n")
                    create_router_corners(
                        doc,
                        body,
                        depth,
                        router_bit,
                        corners
                    )

                    # left side of upright
                    place_x = 0
                    place_z = rail_positions[row][2] + router_bearing
                    create_router_edge(
                        doc,
                        body,
                        place_x,
                        place_z,
                        step_size,
                        height - 2 * router_bit,
                        depth,
                        )

                if row == 0:
                    FreeCAD.Console.PrintMessage(f"Bottom Panel: {col}, {row}\n")
                    body = assembly.getObject("Frame_Bottom")
                    corners = []
                    corners.append((upright_positions[col][2] + router_bearing, outer_rail_width + router_bearing))
                    corners.append((upright_positions[col + 1][0] - router_bearing, outer_rail_width + router_bearing))
                    create_router_corners(
                        doc,
                        body,
                        depth,
                        router_bit,
                        corners
                    )

                    # top of Frame_Bottom
                    place_x = upright_positions[col][2] + router_bearing
                    place_z = outer_rail_width - step_size
                    create_router_edge(
                        doc,
                        body,
                        place_x,
                        place_z,
                        length - 2 * router_bit,
                        step_size,
                        depth,
                        )

                    if row_count > 1:
                        body = assembly.getObject(f"Rail_{row + 2}")
                        corners = []
                        corners.append((upright_positions[col][2] + router_bearing, - router_bearing))
                        corners.append((upright_positions[col + 1][0] - router_bearing, - router_bearing))
                        create_router_corners(
                            doc,
                            body,
                            depth,
                            router_bit,
                            corners
                        )

                        # bottom of rail
                        place_x = upright_positions[col][2] + router_bearing
                        place_z = 0
                        create_router_edge(
                            doc,
                            body,
                            place_x,
                            place_z,
                            length - 2 * router_bit,
                            step_size,
                            depth,
                            )


                if row == row_count - 1:
                    FreeCAD.Console.PrintMessage(f"Top Panel: {col}, {row}\n")
                    body = assembly.getObject("Frame_Top")
                    corners = []
                    corners.append((upright_positions[col][2] + router_bearing, - router_bearing))
                    corners.append((upright_positions[col + 1][0] - router_bearing, - router_bearing))
                    create_router_corners(
                        doc,
                        body,
                        depth,
                        router_bit,
                        corners
                    )

                    # bottom of Frame_Top
                    place_x = upright_positions[col][2] + router_bearing
                    place_z = 0
                    create_router_edge(
                        doc,
                        body,
                        place_x,
                        place_z,
                        length - 2 * router_bit,
                        step_size,
                        depth,
                        )

                    if row_count > 1:
                        body = assembly.getObject(f"Rail_{row_count}")
                        corners = []
                        corners.append((upright_positions[col][2] + router_bearing, inner_rail_width + router_bearing))
                        corners.append((upright_positions[col + 1][0] - router_bearing, inner_rail_width + router_bearing))
                        FreeCAD.Console.PrintMessage(f"Corners {corners}\n")

                        create_router_corners(
                            doc,
                            body,
                            depth,
                            router_bit,
                            corners
                        )

                        # top of rail
                        place_x = upright_positions[col][2] + router_bearing
                        place_z = inner_rail_width - step_size
                        create_router_edge(
                            doc,
                            body,
                            place_x,
                            place_z,
                            length - 2 * router_bit,
                            step_size,
                            depth,
                            )


                if row > 0 and row < row_count - 1:
                    FreeCAD.Console.PrintMessage(f"Inter Panel Rail: {col}, {row}\n")


                    body = assembly.getObject(f"Rail_{row + 1}")
                    corners = []
                    corners.append((upright_positions[col][2] + router_bearing, inner_rail_width + router_bearing))
                    corners.append((upright_positions[col + 1][0] - router_bearing, inner_rail_width + router_bearing))

                    FreeCAD.Console.PrintMessage(f"Rail Name: Rail_{row + 1}\n")
                    FreeCAD.Console.PrintMessage(f"Corners {corners}\n")
                    create_router_corners(
                        doc,
                        body,
                        depth,
                        router_bit,
                        corners
                    )

                    # top side of rail
                    place_x = upright_positions[col][2] + router_bearing
                    place_z = inner_rail_width - step_size
                    create_router_edge(
                        doc,
                        body,
                        place_x,
                        place_z,
                        length - 2 * router_bit,
                        step_size,
                        depth,
                        )

                    body = assembly.getObject(f"Rail_{row + 2}")
                    corners = []
                    corners.append((upright_positions[col][2] + router_bearing, - router_bearing))
                    corners.append((upright_positions[col + 1][0] - router_bearing, - router_bearing))
                    FreeCAD.Console.PrintMessage(f"Rail Name: Rail_{row + 2}\n")
                    FreeCAD.Console.PrintMessage(f"Corners {corners}\n")
                    create_router_corners(
                        doc,
                        body,
                        depth,
                        router_bit,
                        corners
                    )

                    # bottom side of rail
                    place_x = upright_positions[col][2] + router_bearing
                    place_z = 0
                    create_router_edge(
                        doc,
                        body,
                        place_x,
                        place_z,
                        length - 2 * router_bit,
                        step_size,
                        depth,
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


def create_router_corners(
    doc,
    body,
    depth,
    router_bit,
    corners
    ):
    """Accept a list of positions and create a circular pocket for each"""
    FreeCAD.Console.PrintMessage(f"create_router_corners {body.Name}\n")


    for cyl_x, cyl_z in corners:
        cylinder = doc.addObject("PartDesign::SubtractiveCylinder", f"Router_Corner_{body.Name}")
        FreeCAD.Console.PrintMessage(f"Cylinder position {cyl_x},{depth},{cyl_z}\n")

        cylinder.Radius = router_bit
        cylinder.Height = depth
        cylinder.Placement.Base.x = cyl_x
        cylinder.Placement.Base.y = depth
        cylinder.Placement.Base.z = cyl_z


        rotation = FreeCAD.Rotation(0,0,90)                         # here example with Euler angle Yaw(Z), Pitch (Y), Roll (X)
        centre = FreeCAD.Vector(0, 0, 0)                            # central point of cylinder
        position = cylinder.Placement.Base                          # position point of cylinder
        placement = FreeCAD.Placement(position,rotation,centre)     # make a new Placement object
        cylinder.Placement = placement                              # spin the cylinder


        body.addObject(cylinder)

def create_router_edge(
    doc,
    body,
    place_x,
    place_z,
    length,
    height,
    depth,
    ):
    """Create the edge route that joins the corner routes"""

    box = doc.addObject("PartDesign::SubtractiveBox", f"Panel Pocket {body.Name}")
    box.Length = length
    box.Height = height
    box.Width = depth
    box.Placement.Base.x = place_x
    box.Placement.Base.z = place_z
    box.Placement.Base.y = 0
    FreeCAD.Console.PrintMessage(f"Create pocket in body: {body.Name}\n")
    body.addObject(box)







def create_panel(
        doc,
        assembly,
        row,
        col,
        length,
        height,
        depth,
        router_bit,
        place_x,
        place_z
    ):
        body = doc.addObject("PartDesign::Body", f"Panel_{row}_{col}")
        panel = doc.addObject("PartDesign::AdditiveBox", body.Label)
        panel.Length = length
        panel.Height = height
        panel.Width = depth
        body.addObject(panel)
        assembly.addObject(body)


        edges = [2,3,17,15]
        for i, edge in enumerate(edges):

            fillet = doc.addObject("PartDesign::Fillet", f"{panel.Label}_Fillet_{i}")
            fillet.Base = (panel, f"Edge{edge}")
            fillet.Radius = router_bit

            body.addObject(fillet)

        panel.Placement.Base.x = place_x
        panel.Placement.Base.z = place_z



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
    lap_grid(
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
