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


import os
import FreeCAD
from FreeCADGui import Workbench


Gui = FreeCAD.Gui

class GridFramer(Workbench):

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

Gui.addWorkbench(GridFramer())

class CreateGridFrame():
    """starts the automatic grid framer"""

    def GetResources(self):
        return {"Pixmap"  : "My_Command_Icon", # the name of a svg file available in the resources
                "Accel"   : "Shift+S", # a default shortcut (optional)
                "MenuText": "My New Command",
                "ToolTip" : "Create the grid frame by defining the dimensions and grid shape"}

    def Activated(self):
        """Do something here"""
        return

    def IsActive(self):
        """Here you can define if the command must be active or not (greyed) if certain conditions
        are met or not. This function is optional."""
        return True


Gui.addCommand("Create_Grid_Frame", CreateGridFrame())
