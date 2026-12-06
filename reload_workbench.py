import importlib
from PySide import QtGui
import sys


def reload_active_workbench():
    """https://forum.freecad.org/viewtopic.php?t=88431"""
    try:
        # Get the currently active workbench object
        active_workbench = Gui.activeWorkbench()

        if active_workbench is None:
            raise ValueError("No active workbench found.")

        # Extract the class name of the active workbench
        workbench_class_name = active_workbench.__class__.__name__

        # Derive the module name using the __module__ attribute
        module_name = active_workbench.__class__.__module__

        if not module_name:
            raise ImportError(f"Could not determine the module name for workbench '{workbench_class_name}'.")

        # Attempt to import the module dynamically
        try:
            module = __import__(module_name)
        except ImportError:
            # Fallback: Try importing with a full path (e.g., for nested modules)
            try:
                module = __import__(f"Workbenches.{module_name}")
            except ImportError:
                raise ImportError(f"Could not find a module named '{module_name}' or 'Workbenches.{module_name}'.")

        # Reload the module
        importlib.reload(module)
        print(f"Reloaded module: {module_name}")

        # Switch back to the active workbench
        Gui.activateWorkbench(workbench_class_name)
        print(f"Switched back to workbench: {workbench_class_name}")

    except Exception as e:
        # Display a detailed error message
        error_message = f"An error occurred while reloading the workbench:\n{str(e)}"
        QtGui.QMessageBox.critical(None, "Error", error_message)

# Execute the function
reload_active_workbench()
