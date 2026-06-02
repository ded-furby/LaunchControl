from __future__ import annotations

import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from .adapters.propnav_adapter import parse_txyz_file
from .adapters.propnav_cases import PropNavCase, get_propnav_cases
from .adapters.propnav_tracks import PropNavNamedReplay, parse_named_propnav_file
from .matrix_builder_gui import MatrixFirstLauncherGui
from .propnav_3d_viewer import PropNav3DViewer


class PropNavSimulationGui(MatrixFirstLauncherGui):
    def __init__(self) -> None:
        self.propnav_cases: list[PropNavCase] = []
        self.selected_propnav_case: PropNavCase | None = None
        self.selected_propnav_replay: PropNavNamedReplay | None = None
        super().__init__()
        self._replace_visual_simulation_with_3d_viewer()
        self._add_propnav_simulation_tab()
        self._add_propnav_3d_replay_tab()
        self._refresh_propnav_case_widgets()
        self.notebook.select(self.sim_tab)

    def _replace_visual_simulation_with_3d_viewer(self) -> None:
        if hasattr(self, "sim_canvas"):
            self.sim_canvas.grid_remove()
        self.visual_3d_viewer = PropNav3DViewer(self.sim_tab)
        self.visual_3d_viewer.grid(row=1, column=0, sticky="nsew", pady=(8, 8))
        self.sim_status_var.set("Interactive 3D replay ready. Select a propNav case, then rotate, pan, and zoom into the simulated lines.")

    def _add_propnav_simulation_tab(self) -> None:
        self.propnav_tab = ttk.Frame(self.notebook, padding=14, style="Matrix.TFrame")
        self.notebook.insert(2, self.propnav_tab, text="propNav Simulation")
        self.propnav_tab.columnconfigure(0, weight=1)
        self.propnav_tab.rowconfigure(2, weight=1)
        self.propnav_tab.rowconfigure(5, weight=1)

        ttk.Label(self.propnav_tab, text="propNav Simulation Selector", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            self.propnav_tab,
            text="Select a neutral trajectory case, bind its TXYZ replay file to the Visual Simulation tab, and review named missile and target tracks.",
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
        ttk.Label(detail_frame, text="Named tracks", style="PanelTitle.TLabel").grid(row=0, column=1, sticky="w")
        ttk.Label(detail_frame, text="Still missing", style="PanelTitle.TLabel").grid(row=0, column=2, sticky="w")

        self.propnav_assumptions_box = self._build_dark_text(detail_frame, 8)
        self.propnav_tracks_box = self._build_dark_text(detail_frame, 8)
        self.propnav_missing_box = self._build_dark_text(detail_frame, 8)
        self.propnav_assumptions_box.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(5, 0))
        self.propnav_tracks_box.grid(row=1, column=1, sticky="ew", padx=6, pady=(5, 0))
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

    def _add_propnav_3d_replay_tab(self) -> None:
        self.propnav_3d_tab = ttk.Frame(self.notebook, padding=14, style="Matrix.TFrame")
        self.notebook.insert(3, self.propnav_3d_tab, text="3D Replay")
        self.propnav_3d_tab.columnconfigure(0, weight=1)
        self.propnav_3d_tab.rowconfigure(2, weight=1)

        ttk.Label(self.propnav_3d_tab, text="Interactive propNav 3D Replay", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            self.propnav_3d_tab,
            text="Left mouse drag rotates. Mouse wheel zooms. Toolbar pan lets you inspect close areas. Select a case in propNav Simulation to change the replay.",
            style="Subtle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(2, 10))

        self.propnav_3d_viewer = PropNav3DViewer(self.propnav_3d_tab)
        self.propnav_3d_viewer.grid(row=2, column=0, sticky="nsew")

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
        self.selected_propnav_case = case
        self.selected_propnav_replay = None

        if bool(status["available"]):
            replay_path = Path(str(status["path"]))
            self.propnav_trajectory = parse_txyz_file(replay_path)
            self.selected_propnav_replay = parse_named_propnav_file(replay_path)
            self._redraw_simulation_if_ready()
            self._redraw_3d_replay_if_ready()
        else:
            self._redraw_3d_replay_if_ready()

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
        if "searched_dirs" in status:
            replay_text += "\n\nSearched folders:\n" + self._lines(status["searched_dirs"])

        source_text = (
            f"Project source:\n{case.source_url}\n\n"
            f"Selected local replay file:\n{status['path']}"
        )

        track_text = self._build_track_summary_text(self.selected_propnav_replay)
        metadata = dict(data)
        if self.selected_propnav_replay is not None:
            metadata["named_replay"] = self.selected_propnav_replay.to_dict()

        self._set_text(self.propnav_assumptions_box, self._lines(case.assumptions))
        self._set_text(self.propnav_tracks_box, track_text)
        self._set_text(self.propnav_missing_box, self._lines(case.still_missing))
        self._set_text(self.propnav_status_box, replay_text)
        self._set_text(self.propnav_metadata_box, json.dumps(metadata, indent=2, sort_keys=True))
        self._set_text(self.propnav_source_box, source_text)

    def _redraw_3d_replay_if_ready(self) -> None:
        if hasattr(self, "visual_3d_viewer"):
            if self.selected_propnav_replay is None:
                self.visual_3d_viewer.draw_empty("Selected propNav case has no available replay file.")
            else:
                self.visual_3d_viewer.draw_replay(self.selected_propnav_replay)
        if hasattr(self, "propnav_3d_viewer"):
            if self.selected_propnav_replay is None:
                self.propnav_3d_viewer.draw_empty("Selected propNav case has no available replay file.")
            else:
                self.propnav_3d_viewer.draw_replay(self.selected_propnav_replay)

    def _redraw_simulation_if_ready(self) -> None:
        if hasattr(self, "visual_3d_viewer"):
            if self.selected_propnav_replay is not None:
                self.visual_3d_viewer.draw_replay(self.selected_propnav_replay)
            return
        if not hasattr(self, "sim_canvas"):
            return
        if hasattr(self, "sim_state"):
            self._draw_simulation_scene(self.sim_state)
            return
        if hasattr(self, "visual_state"):
            self._draw_simulation_scene(self.visual_state)
            return
        if hasattr(self, "simulation_state"):
            self._draw_simulation_scene(self.simulation_state)
            return

    @staticmethod
    def _build_track_summary_text(replay: PropNavNamedReplay | None) -> str:
        if replay is None:
            return "No named replay is loaded for the selected case."

        lines: list[str] = []
        if replay.missile_track is not None:
            lines.append(f"Missile track: {replay.missile_track.point_count} points from columns {replay.missile_track.source_columns}")
        else:
            lines.append("Missile track: not available")

        if replay.target_track is not None:
            lines.append(f"Target track: {replay.target_track.point_count} points from columns {replay.target_track.source_columns}")
        else:
            lines.append("Target track: not available")

        if replay.time_column is not None:
            lines.append(f"Time column: {replay.time_column}")
        else:
            lines.append("Time column: not inferred")

        lines.append("")
        lines.append("Parser notes:")
        for note in replay.notes:
            lines.append("* " + note)
        return "\n".join(lines)


def run_propnav_simulation_builder() -> None:
    app = PropNavSimulationGui()
    app.mainloop()
