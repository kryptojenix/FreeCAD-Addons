########################################################################
#  Adapted from: https://wiki.freecad.org/Workbench_creation
#  Copyright 2015 Shai Seger <shaise at gmail dot com>
########################################################################
#  InitGui.py
#
#  Copyright (c) 2026 Ben Cox  kryptojenix@protonmail.com
#
#  This program is free software; you can redistribute it and/or
#  modify it under the terms of the GNU Lesser General Public
#  License as published by the Free Software Foundation; either
#  version 2 of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU Lesser General Public
#  License along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
#  MA 02110-1301, USA.
#
#
########################################################################



import FreeCAD
from FreeCADGui import Workbench


Gui = FreeCAD.Gui

class GridFramerWorkbench(Workbench):

    MenuText = "Grid Framer"
    ToolTip = "Create a rebate joined grid frame up to 3 x 3"
    # AI: ladder icon by CoPilot
    Icon = """
    /* XPM */
    static char * ladder_xpm[] = {
    "16 16 3 1",
    ". c None",
    "X c #4A4A4A",
    "+ c #D98B2B",
    "................",
    "...X........X...",
    "...X........X...",
    "...X++++++++X...",
    "...X........X...",
    "...X........X...",
    "...X++++++++X...",
    "...X........X...",
    "...X........X...",
    "...X++++++++X...",
    "...X........X...",
    "...X........X...",
    "...X++++++++X...",
    "...X........X...",
    "...X........X...",
    "...X........X..."
    };
  """

    def Initialize(self):
        """This function is executed when the workbench is first activated.
        It is executed once in a FreeCAD session followed by the Activated function.
        """
        # import GridFramer # import here all the needed files that create your FreeCAD commands

        self.list = ["Create_Grid_Frame"] # a list of command names created in the line above
        self.appendToolbar("Grid Framer Commands", self.list) # creates a new toolbar with your commands
        self.appendMenu("Grid Framer", self.list) # creates a new menu
        self.appendMenu(["Tools", "Grid Framer"], self.list) # appends a submenu to an existing menu

    def Activated(self):
        """This function is executed whenever the workbench is activated"""
        FreeCAD.Console.PrintMessage("Grid Framer has been activated\n")

    def Deactivated(self):
        """This function is executed whenever the workbench is deactivated"""
        FreeCAD.Console.PrintMessage("deactivated Grid Framer\n")


    def ContextMenu(self, recipient):
        """This function is executed whenever the user right-clicks on screen"""
        # "recipient" will be either "view" or "tree"
        self.appendContextMenu("My commands", self.list) # add commands to the context menu

    def GetClassName(self):
        # This function is mandatory if this is a full Python workbench
        # This is not a template, the returned string should be exactly "Gui::PythonWorkbench"
        return "Gui::PythonWorkbench"

Gui.addWorkbench(GridFramerWorkbench())

class CreateGridFrame():
    """starts the automatic grid framer"""

    def GetResources(self):
        from pathlib import Path
        BASE_PATH = "~/.local/share/FreeCAD/v1-1/Mod/GridFramer/"
        # Path to the icon
        icon_path = Path(BASE_PATH, "Resources", "icons", "create_grid_frame.svg").__str__()
        print(f"Icon Path: {icon_path}")
        return {"Pixmap"  : icon_path, # the name of a svg file available in the resources
                "Accel"   : "Shift+S", # a default shortcut (optional)
                "MenuText": "Grid Framer Start",
                "ToolTip" : "Create the grid frame by defining the dimensions and grid shape"}

    def Activated(self):
        """Bring up the Grid Frame dialog"""
        from GridFramer import grid_frame

        doc = FreeCAD.ActiveDocument
        try:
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
                upright_centres,
                rail_centres,
                rail_length,
            ) = self.input()

            # Create the part
            grid_frame(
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

            )

            # either the dialog is closed or a frame has been generated
            return
        except Exception as e:
            FreeCAD.Console.PrintMessage(f"Error running grid_frame: {e}\n")
            raise


    def IsActive(self):
        """Here you can define if the command must be active or not (greyed) if certain conditions
        are met or not. This function is optional."""
        return True

    def input(self):
        from PySide import QtCore, QtGui
        from GridFramer import calc_centres
        dialog = QtGui.QDialog()
        dialog.setWindowTitle("Grid Framer")
        dialog.setMinimumWidth(360)
        layout = QtGui.QVBoxLayout(dialog)

        def add_group(title, fields):
            group = QtGui.QGroupBox(title)
            form = QtGui.QFormLayout(group)
            widgets = {}
            for key, label, value, minimum, maximum, decimals in fields:
                widget = QtGui.QDoubleSpinBox()
                widget.setRange(minimum, maximum)
                widget.setDecimals(decimals)
                widget.setValue(value)
                widgets[key] = widget
                form.addRow(label, widget)
            layout.addWidget(group)
            return widgets

        dimensions = add_group("Overall Dimensions", [
            ("overall_height", "Height", 1000.0, 0.01, 1000000.0, 2),
            ("overall_width", "Width", 1000.0, 0.01, 1000000.0, 2),
            ("overall_depth", "Depth", 500.0, 0.01, 1000000.0, 2),
        ])
        uprights = add_group("Uprights", [
            ("upright_thickness", "Thickness", 15.0, 0.01, 1000000.0, 2),
            ("upright_width", "Width", 50.0, 0.01, 1000000.0, 2),
            ("inter_uprights", "Intermediate uprights", 0, 0, 9, 0),
        ])
        rails = add_group("Rails", [
            ("rail_thickness", "Thickness", 20.0, 0.01, 1000000.0, 2),
            ("rail_width", "Width", 30.0, 0.01, 1000000.0, 2),
            ("inter_rails", "Intermediate rails", 0, 0, 9, 0),
        ])
        joinery = add_group("Joinery", [
            ("rebate_depth", "Rebate depth", 10.0, 0.0, 1000000.0, 2),
            ("dowel_diam", "Dowel diameter", 5.0, 0.0, 1000000.0, 2),
        ])

        buttons = QtGui.QDialogButtonBox(
            QtGui.QDialogButtonBox.Ok | QtGui.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QtGui.QDialog.Accepted:
            raise RuntimeError("Grid Framer input cancelled")

        overall_height = dimensions["overall_height"].value()
        overall_width = dimensions["overall_width"].value()
        overall_depth = dimensions["overall_depth"].value()
        upright_thickness = uprights["upright_thickness"].value()
        upright_width = uprights["upright_width"].value()
        inter_uprights = int(uprights["inter_uprights"].value())
        rail_thickness = rails["rail_thickness"].value()
        rail_width = rails["rail_width"].value()
        inter_rails = int(rails["inter_rails"].value())
        rebate_depth = joinery["rebate_depth"].value()
        dowel_diam = joinery["dowel_diam"].value()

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

        # upright_centres = [
        #     overall_width * (i + 1) / (inter_uprights + 1)
        #     for i in range(inter_uprights)
        # ]
        # rail_centres = [
        #     overall_height * (i + 1) / (inter_rails + 1)
        #     for i in range(inter_rails)
        # ]
        # rail_length = overall_width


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
            upright_centres,
            rail_centres,
            rail_length,
        )

Gui.addCommand("Create_Grid_Frame", CreateGridFrame())
