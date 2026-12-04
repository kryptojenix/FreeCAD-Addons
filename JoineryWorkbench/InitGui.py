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

class Joinery(Workbench):

    MenuText = "Joinery Workbench"
    ToolTip = "Create an object with one of several types of joinery"
    # AI: ladder icon by CoPilot
    Icon = """
    /* XPM */
    static char * lap_grid_xpm[] = {
    "16 16 3 1",
    ". c None",
    "X c #4A4A4A",
    "+ c #D98B2B",
    ".XXXXXXXXXXXXX..",
    ".X...+...+...X..",
    ".X...+...+...X..",
    ".X+++++++++++X..",
    ".X...+...+...X..",
    ".X...+...+...X..",
    ".X+++++++++++X..",
    ".X...+...+...X..",
    ".X...+...+...X..",
    ".X+++++++++++X..",
    ".X...+...+...X..",
    ".X...+...+...X..",
    ".X+++++++++++X..",
    ".X...+...+...X..",
    ".X...+...+...X..",
    ".XXXXXXXXXXXXX.."
    };
  """

    def Initialize(self):
        """This function is executed when the workbench is first activated.
        It is executed once in a FreeCAD session followed by the Activated function.
        """
        self.list = ["Create_Lap_Grid", "Create_Mitre_Frame"]
        self.appendToolbar("Joinery Commands", self.list)
        self.appendMenu("Joinery Workbench", self.list)
        self.appendMenu(["Tools", "Lap Grid"], self.list)

    def Activated(self):
        """This function is executed whenever the workbench is activated"""
        FreeCAD.Console.PrintMessage("Joinery Workbench has been activated\n")

    def Deactivated(self):
        """This function is executed whenever the workbench is deactivated"""
        FreeCAD.Console.PrintMessage("deactivated Joinery Workbench\n")


    def ContextMenu(self, recipient):
        """This function is executed whenever the user right-clicks on screen"""
        # "recipient" will be either "view" or "tree"
        self.appendContextMenu("My commands", self.list) # add commands to the context menu

    def GetClassName(self):
        # This function is mandatory if this is a full Python workbench
        # This is not a template, the returned string should be exactly "Gui::PythonWorkbench"
        return "Gui::PythonWorkbench"

Gui.addWorkbench(Joinery())

class MitreFrame:
    """Create a frame or open box with mitre joints"""

    def GetResources(self):
        from pathlib import Path
        BASE_PATH = "~/.local/share/FreeCAD/v1-1/Mod/JoineryWorkbench/"
        # Path to the icon
        icon_path = Path(BASE_PATH, "Resources", "icons", "mitre_frame.svg").__str__()
        print(f"Icon Path: {icon_path}")
        return {"Pixmap"  : icon_path, # the name of a svg file available in the resources
                "Accel"   : "Shift+M", # a default shortcut (optional)
                "MenuText": "Start Mitre Frame",
                "ToolTip" : "Create a frame or open box with mitre joints"}

    def Activated(self):
        """Bring up the Joinery dialog"""
        from MitreFrame import mitre_frame
        doc = FreeCAD.ActiveDocument
        try:
            #  get input
            settings = self.input()
            if settings is None:
                return
            (
                overall_width,
                overall_height,
                thickness,
                depth,

            ) = settings
            # Create the part
            mitre_frame(
                doc,
                overall_width,
                overall_height,
                thickness,
                depth
            )

            # either the dialog is closed or a frame has been generated
            return
        except Exception as e:
            FreeCAD.Console.PrintMessage(f"Error running mitre_frame: {e}\n")
            raise

    def IsActive(self):
        """Here you can define if the command must be active or not (greyed) if certain conditions
        are met or not. This function is optional."""
        return True

    def input(self):
        from PySide import QtGui
        from LapGrid import calc_centres
        dialog = QtGui.QDialog()
        dialog.setWindowTitle("Mitre Frame")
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
            ("overall_height", "Height", 300.0, 0.01, 1000000.0, 2),
            ("overall_width", "Width", 200.0, 0.01, 1000000.0, 2),
        ])
        material = add_group("Material", [
            ("thickness", "Frame Thickness", 15.0, 0.01, 1000000.0, 2),
            ("frame_depth", "Frame Depth", 50.0, 0.01, 1000000.0, 2),
        ])


        buttons = QtGui.QDialogButtonBox(
            QtGui.QDialogButtonBox.Ok | QtGui.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QtGui.QDialog.Accepted:
            return None


        overall_height = dimensions["overall_height"].value()
        overall_width = dimensions["overall_width"].value()

        thickness = material["thickness"].value()
        depth = material["frame_depth"].value()

        return(
            overall_width,
            overall_height,
            thickness,
            depth
        )

class LapGrid:
    """Create a frame from half-lap and cross-lap joints"""

    def GetResources(self):
        from pathlib import Path
        BASE_PATH = "~/.local/share/FreeCAD/v1-1/Mod/JoineryWorkbench/"
        # Path to the icon
        icon_path = Path(BASE_PATH, "Resources", "icons", "lap_grid.svg").__str__()
        print(f"Icon Path: {icon_path}")
        return {"Pixmap"  : icon_path, # the name of a svg file available in the resources
                "Accel"   : "Shift+L", # a default shortcut (optional)
                "MenuText": "Start Lap Grid",
                "ToolTip" : "Create a frame from half-lap and cross-lap joints"}

    def Activated(self):
        """Bring up the Joinery dialog"""
        from LapGrid import lap_grid

        doc = FreeCAD.ActiveDocument
        try:
            #  get input
            settings = self.input()
            if settings is None:
                return
            (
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
            ) = settings

            # Create the part
            lap_grid(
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
            )

            # either the dialog is closed or a frame has been generated
            return
        except Exception as e:
            FreeCAD.Console.PrintMessage(f"Error running lap_grid: {e}\n")
            raise


    def IsActive(self):
        """Here you can define if the command must be active or not (greyed) if certain conditions
        are met or not. This function is optional."""
        return True

    def input(self):
        from PySide import QtGui
        from LapGrid import calc_centres
        dialog = QtGui.QDialog()
        dialog.setWindowTitle("Lap Grid")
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
        outer_frame = add_group("Outer Frame", [
            ("thickness", "Outer frame thickness", 30.0, 0.01, 1000000.0, 2),
            ("upright_width", "Upright Width", 50.0, 0.01, 1000000.0, 2),
            ("rail_width", "Rail Width", 30.0, 0.01, 1000000.0, 2),


        ])

        inner_frame = add_group("Inner Frame", [
            ("thickness", "Thickness", 15.0, 0.01, 1000000.0, 2),
            ("upright_width", "Upright Width", 30.0, 0.01, 1000000.0, 2),
            ("inter_uprights", "Intermediate uprights", 1, 0, 9, 0),
            ("rail_width", "Rail Width", 30.0, 0.01, 1000000.0, 2),
            ("inter_rails", "Intermediate rails", 1, 0, 9, 0),\

        ])

        joinery_group = QtGui.QGroupBox("Joinery")
        joinery_form = QtGui.QFormLayout(joinery_group)

        outer_placement = QtGui.QComboBox(currentText = "Test")

        outer_placement.addItems(["Upright", "Rail"])
        outer_placement.setCurrentIndex(0)
        joinery_form.addRow("Outer Front Face", outer_placement)


        inner_placement = QtGui.QComboBox()
        inner_placement.addItems(["Upright", "Rail"])
        inner_placement.setCurrentIndex(1)
        joinery_form.addRow("Inner Front Face", inner_placement)



        layout.addWidget(joinery_group)





        buttons = QtGui.QDialogButtonBox(
            QtGui.QDialogButtonBox.Ok | QtGui.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QtGui.QDialog.Accepted:
            return None

        overall_height = dimensions["overall_height"].value()
        overall_width = dimensions["overall_width"].value()
        overall_depth = dimensions["overall_depth"].value()

        outer_thickness = outer_frame["thickness"].value()
        outer_upright_width = outer_frame["upright_width"].value()
        outer_rail_width = outer_frame["rail_width"].value()


        inner_thickness = inner_frame["thickness"].value()
        inner_upright_width = inner_frame["upright_width"].value()
        inner_rail_width = inner_frame["rail_width"].value()
        inter_rails = int(inner_frame["inter_rails"].value())
        inter_uprights = int(inner_frame["inter_uprights"].value())

        outer_front = outer_placement.currentText()
        inner_front = inner_placement.currentText()
        # pySide6.QtWidgets.QComboBox.__init__(parent: PySide6.QtWidgets.QWidget | None = None, *, editable: bool | None = None, count: int | None = None, currentText: str | None = None, currentIndex: int | None = None, currentData: Any | None = None, maxVisibleItems: int | None = None, maxCount: int | None = None, insertPolicy: PySide6.QtWidgets.QComboBox.InsertPolicy | None = None, sizeAdjustPolicy: PySide6.QtWidgets.QComboBox.SizeAdjustPolicy | None = None, minimumContentsLength: int | None = None, iconSize: PySide6.QtCore.QSize | None = None, placeholderText: str | None = None, duplicatesEnabled: bool | None = None, frame: bool | None = None, modelColumn: int | None = None, labelDrawingMode: PySide6.QtWidgets.QComboBox.LabelDrawingMode | None = None)


        if outer_thickness < inner_thickness:
            raise ValueError(
                "Outer frame thickness must be at least the inner member thickness"
            )

        # Derived values
        upright_centres = calc_centres(inter_uprights, inner_upright_width, outer_upright_width, overall_width)
        # FreeCAD.Console.PrintMessage(f"Upright Centres: {upright_centres}\n")
        rail_centres = calc_centres(inter_rails, inner_rail_width, outer_rail_width, overall_height)

        # if inset:
        #     inset_width = overall_width - 2 * upright_thickness
        #
        # upright_space = overall_width - (2 + inter_uprights) * upright_width
        # upright_space = upright_space / (1 + inter_uprights)
        # FreeCAD.Console.PrintMessage(f"Upright Spacing: {upright_space}\n")


        return (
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
        )

Gui.addCommand("Create_Lap_Grid", LapGrid())
Gui.addCommand("Create_Mitre_Frame", MitreFrame())
