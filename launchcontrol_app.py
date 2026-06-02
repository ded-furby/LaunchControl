from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import ttk

from launchcontrol.hardware_schema import load_hardware_profile
from launchcontrol.launcher_builder_gui import LauncherBuilderGui


EXAMPLE_PROFILE_PATH = Path("hardware_profiles/example_complete_launcher.json")


def main() -> None:
    app = LauncherBuilderGui()

    def fill_example_data() -> None:
        if not EXAMPLE_PROFILE_PATH.exists():
            return

        app.profile_path = EXAMPLE_PROFILE_PATH
        app.profile = load_hardware_profile(EXAMPLE_PROFILE_PATH)
        app.field_vars.clear()
        app._render_section_form()
        app._refresh_readiness()
        app._draw_launcher_overview()
        app._draw_simulation_scene(app.current_state)
        app._log("Filled launcher profile with complete example data set: " + str(EXAMPLE_PROFILE_PATH))

    toolbar = ttk.Frame(app, padding=(10, 0, 10, 10))
    toolbar.grid(row=1, column=0, columnspan=2, sticky="ew")
    toolbar.columnconfigure(0, weight=1)

    ttk.Button(
        toolbar,
        text="Fill Complete Example Data Set",
        command=fill_example_data,
    ).grid(row=0, column=0, sticky="ew")

    app.mainloop()


if __name__ == "__main__":
    main()
