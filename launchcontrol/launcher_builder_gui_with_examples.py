from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from .example_profiles import complete_launcher_example_profile
from .launcher_builder_gui import LauncherBuilderGui


class LauncherBuilderGuiWithExamples(LauncherBuilderGui):
    def __init__(self) -> None:
        super().__init__()
        self._add_example_controls()

    def _add_example_controls(self) -> None:
        example_frame = ttk.Frame(self.builder_tab)
        example_frame.grid(row=0, column=1, sticky="e")
        ttk.Button(
            example_frame,
            text="Fill Example Set",
            command=self._fill_example_set,
        ).grid(row=0, column=0, sticky="e")

    def _fill_example_set(self) -> None:
        self.profile = complete_launcher_example_profile()
        self.profile_path = Path("hardware_profiles/complete_example_launcher.json")
        self.field_vars.clear()
        self._render_section_form()
        self._refresh_all()
        self._draw_launcher_overview()
        self._draw_simulation_scene(self.current_state)
        self.notebook.select(self.builder_tab)
        self._log("Filled complete launcher example set.")

        if self.analysis.simulation_ready:
            self.guide_box.configure(state="normal")
            self.guide_box.delete("1.0", "end")
            self.guide_box.insert(
                "1.0",
                "Complete example set loaded. The analysis checks passed and the visual simulation is unlocked.",
            )
            self.guide_box.configure(state="disabled")
        else:
            first_issue = self.analysis.blocking_issues[0] if self.analysis.blocking_issues else "Unknown issue."
            self.guide_box.configure(state="normal")
            self.guide_box.delete("1.0", "end")
            self.guide_box.insert(
                "1.0",
                "Example set loaded, but analysis is still blocked. First issue:\n" + first_issue,
            )
            self.guide_box.configure(state="disabled")


def run_launcher_builder() -> None:
    app = LauncherBuilderGuiWithExamples()
    app.mainloop()
