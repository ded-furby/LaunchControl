from __future__ import annotations

import json
import tkinter as tk
from tkinter import ttk

from .adapters.propnav_cases import PropNavCase, get_propnav_cases
from .matrix_builder_gui import MatrixFirstLauncherGui


class PropNavSimulationGui(MatrixFirstLauncherGui):
    def __init__(self) -> None:
        self.propnav_cases: list[PropNavCase] = []
        super().__init__()
        self._add_propnav_simulation_tab()
        self._refresh_propnav_case_widgets()
        self.notebook.select(self.matrix_tab)

    def _add_propnav_simulation_tab(self) -> None:
        self.propnav_tab = ttk.Frame(self.notebook, padding=14, style="Matrix.TFrame")
        self.notebook.insert(2, self.propnav_tab, text="propNav Simulation")
        self.propnav_tab.columnconfigure(0, weight=1)
        self.propnav_tab.rowconfigure(2, weight=1)
        self.propnav_tab.rowconfigure(5, weight=1)

        ttk.Label(self.propnav_tab, text="propNav Simulation Selector", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            self.propnav_tab,
            text="Select a neutral trajectory case, check whether its TXYZ replay file is present, and review what the case can actually provide.",
            style="Subtle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(2, 10))

        self.propnav_case_tree = ttk.Treeview(
            self.propnav_tab,
            columns=("file", "nav", "turn", "status", "points"),
            show="tree headings",
            height=10,
        )
        self.propnav_case_tree.heading("#0", text="Case")
        self.propnav_case_tree.heading("file", text="Expected file")
        self.propnav_case_tree.heading("nav", text="Nav constant")
        self.propnav_case_tree.heading("turn", text="Target turn")
        self.propnav_case_tree.heading("status", text="Replay")
        self.propnav_case_tree.heading("points", text="Points")
        self.propnav_case_tree.column("#0", width=140)
        self.propnav_case_tree.column("file", width=210)
        self.propnav_case_tree.column("nav", width=120, anchor="center")
        self.propnav_case_tree.column("turn", width=120, anchor="center")
        self.propnav_case_tree.column("status", width=130, anchor="center")
        self.propnav_case_tree.column("points", width=120, anchor="center")
        self.propnav_case_tree.grid(row=2, column=0, sticky="nsew", pady=(0, 12))
        self.propnav_case_tree.bind("<<TreeviewSelect>>", self._on_propnav_case_selected)
        self.propnav_case_tree.tag_configure("available", background="#0f2f20", foreground="#bbf7d0")
        self.propnav_case_tree.tag_configure("missing", background="#35250f", foreground="#fde68a")

        detail_frame = ttk.Frame(self.propnav_tab, style="Matrix.TFrame")
        detail_frame.grid(row=3, column=0, sticky="ew")
        detail_frame.columnconfigure(0, weight=1)
        detail_frame.columnconfigure(1, weight=1)
        detail_frame.columnconfigure(2, weight=1)

        ttk.Label(detail_frame, text="Case assumptions", style="PanelTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(detail_frame, text="Useful for", style="PanelTitle.TLabel").grid(row=0, column=1, sticky="w")
        ttk.Label(detail_frame, text="Still missing", style="PanelTitle.TLabel").grid(row=0, column=2, sticky="w")

        self.propnav_assumptions_box = self._build_dark_text(detail_frame, 8)
        self.propnav_useful_box = self._build_dark_text(detail_frame, 8)
        self.propnav_missing_box = self._build_dark_text(detail_frame, 8)
        self.propnav_assumptions_box.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(5, 0))
        self.propnav_useful_box.grid(row=1, column=1, sticky="ew", padx=6, pady=(5, 0))
        self.propnav_missing_box.grid(row=1, column=2, sticky="ew", padx=(6, 0), pady=(5, 0))

        lower_frame = ttk.Frame(self.propnav_tab, style="Matrix.TFrame")
        lower_frame.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        lower_frame.columnconfigure(0, weight=1)
        lower_frame.columnconfigure(1, weight=1)

        ttk.Label(lower_frame, text="Replay status", style="PanelTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(lower_frame, text="Case metadata", style="PanelTitle.TLabel").grid(row=0, column=1, sticky="w")

        self.propnav_status_box = self._build_dark_text(lower_frame, 7)
        self.propnav_metadata_box = self._build_dark_text(lower_frame, 7)
        self.propnav_status_box.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(5, 0))
        self.propnav_metadata_box.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(5, 0))

        ttk.Label(self.propnav_tab, text="Source and local file path", style="PanelTitle.TLabel").grid(row=5, column=0, sticky="w", pady=(12, 0))
        self.propnav_source_box = self._build_dark_text(self.propnav_tab, 4)
        self.propnav_source_box.grid(row=6, column=0, sticky="nsew", pady=(5, 0))

    def _refresh_all(self) -> None:
        super()._refresh_all()
        if hasattr(self, "propnav_case_tree"):
            self._refresh_propnav_case_widgets()

    def _refresh_propnav_case_widgets(self) -> None:
        self.propnav_cases = get_propnav_cases()
        self.propnav_case_tree.delete(*self.propnav_case_tree.get_children())
        for index, case in enumerate(self.propnav_cases):
            data = case.to_dict()
            status = data["trajectory_status"]
            available = bool(status["available"])
            tag = "available" if available else "missing"
            self.propnav_case_tree.insert(
                "",
                "end",
                iid=str(index),
                text=case.case_id,
                values=(
                    case.expected_file_name,
                    case.navigation_constant,
                    f"{case.target_turn_g} g",
                    "AVAILABLE" if available else "MISSING",
                    status["point_count"],
                ),
                tags=(tag,),
            )
        if self.propnav_cases:
            self.propnav_case_tree.selection_set("0")
            self._show_propnav_case(self.propnav_cases[0])

    def _on_propnav_case_selected(self, event: object | None = None) -> None:
        selected = self.propnav_case_tree.selection()
        if not selected:
            return
        index = int(selected[0])
        if index < 0 or index >= len(self.propnav_cases):
            return
        self._show_propnav_case(self.propnav_cases[index])

    def _show_propnav_case(self, case: PropNavCase) -> None:
        data = case.to_dict()
        status = data["trajectory_status"]
        replay_text = (
            f"Case ID: {case.case_id}\n"
            f"Title: {case.title}\n"
            f"Expected file: {case.expected_file_name}\n"
            f"Replay available: {status['available']}\n"
            f"Replay path: {status['path']}\n"
            f"Point count: {status['point_count']}\n"
            f"Column count: {status['column_count']}\n\n"
            f"Message:\n{status['message']}"
        )
        source_text = (
            f"Project source:\n{case.source_url}\n\n"
            f"Local expected replay file:\n{status['path']}"
        )
        self._set_text(self.propnav_assumptions_box, self._lines(case.assumptions))
        self._set_text(self.propnav_useful_box, self._lines(case.useful_for))
        self._set_text(self.propnav_missing_box, self._lines(case.still_missing))
        self._set_text(self.propnav_status_box, replay_text)
        self._set_text(self.propnav_metadata_box, json.dumps(data, indent=2, sort_keys=True))
        self._set_text(self.propnav_source_box, source_text)


def run_propnav_simulation_builder() -> None:
    app = PropNavSimulationGui()
    app.mainloop()
