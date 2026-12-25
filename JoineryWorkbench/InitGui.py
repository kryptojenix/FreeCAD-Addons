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



from logging import raiseExceptions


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
                inner_front,
                outer_front,
                upright_centres,
                rail_centres,
                panels,
                router_bit,
                router_bearing,
                router_depth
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

                inner_front,
                outer_front,

                upright_centres,
                rail_centres,
                panels,
                router_bit,
                router_bearing,
                router_depth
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

    def update_centres(self, value):
        """Re-calculate everthing when the outer frame inputs are changed"""
        from LapGrid import calc_centres
        FreeCAD.Console.PrintMessage(f"outer_update: {value}\n")

        self.upright_centres = calc_centres(int(self.upright_qty.value()), self.outer_upright_width.value(),self.overall_width.value())
        self.rail_centres = calc_centres(int(self.rail_qty.value()), self.outer_rail_width.value(),self.overall_height.value())

        self.update_upright_positions()
        self.update_rail_positions()

    def update_upright_qty(self):
        """Calc new centres when the number of uprights changes, then update inter positions"""
        from LapGrid import calc_centres
        FreeCAD.Console.PrintMessage("update_upright_qty\n")
        self.update_panels_array()
        self.upright_centres = calc_centres(int(self.upright_qty.value()), self.outer_upright_width.value(),self.overall_width.value())
        self.update_upright_positions()
        self.update_panel_preview()

    def update_rail_qty(self, value):
        """Calc new centres when the number of rails changes, then update inter positions"""
        from LapGrid import calc_centres
        FreeCAD.Console.PrintMessage(f"update_rail_qty: {value}\n")
        self.update_panels_array()
        self.rail_centres = calc_centres(int(self.rail_qty.value()), self.outer_rail_width.value(),self.overall_height.value())
        self.update_rail_positions()
        self.update_panel_preview()

    def update_upright_positions(self):
        """Process any update trigger that needs to rebuild the upright position form"""
        from PySide6 import QtWidgets
        FreeCAD.Console.PrintMessage("update_upright_positions\n")
        self.delete_widgets(self.upright_positions_group, [QtWidgets.QDoubleSpinBox, QtWidgets.QLabel])
        self.build_position_form(
            self.upright_reference.currentText(),
            self.upright_positions_form,
            "Upright"
        )

    def update_rail_positions(self):
        """Process any update trigger that needs to rebuild the rail position form"""
        from PySide6 import QtWidgets
        FreeCAD.Console.PrintMessage("update_rail_positions\n")
        self.delete_widgets(self.rail_positions_group, [QtWidgets.QDoubleSpinBox, QtWidgets.QLabel])
        self.build_position_form(
            self.rail_reference.currentText(),
            self.rail_positions_form,
            "Rail",
        )

    def update_upright_centres(self, value, index, reference):
        """Triggered when the upright position is changed manually"""
        FreeCAD.Console.PrintMessage(f"update_upright_centres {value}@{reference}\n")
        match(reference):
            case "Centre":
                centre = value
            case "Start":
                centre = value + self.inner_upright_width.value()/2
            case "End":
                centre = value - self.inner_upright_width.value()/2
            case _:
                raise ValueError(f"update_upright_centres has invalid reference: {reference}")
        self.upright_centres[index] = centre
        FreeCAD.Console.PrintMessage(f"New Upright Centres: {self.upright_centres}\n")

    def update_rail_centres(self, value, index, reference):
        """Triggered when the rail position is changed manually"""
        FreeCAD.Console.PrintMessage(f"update_rail_centres {value}@{reference}\n")
        match(reference):
            case "Centre":
                centre = value
            case "Start":
                centre = value + self.inner_rail_width.value()/2
            case "End":
                centre = value - self.inner_rail_width.value()/2
            case _:
                raise ValueError(f"update_rail_centres has invalid reference: {reference}")
        self.rail_centres[index] = centre
        FreeCAD.Console.PrintMessage(f"New Rail Centres: {self.rail_centres}\n")


    def update_panel_selection(self, value, row, col):
        """Update the panels array when a checkbox is (un)checked"""
        FreeCAD.Console.PrintMessage("update_panel_selection\n")
        FreeCAD.Console.PrintMessage(f"Row {row}, Column {col}\n")
        self.panels[row][col] = not self.panels[row][col]
        FreeCAD.Console.PrintMessage(f"Panel: {self.panels[row][col]}\n")

    def update_panels_array(self):
        """Add/remove columns or rows to/from the panels array"""
        # update rows
        if self.rail_qty.value() + 1 < len(self.panels):
            # remove the last row
            self.panels.pop()
        elif self.rail_qty.value() + 1 > len(self.panels):
            # add a row of panels
            new_row = []
            for i in range(len(self.panels[0])):
                new_row.append(True)
            self.panels.append(new_row)
        else:
            FreeCAD.Console.PrintMessage("Rows haven't changed\n")
        # update columns
        if self.upright_qty.value() + 1 != len(self.panels[0]):
            for i in range(len(self.panels)):
                if len(self.panels[i]) > self.upright_qty.value() + 1:
                    # remove the last value (column)
                    self.panels[i].pop()
                else:
                    # add a column of panels
                    self.panels[i].append(True)
        else:
            FreeCAD.Console.PrintMessage("Columns haven't changed\n")
        FreeCAD.Console.PrintMessage(f"Updated Panels: {self.panels}\n")

    def update_panel_preview(self):
        from PySide6 import QtWidgets
        FreeCAD.Console.PrintMessage("update_panel_layout\n")
        self.delete_widgets(self.panel_selection_group, [QtWidgets.QCheckBox, QtWidgets.QTableWidget])
        self.build_preview_form(self.panel_selection_form)


    def upright_positions(self):
        """Wrapper for inter_positions"""
        FreeCAD.Console.PrintMessage("upright_positions\n")
        return self.inter_positions(
            self.upright_centres,
            self.inner_upright_width.value()
        )

    def rail_positions(self):
        """Wrapper for inter_positions"""
        FreeCAD.Console.PrintMessage("rail_positions\n")
        return self.inter_positions(
            self.rail_centres,
            self.inner_rail_width.value()
        )

    def inter_positions(self, centres, width):
        """Returns a matrix [[start, centre, end], [...]] positions for inter rails or uprights"""
        FreeCAD.Console.PrintMessage("inter_positions\n")
        positions = centres[1:-1]
        for i, position in enumerate(positions):
            positions[i] = [position - width / 2, position, position + width / 2]
        FreeCAD.Console.PrintMessage(f"Inter Positions: {positions}\n\n")
        return positions

    def get_reference_positions(self, positions, reference):
        """Take the result of inter_positions and return the nth element of each part"""
        FreeCAD.Console.PrintMessage("get_reference_positions\n")
        FreeCAD.Console.PrintMessage(f"Centres: {positions}\n")
        index = 0 if reference == "Start" else 2 if reference == "End" else 1
        reference_positions = []
        for position in positions:
            FreeCAD.Console.PrintMessage(f"Position: {position}\n")
            reference_positions.append(position[index])
        return reference_positions

    def input(self):
        from PySide6 import QtWidgets
        from PySide6 import QtCore
        from LapGrid import calc_centres
        FreeCAD.Console.PrintMessage("input\n")


        def add_input(form, label, value, minimum, maximum, decimals):
            """Return a standard numerical input widget"""
            widget = QtWidgets.QDoubleSpinBox()
            widget.setRange(minimum, maximum)
            widget.setDecimals(decimals)
            widget.setValue(value)
            form.addRow(label, widget)
            return widget



        # ------------------------------------------------------ #
        #                Outer Frame Input                       #
        # ------------------------------------------------------ #
        self.outer_group = QtWidgets.QGroupBox("Outer Frame")
        self.outer_form = QtWidgets.QFormLayout(self.outer_group)

        self.overall_height =  add_input(self.outer_form, "Height", 500.0, 0.01, 1000000.0, 2)
        self.overall_height.valueChanged.connect(self.update_centres)

        self.overall_width = add_input(self.outer_form, "Width", 1000.0, 0.01, 1000000.0, 2)
        self.overall_width.valueChanged.connect(self.update_centres)

        self.outer_thickness = add_input(self.outer_form, "Outer frame thickness", 30.0, 0.01, 1000000.0, 2)
        self.outer_thickness.valueChanged.connect(self.update_centres)

        self.outer_upright_width = add_input(self.outer_form, "Upright Width", 50.0, 0.01, 1000000.0, 2)
        self.outer_upright_width.valueChanged.connect(self.update_centres)

        self.outer_rail_width = add_input(self.outer_form, "Rail Width", 40.0, 0.01, 1000000.0, 2)
        self.outer_rail_width.valueChanged.connect(self.update_centres)

        # ------------------------------------------------------ #
        #                Inner Frame Input                       #
        # ------------------------------------------------------ #
        self.inner_group = QtWidgets.QGroupBox("Inner Frame")
        self.inner_form = QtWidgets.QFormLayout(self.inner_group)

        self.inner_thickness = add_input(self.inner_form, "Thickness", 15.0, 0.01, 1000000.0, 2)
        self.inner_thickness.valueChanged.connect(self.update_centres)

        self.inner_upright_width = add_input(self.inner_form, "Upright Width", 30.0, 0.01, 1000000.0, 2)
        self.inner_upright_width.valueChanged.connect(self.update_centres)

        self.inner_rail_width = add_input(self.inner_form, "Rail Width", 30.0, 0.01, 1000000.0, 2)
        self.inner_rail_width.valueChanged.connect(self.update_centres)
        # ------------------------------------------------------ #
        #                Lap Joint Options                       #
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
        #               Uprights Input Group                     #
        # ------------------------------------------------------ #
        self.uprights_group = QtWidgets.QGroupBox("Inner Uprights")
        self.uprights_form = QtWidgets.QFormLayout(self.uprights_group)
        self.upright_positions_group = QtWidgets.QGroupBox("Inner Upright Positions")
        self.upright_positions_form = QtWidgets.QFormLayout(self.upright_positions_group)
        # ------------------------------------------------------ #
        self.upright_qty = add_input(self.uprights_form, "Intermediate Uprights", 1, 0, 99, 0)
        self.upright_qty.valueChanged.connect(self.update_upright_qty)
        # ------------------------------------------------------ #
        self.upright_spacing_lock = QtWidgets.QPushButton("🔓")
        self.upright_spacing_lock.clicked.connect(self.update_upright_positions)
        self.uprights_form.addRow("Equal Upright Spacing", self.upright_spacing_lock)
        # ------------------------------------------------------ #
        self.upright_reference = QtWidgets.QComboBox()
        self.upright_reference.addItems(["Start", "Centre", "End"])
        self.upright_reference.setCurrentIndex(1)
        self.upright_reference.currentTextChanged.connect(self.update_upright_positions)
        self.uprights_form.addRow("Dimension Reference", self.upright_reference)
        # ------------------------------------------------------ #
        self.upright_centres = calc_centres(int(self.upright_qty.value()), self.outer_upright_width.value(),self.overall_width.value())
        self.update_upright_positions()

        # ------------------------------------------------------ #
        #                 Rails Input Group                      #
        # ------------------------------------------------------ #
        self.rails_group = QtWidgets.QGroupBox("Inner Rails")
        self.rails_form = QtWidgets.QFormLayout(self.rails_group)
        self.rail_positions_group = QtWidgets.QGroupBox("Inner Rail Positions")
        self.rail_positions_form = QtWidgets.QFormLayout(self.rail_positions_group)
        # ------------------------------------------------------ #
        self.rail_qty = add_input(self.rails_form, "Intermediate Rails", 1, 0, 99, 0)
        self.rail_qty.valueChanged.connect(self.update_rail_qty)
        # ------------------------------------------------------ #
        self.rail_spacing_equal = QtWidgets.QPushButton("🔓")
        self.rail_spacing_equal.clicked.connect(self.update_rail_positions)
        self.rails_form.addRow("Equal Rail Spacing", self.rail_spacing_equal)
        # ------------------------------------------------------ #
        self.rail_reference = QtWidgets.QComboBox(currentText = "Test")
        self.rail_reference.addItems(["Start", "Centre", "End"])
        self.rail_reference.setCurrentIndex(1)
        self.rail_reference.currentTextChanged.connect(self.update_rail_positions)
        self.rails_form.addRow("Dimension Reference", self.rail_reference)
        # ------------------------------------------------------ #
        self.rail_centres = calc_centres(int(self.rail_qty.value()), self.outer_rail_width.value(),self.overall_height.value())
        self.update_rail_positions()

        # ------------------------------------------------------ #
        #                 Panels Input Group                     #
        # ------------------------------------------------------ #

        self.panels = [[True, True], [True, True]]
        self.panels_group = QtWidgets.QGroupBox("Panels")
        self.panels_form = QtWidgets.QFormLayout(self.panels_group)
        # TODO: restrict panel and router to frame dimensions
        self.panel_thickness = add_input(self.panels_form, "Panel Thickness", 4.0, 1.0, 10.0, 2)
        self.router_depth = add_input(self.panels_form, "Router Depth", 4.0, 1.0, 10.0, 2)
        self.router_bit = add_input(self.panels_form, "Router Diameter", 12.0, 5.0, 40.0, 2)
        self.router_bearing = add_input(self.panels_form, "Bearing Diameter", 5, 3.0, 5.0, 2)

        # ------------------------------------------------------ #
        self.panel_selection_group = QtWidgets.QGroupBox("Panel Selection")
        self.panel_selection_form = QtWidgets.QFormLayout(self.panel_selection_group)
        self.build_preview_form(self.panel_selection_form)
        # ------------------------------------------------------ #


        # Value Error Checking
        if self.outer_thickness.value() < self.inner_thickness.value():
            raise ValueError(
                "Outer frame thickness must be at least the inner member thickness"
            )

        # ------------------------------------------------------ #
        #                 Build Layout                           #
        # ------------------------------------------------------ #
        dialog = QtWidgets.QDialog()
        dialog.setWindowTitle("Lap Grid")
        dialog.setMinimumWidth(360)
        layout = QtWidgets.QGridLayout(dialog)

        col1 = QtWidgets.QVBoxLayout()

        col1.addWidget(self.outer_group)
        col1.addWidget(self.inner_group)
        col1.addWidget(self.joinery_group)


        col2 = QtWidgets.QVBoxLayout()

        col2.addWidget(self.uprights_group)
        col2.addWidget(self.upright_positions_group)
        col2.addWidget(self.rails_group)
        col2.addWidget(self.rail_positions_group)


        col3 = QtWidgets.QVBoxLayout()

        col3.addWidget(self.panels_group)
        col3.addWidget(self.panel_selection_group)

        layout.addLayout(col1,0,0)
        layout.addLayout(col2,0,1)
        layout.addLayout(col3,0,2)

        # ------------------------------------------------------ #
        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        FreeCAD.Console.PrintMessage("\n")

        if dialog.exec() != QtWidgets.QDialog.Accepted:
            return None

        self.create_cut_list()
        return (
            self.overall_height.value(),
            self.overall_width.value(),
            self.outer_thickness.value(),
            self.outer_upright_width.value(),
            self.outer_rail_width.value(),

            self.inner_thickness.value(),
            self.inner_upright_width.value(),
            self.inner_rail_width.value(),

            self.inner_placement.currentText(),
            self.outer_placement.currentText(),


            self.upright_centres,
            self.rail_centres,
            self.panels,
            self.router_bit.value(),
            self.router_bearing.value(),
            self.router_depth.value()
        )

    def build_position_form(self, reference, form, label_text):
        """Creates the widgets for the internal rail or upright positions"""
        from PySide6 import QtWidgets, QtCore
        FreeCAD.Console.PrintMessage("build_position_form\n")

        outer = self.outer_rail_width.value() if label_text == "Rail" else self.outer_upright_width.value()
        inner = self.inner_rail_width.value() if label_text == "Rail" else self.inner_upright_width.value()
        offset = inner / 2 if reference == "Centre" else 0 if reference == "Start" else - inner
        buffer = inner * 2 # FIXME: hard coded buffer

        # get either start, centre or end positions to use in the input widget
        if label_text == "Upright":
            positions = self.get_reference_positions(self.upright_positions(), reference)
        elif label_text == "Rail":
            positions = self.get_reference_positions(self.rail_positions(), reference)
        else:
            raise ValueError(f"label_text error: {label_text}")
        FreeCAD.Console.PrintMessage(f"Reference positions: {positions}\n")


        for i, position in enumerate(positions):
            widget = QtWidgets.QDoubleSpinBox()

            # restrict the positions so that they don't overlap
            # FIXME: using start, centre or end

            if i == 0 and len(positions) == 1:
                # first and only inter
                minimum = outer + offset + buffer
                maximum = self.overall_width.value() - outer - inner - offset - buffer
            elif i == 0 and len(positions) > 1:
                # first of many
                minimum = outer + offset + buffer
                maximum = positions[i+1] - inner - offset - buffer
            elif i > 0 and i != len(positions) - 1:
                # not first, not last
                minimum = positions[i-1] + offset + buffer
                maximum = positions[i+1] - inner - offset - buffer
            elif i == len(positions) - 1:
                # last of many
                minimum = positions[i-1] + offset + buffer
                maximum = self.overall_width.value() - outer - inner - offset - buffer
            else:
                raise ValueError(f"Failed to set maximum and minimum for {label_text} at position {i}\n\n")

            label = f"{label_text} {i} {reference}"
            # widget.setParent(parent)
            widget.setRange(minimum, maximum)
            widget.setDecimals(1)
            widget.setValue(position)
            widget.setSpecialValueText(label)
            form.addRow(label, widget)



            # different functions for rail or upright
            if label_text == "Upright":
                # we will modify self.upright_centres which includes the outer centres, so add 1 to the index
                widget.valueChanged.connect(lambda value, index=i+1: self.update_upright_centres(value, index, reference))

            if label_text == "Rail":
                # same here for self.rail_centres
                widget.valueChanged.connect(lambda value, index=i+1: self.update_rail_centres(value, index, reference))

            FreeCAD.Console.PrintMessage("\n")

    def build_preview_form(self, form):
        """Build a preview for the panel layout, including panel selectors and dimensions"""
        from PySide6 import QtWidgets
        from PySide6.QtCore import Qt

        row_count = len(self.rail_centres) - 1
        column_count = len(self.upright_centres) - 1

        grid = QtWidgets.QTableWidget(row_count, column_count)

        # grid.setFixedSize(x_size, y_size)
        # grid.resize(x_size, y_size)
        grid.horizontalHeader().hide()
        grid.verticalHeader().hide()
        # grid.horizontalHeader().setDefaultSectionSize(100)
        # grid.verticalHeader().setDefaultSectionSize(100)
        grid.setAutoScroll(False)
        grid.setFrameStyle(5)
        grid.setShowGrid(True)

        # create the checkbox widgets
        # NOTE: panels are created left to right, bottom to top.
        # the row order is reversed when panels are created
        for row in range(row_count):
            for col in range(column_count):
                checkbox = QtWidgets.QCheckBox()
                checkbox.setChecked(self.panels[row][col])
                grid.setCellWidget(row, col, checkbox)
                checkbox.checkStateChanged.connect(lambda value, row=row, col=col: self.update_panel_selection(value, row, col))
        form.addRow(grid)

    def delete_widgets(self, group, widget_types):
        FreeCAD.Console.PrintMessage("delete_widgets\n")
        for widget_type in widget_types:
            widgets = group.findChildren(widget_type)
            # FreeCAD.Console.PrintMessage(f"Position Widgets: {widgets}\n")
            for widget in widgets:
                widget.deleteLater()
        FreeCAD.Console.PrintMessage("\n")

    def create_cut_list(self):
        """Output a cut list for the part"""
        import json
        cut_list = {}
        part = {}
        part['name'] = "test"
        part['qty'] = 2
        outer_material = {}
        outer_material['width'] = self.outer_upright_width.value()
        outer_material['thickness'] = self.outer_thickness.value()
        outer_upright = {}
        outer_upright['length'] = self.overall_width.value()


        part['material'] = outer_material

        cut_list.update(part)
        cut_list_json = json.dumps(cut_list)
        FreeCAD.Console.PrintMessage(f"Cut List: {cut_list_json}\n\n")
        return cut_list_json

Gui.addCommand("Create_Lap_Grid", LapGrid())
Gui.addCommand("Create_Mitre_Frame", MitreFrame())
