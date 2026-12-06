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
        from PySide import QtWidgets


        dialog = QtWidgets.QDialog()
        dialog.setWindowTitle("Mitre Frame")
        dialog.setMinimumWidth(360)
        layout = QtWidgets.QVBoxLayout(dialog)

        def add_group(title, fields):
            group = QtWidgets.QGroupBox(title)
            form = QtWidgets.QFormLayout(group)
            widgets = {}
            for key, label, value, minimum, maximum, decimals in fields:
                widget = QtWidgets.QDoubleSpinBox()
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


        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QtWidgets.QDialog.Accepted:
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
        if doc is None:
            doc = FreeCAD.newDocument("New Lap Grid")
        else:
            print(f"Existing document: {doc.Name}")


        try:
            #  get input
            settings = self.input()
            if settings is None:
                return
            (
                overall_height,
                overall_width,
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
                overall_height,
                overall_width,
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



    def outer_update(self):
        """Method triggered outer frame inputs are changed"""
        input_values = [
            self.outer_frame["overall_height"].value(),
            self.outer_frame["overall_width"].value(),
            self.outer_frame["thickness"].value(),
            self.outer_frame["upright_width"].value(),
            self.outer_frame["rail_width"].value()

        ]
        FreeCAD.Console.PrintMessage(f"Input Update Trigger: {input_values}\n")

    def update_upright_positions(self, value):
        """Process any update trigger that needs to rebuild the upright position form"""
        from PySide6 import QtWidgets
        FreeCAD.Console.PrintMessage(f"Upright Positions Trigger: {value}\n")
        self.delete_widgets(self.upright_positions_group, [QtWidgets.QDoubleSpinBox, QtWidgets.QLabel])
        self.rebuild_upright_positions()

        # from PySide6 import QtCore
#         if value==QtCore.Qt.CheckState.Unchecked:
#             FreeCAD.Console.PrintMessage("Upright Positions Unlocked\n")
#             # read the form widgets
#             FreeCAD.Console.PrintMessage(f"Position Widgets: {self.uprights_form}\n")
#
#         elif value==QtCore.Qt.CheckState.Checked:
#             FreeCAD.Console.PrintMessage("Upright Positions Locked\n")
#
#         elif value==QtCore.Qt.CheckState.PartiallyChecked:
#             FreeCAD.Console.PrintMessage("Upright Positions Partially Locked\n")
#
#         elif value=="Centre" or value=="Start" or value=="End":
#             FreeCAD.Console.PrintMessage(f"Upright Positions changed to: {value}")


    def update_rail_lock(self, value):
        FreeCAD.Console.PrintMessage(f"Rail Spacing Lock Trigger: {value}\n")

    def inner_update(self, value):
        FreeCAD.Console.PrintMessage(f"Inner Update Trigger: {value}\n")

    def calc_upright_positions(self):
        return self.inter_dimensions(
            self.upright_centres,
            self.upright_reference.currentText(),
            self.inner_frame["upright_width"].value()
        )

    def calc_rail_positions(self):
        return self.inter_dimensions(
            self.rail_centres,
            self.rail_reference.currentText(),
            self.inner_frame["rail_width"].value()
        )



    def input(self):
        from PySide6 import QtWidgets
        from PySide6 import QtCore
        from LapGrid import calc_centres

        # # FIXME: temporary hack for the centre spacing lock function
        # self.upright_centres = []
        # self.rail_centres = []

        dialog = QtWidgets.QDialog()
        dialog.setWindowTitle("Lap Grid")
        dialog.setMinimumWidth(360)
        layout = QtWidgets.QVBoxLayout(dialog)

        # ------------------------------------------------------ #
        def add_input(form, fields):
            widgets = {}
            for key, label, value, minimum, maximum, decimals in fields:
                widget = QtWidgets.QDoubleSpinBox()
                widget.setRange(minimum, maximum)
                widget.setDecimals(decimals)
                widget.setValue(value)
                widget.valueChanged.connect(self.outer_update)
                widgets[key] = widget
                form.addRow(label, widget)

            return widgets



        def build_uprights_interface():
            """TODO: this should be an update method"""

        def build_rails_interface():
            """TODO: this should be an update method"""



        # ------------------------------------------------------ #
        self.outer_group = QtWidgets.QGroupBox("Outer Frame")
        self.outer_form = QtWidgets.QFormLayout(self.outer_group)
        self.outer_frame = add_input(self.outer_form, [
            ("overall_height", "Height", 1000.0, 0.01, 1000000.0, 2),
            ("overall_width", "Width", 1000.0, 0.01, 1000000.0, 2),
            ("thickness", "Outer frame thickness", 30.0, 0.01, 1000000.0, 2),
            ("upright_width", "Upright Width", 50.0, 0.01, 1000000.0, 2),
            ("rail_width", "Rail Width", 30.0, 0.01, 1000000.0, 2),
        ])

        # ------------------------------------------------------ #
        self.inner_group = QtWidgets.QGroupBox("Inner Frame")
        self.inner_form = QtWidgets.QFormLayout(self.inner_group)
        self.inner_frame = add_input(self.inner_form, [
            ("thickness", "Thickness", 15.0, 0.01, 1000000.0, 2),
            ("upright_width", "Upright Width", 30.0, 0.01, 1000000.0, 2),
            ("rail_width", "Rail Width", 30.0, 0.01, 1000000.0, 2),

        ])

        # ------------------------------------------------------ #
        self.joinery_group = QtWidgets.QGroupBox("Joinery")
        self.joinery_form = QtWidgets.QFormLayout(self.joinery_group)

        self.outer_placement = QtWidgets.QComboBox(currentText = "Test")
        self.outer_placement.addItems(["Upright", "Rail"])
        self.outer_placement.setCurrentIndex(0)
        self.joinery_form.addRow("Outer Front Face", self.outer_placement)

        self.inner_placement = QtWidgets.QComboBox()
        self.inner_placement.addItems(["Upright", "Rail"])
        self.inner_placement.setCurrentIndex(1)
        self.joinery_form.addRow("Inner Front Face", self.inner_placement)

        # ------------------------------------------------------ #
        self.uprights_group = QtWidgets.QGroupBox("Upright Options")
        self.uprights_form = QtWidgets.QFormLayout(self.uprights_group)


        self.upright_qty = QtWidgets.QDoubleSpinBox()
        self.upright_qty.setRange(0, 9)
        self.upright_qty.setDecimals(0)
        self.upright_qty.setValue(1)
        self.upright_qty.valueChanged.connect(self.update_upright_positions)
        self.uprights_form.addRow("Intermediate Uprights", self.upright_qty)


        self.upright_spacing_lock = QtWidgets.QCheckBox()
        self.upright_spacing_lock.setCheckState(QtCore.Qt.CheckState.Checked)
        self.upright_spacing_lock.setText("🔓")
        self.upright_spacing_lock.checkStateChanged.connect(self.update_upright_positions)

        self.upright_reference = QtWidgets.QComboBox(currentText = "Test")
        self.upright_reference.addItems(["Start", "Centre", "End"])
        self.upright_reference.setCurrentIndex(0)
        self.upright_reference.currentTextChanged.connect(self.update_upright_positions)

        self.uprights_form.addRow("Dimension Reference", self.upright_reference)
        self.uprights_form.addRow("Equal Upright Spacing", self.upright_spacing_lock)


        self.upright_positions_group = QtWidgets.QGroupBox("Upright Positions")
        self.upright_positions_form = QtWidgets.QFormLayout(self.upright_positions_group)
        # calculate initial values for centres
        self.upright_centres = calc_centres(int(self.upright_qty.value()), self.inner_frame["upright_width"].value(), self.outer_frame["upright_width"].value(),self.outer_frame["overall_width"].value())
        upright_positions = self.calc_upright_positions()
        self.build_position_form(
            upright_positions,
            self.upright_reference.currentText(),
            self.upright_positions_form,
            self.upright_spacing_lock.isChecked(),
            "Upright",
            self.upright_positions_group
        )

        # ------------------------------------------------------ #
        self.rails_group = QtWidgets.QGroupBox("Rail Options")
        self.rails_form = QtWidgets.QFormLayout(self.rails_group)

        self.rail_positions_group = QtWidgets.QGroupBox("Rail Positions")
        self.rail_positions_form = QtWidgets.QFormLayout(self.rail_positions_group)

        self.rail_qty = QtWidgets.QDoubleSpinBox()
        self.rail_qty.setRange(0, 9)
        self.rail_qty.setDecimals(0)
        self.rail_qty.setValue(1)
        self.rail_qty.valueChanged.connect(self.inner_update)
        self.rails_form.addRow("Intermediate Rails", self.rail_qty)

        self.rail_spacing_lock = QtWidgets.QCheckBox()
        self.rail_spacing_lock.setCheckState(QtCore.Qt.CheckState.Checked)
        self.rail_spacing_lock.setText("🔓")
        self.rail_spacing_lock.checkStateChanged.connect(self.update_rail_lock)
        self.rail_reference = QtWidgets.QComboBox(currentText = "Test")
        self.rail_reference.addItems(["Start", "Centre", "End"])
        self.rail_reference.setCurrentIndex(1)
        self.rail_reference.currentTextChanged.connect(self.inner_update)
        self.rails_form.addRow("Dimension Reference", self.rail_reference)
        self.rails_form.addRow("Equal Rail Spacing", self.rail_spacing_lock)
        self.rail_centres = calc_centres(int(self.rail_qty.value()), self.inner_frame["rail_width"].value(), self.outer_frame["rail_width"].value(),self.outer_frame["overall_height"].value())

        rail_positions = self.calc_rail_positions()
        self.build_position_form(
            rail_positions,
            self.rail_reference.currentText(),
            self.rail_positions_form,
            self.rail_spacing_lock.isChecked(),
            "Rail",
            self.rails_group
        )

        # ------------------------------------------------------ #
        # Value Error Checking
        if self.outer_frame["thickness"].value() < self.inner_frame["thickness"].value():
            raise ValueError(
                "Outer frame thickness must be at least the inner member thickness"
            )


        # ------------------------------------------------------ #

        layout.addWidget(self.outer_group)
        layout.addWidget(self.inner_group)
        layout.addWidget(self.joinery_group)
        layout.addWidget(self.uprights_group)
        layout.addWidget(self.upright_positions_group)
        layout.addWidget(self.rails_group)
        layout.addWidget(self.rail_positions_group)



        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QtWidgets.QDialog.Accepted:
            return None
        return (
            self.outer_frame["overall_height"].value(),
            self.outer_frame["overall_width"].value(),
            self.outer_frame["thickness"].value(),
            self.outer_frame["upright_width"].value(),
            self.outer_frame["rail_width"].value(),

            self.inner_frame["thickness"].value(),
            self.inner_frame["upright_width"].value(),
            self.inner_frame["rail_width"].value(),
            int(self.rail_qty.value()),
            int(self.upright_qty.value()),

            self.inner_placement.currentText(),
            self.outer_placement.currentText(),

            self.upright_centres,
            self.rail_centres,
        )

    def build_position_form(self, positions, reference, form, locked, label, parent):

        from PySide6 import QtWidgets

        widgets = {}
        for i, position in enumerate(positions):
            widget = QtWidgets.QDoubleSpinBox()
            # FIXME: min and max based on all of the variables
            minimum = 0 #positions[i-1]
            maximum = 1000 #positions[i+1]
            label = f"{label} {i} {reference}"
            widget.setParent(parent)
            widget.setRange(minimum, maximum)
            widget.setDecimals(1)
            widget.setValue(position)
            widget.setDisabled(locked)
            form.addRow(label, widget)
            widgets[i]=widget
        return widgets

    def rebuild_upright_positions(self):
        # calculate the new positions
        upright_positions = self.calc_upright_positions()
        self.build_position_form(
            upright_positions,
            self.upright_reference.currentText(),
            self.upright_positions_form,
            self.upright_spacing_lock.isChecked(),
            "Upright",
            self.upright_positions_group
        )

    def delete_widgets(self, group, widget_types):
        for widget_type in widget_types:
            widgets = group.findChildren(widget_type)
            FreeCAD.Console.PrintMessage(f"Position Widgets: {widgets}\n")
            for widget in widgets:
                widget.deleteLater()

    def inter_dimensions(self, centres, reference, width):
        """ Returns the dimensions for inter rails or uprights
            with either start, centre or end dimension
        """
        FreeCAD.Console.PrintMessage(f"Original Centres: {centres}")

        positions = centres[1:-1]
        for i, position in enumerate(positions):
            if reference == "Start":
                positions[i] = position - width / 2
            elif reference == "End":
                positions[i] = position + width / 2
            else:
                pass
        FreeCAD.Console.PrintMessage(f"Modified positions: {positions}")
        return positions



Gui.addCommand("Create_Lap_Grid", LapGrid())
Gui.addCommand("Create_Mitre_Frame", MitreFrame())
