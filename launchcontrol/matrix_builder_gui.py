from __future__ import annotations

import json
import tkinter as tk
from tkinter import ttk

from .adapters.propnav_adapter import PropNavTrajectory, load_first_propnav_trajectory
from .adapters.propnav_tracks import PropNavNamedReplay, PropNavTrackPoint, build_named_replay
from .launcher_builder_gui_with_examples import LauncherBuilderGuiWithExamples
from .library_catalog import LibraryItem, build_loaded_library_items
from .system_matrix import SystemMatrix, build_system_matrix
from .visual_simulation import VisualSimulationState


class MatrixFirstLauncherGui(LauncherBuilderGuiWithExamples):
    def __init__(self) -> None:
        self.matrix: SystemMatrix | None = None
        self.propnav_trajectory: PropNavTrajectory | None = None
        self.selected_propnav_replay: PropNavNamedReplay | None = None
        self.library_items: list[LibraryItem] = []
        super().__init__()
        self._apply_dashboard_theme()
        self._add_system_matrix_tab()
        self._add_libraries_tab()
        self._refresh_all()
        self.notebook.select(self.matrix_tab)

    def _apply_dashboard_theme(self) -> None:
        self.configure(bg="#07111f")
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#07111f")
        style.configure("Matrix.TFrame", background="#07111f")
        style.configure("Panel.TFrame", background="#0f1b2d", borderwidth=1, relief="solid")
        style.configure("Card.TFrame", background="#101f33", borderwidth=1, relief="solid")

        style.configure("TLabel", background="#07111f", foreground="#dbeafe", font=("Segoe UI", 10))
        style.configure("Header.TLabel", background="#07111f", foreground="#e0f2fe", font=("Segoe UI", 18, "bold"))
        style.configure("Subtle.TLabel", background="#07111f", foreground="#8aa4c7", font=("Segoe UI", 10))
        style.configure("CardTitle.TLabel", background="#101f33", foreground="#93c5fd", font=("Segoe UI", 9, "bold"))
        style.configure("CardValue.TLabel", background="#101f33", foreground="#f8fafc", font=("Segoe UI", 15, "bold"))
        style.configure("PanelTitle.TLabel", background="#07111f", foreground="#c4b5fd", font=("Segoe UI", 10, "bold"))

        style.configure("TNotebook", background="#07111f", borderwidth=0)
        style.configure("TNotebook.Tab", background="#102033", foreground="#93a4bd", padding=(14, 8), font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#172b45")], foreground=[("selected", "#f8fafc")])

        style.configure("Treeview", background="#0b1626", fieldbackground="#0b1626", foreground="#dbeafe", borderwidth=0, rowheight=30, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#172b45", foreground="#e0f2fe", borderwidth=0, font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#1d4ed8")], foreground=[("selected", "#ffffff")])

        style.configure("TButton", background="#172b45", foreground="#e0f2fe", borderwidth=1, padding=(10, 6), font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#1d4ed8")], foreground=[("active", "#ffffff")])

        style.configure("TProgressbar", background="#38bdf8", troughcolor="#0b1626", borderwidth=0)

    def _add_system_matrix_tab(self) -> None:
        self.matrix_tab = ttk.Frame(self.notebook, padding=14, style="Matrix.TFrame")
        self.notebook.insert(0, self.matrix_tab, text="System Matrix")
        self.matrix_tab.columnconfigure(0, weight=1)
        self.matrix_tab.rowconfigure(3, weight=1)
        self.matrix_tab.rowconfigure(6, weight=1)

        header = ttk.Frame(self.matrix_tab, style="Matrix.TFrame")
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="LaunchControl System Matrix", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text="Subsystem readiness, data gaps, review status, and source traceability", style="Subtle.TLabel").grid(row=1, column=0, sticky="w", pady=(2, 0))

        self.matrix_next_action_var = tk.StringVar(value="")
        ttk.Label(header, textvariable=self.matrix_next_action_var, style="Subtle.TLabel", wraplength=1000).grid(row=2, column=0, sticky="w", pady=(8, 0))

        cards = ttk.Frame(self.matrix_tab, style="Matrix.TFrame")
        cards.grid(row=1, column=0, sticky="ew", pady=(14, 12))
        for column in range(3):
            cards.columnconfigure(column, weight=1)

        self.matrix_ready_var = tk.StringVar(value="not loaded")
        self.matrix_overall_var = tk.StringVar(value="0%")
        self.matrix_path_var = tk.StringVar(value="0 items")
        self._build_card(cards, 0, "SIMULATION STATE", self.matrix_ready_var)
        self._build_card(cards, 1, "OVERALL MATRIX", self.matrix_overall_var)
        self._build_card(cards, 2, "OPEN REVIEW ITEMS", self.matrix_path_var)

        ttk.Label(self.matrix_tab, text="Subsystem matrix", style="PanelTitle.TLabel").grid(row=2, column=0, sticky="w")
        self.matrix_tree = ttk.Treeview(
            self.matrix_tab,
            columns=("complete", "status", "next", "blocks"),
            show="tree headings",
            height=14,
        )
        self.matrix_tree.heading("#0", text="Subsystem")
        self.matrix_tree.heading("complete", text="Complete")
        self.matrix_tree.heading("status", text="Status")
        self.matrix_tree.heading("next", text="Next input")
        self.matrix_tree.heading("blocks", text="Blocks")
        self.matrix_tree.column("#0", width=225)
        self.matrix_tree.column("complete", width=95, anchor="center")
        self.matrix_tree.column("status", width=120, anchor="center")
        self.matrix_tree.column("next", width=460)
        self.matrix_tree.column("blocks", width=360)
        self.matrix_tree.grid(row=3, column=0, sticky="nsew", pady=(5, 12))
        self.matrix_tree.bind("<<TreeviewSelect>>", self._on_matrix_selected)
        self.matrix_tree.tag_configure("blocked", background="#3b1116", foreground="#fecaca")
        self.matrix_tree.tag_configure("review", background="#35250f", foreground="#fde68a")
        self.matrix_tree.tag_configure("ready", background="#0f2f20", foreground="#bbf7d0")
        self.matrix_tree.tag_configure("neutral", background="#0b1626", foreground="#dbeafe")

        details_frame = ttk.Frame(self.matrix_tab, style="Matrix.TFrame")
        details_frame.grid(row=4, column=0, sticky="ew")
        details_frame.columnconfigure(0, weight=1)
        details_frame.columnconfigure(1, weight=1)
        details_frame.columnconfigure(2, weight=1)

        ttk.Label(details_frame, text="Why it matters", style="PanelTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(details_frame, text="Required inputs", style="PanelTitle.TLabel").grid(row=0, column=1, sticky="w")
        ttk.Label(details_frame, text="Tests", style="PanelTitle.TLabel").grid(row=0, column=2, sticky="w")

        self.matrix_why_box = self._build_dark_text(details_frame, 7)
        self.matrix_inputs_box = self._build_dark_text(details_frame, 7)
        self.matrix_tests_box = self._build_dark_text(details_frame, 7)
        self.matrix_why_box.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(5, 0))
        self.matrix_inputs_box.grid(row=1, column=1, sticky="ew", padx=6, pady=(5, 0))
        self.matrix_tests_box.grid(row=1, column=2, sticky="ew", padx=(6, 0), pady=(5, 0))

        ttk.Label(self.matrix_tab, text="Issues for selected subsystem", style="PanelTitle.TLabel").grid(row=5, column=0, sticky="w", pady=(12, 0))
        self.matrix_issues_box = self._build_dark_text(self.matrix_tab, 8)
        self.matrix_issues_box.grid(row=6, column=0, sticky="nsew", pady=(5, 0))

    def _add_libraries_tab(self) -> None:
        self.libraries_tab = ttk.Frame(self.notebook, padding=14, style="Matrix.TFrame")
        self.notebook.insert(1, self.libraries_tab, text="Libraries")
        self.libraries_tab.columnconfigure(0, weight=1)
        self.libraries_tab.rowconfigure(2, weight=1)
        self.libraries_tab.rowconfigure(5, weight=1)

        ttk.Label(self.libraries_tab, text="Loaded Libraries", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(self.libraries_tab, text="Select a source to see what it actually provides, what it is useful for, and what is still missing.", style="Subtle.TLabel").grid(row=1, column=0, sticky="w", pady=(2, 10))

        self.library_tree = ttk.Treeview(
            self.libraries_tab,
            columns=("type", "status", "source"),
            show="tree headings",
            height=12,
        )
        self.library_tree.heading("#0", text="Name")
        self.library_tree.heading("type", text="Type")
        self.library_tree.heading("status", text="Status")
        self.library_tree.heading("source", text="Source")
        self.library_tree.column("#0", width=310)
        self.library_tree.column("type", width=190)
        self.library_tree.column("status", width=120, anchor="center")
        self.library_tree.column("source", width=620)
        self.library_tree.grid(row=2, column=0, sticky="nsew", pady=(0, 12))
        self.library_tree.bind("<<TreeviewSelect>>", self._on_library_selected)
        self.library_tree.tag_configure("loaded", background="#0f2f20", foreground="#bbf7d0")
        self.library_tree.tag_configure("available", background="#102a43", foreground="#bfdbfe")
        self.library_tree.tag_configure("error", background="#3b1116", foreground="#fecaca")
        self.library_tree.tag_configure("empty", background="#35250f", foreground="#fde68a")

        detail_frame = ttk.Frame(self.libraries_tab, style="Matrix.TFrame")
        detail_frame.grid(row=3, column=0, sticky="ew")
        detail_frame.columnconfigure(0, weight=1)
        detail_frame.columnconfigure(1, weight=1)
        detail_frame.columnconfigure(2, weight=1)
        ttk.Label(detail_frame, text="What this provides", style="PanelTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(detail_frame, text="Useful for", style="PanelTitle.TLabel").grid(row=0, column=1, sticky="w")
        ttk.Label(detail_frame, text="Still missing", style="PanelTitle.TLabel").grid(row=0, column=2, sticky="w")

        self.library_provides_box = self._build_dark_text(detail_frame, 8)
        self.library_useful_box = self._build_dark_text(detail_frame, 8)
        self.library_missing_box = self._build_dark_text(detail_frame, 8)
        self.library_provides_box.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(5, 0))
        self.library_useful_box.grid(row=1, column=1, sticky="ew", padx=6, pady=(5, 0))
        self.library_missing_box.grid(row=1, column=2, sticky="ew", padx=(6, 0), pady=(5, 0))

        lower_frame = ttk.Frame(self.libraries_tab, style="Matrix.TFrame")
        lower_frame.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        lower_frame.columnconfigure(0, weight=1)
        lower_frame.columnconfigure(1, weight=1)

        ttk.Label(lower_frame, text="Recommended next step", style="PanelTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(lower_frame, text="Raw metadata", style="PanelTitle.TLabel").grid(row=0, column=1, sticky="w")

        self.library_next_step_box = self._build_dark_text(lower_frame, 6)
        self.library_metadata_box = self._build_dark_text(lower_frame, 6)
        self.library_next_step_box.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(5, 0))
        self.library_metadata_box.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(5, 0))

        ttk.Label(self.libraries_tab, text="Source path", style="PanelTitle.TLabel").grid(row=5, column=0, sticky="w", pady=(12, 0))
        self.library_source_box = self._build_dark_text(self.libraries_tab, 4)
        self.library_source_box.grid(row=6, column=0, sticky="nsew", pady=(5, 0))

    def _build_card(self, parent: ttk.Frame, column: int, title: str, value: tk.StringVar) -> None:
        card = ttk.Frame(parent, padding=12, style="Card.TFrame")
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 6, 0 if column == 2 else 6))
        ttk.Label(card, text=title, style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(card, textvariable=value, style="CardValue.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 0))

    def _build_dark_text(self, parent: tk.Widget, height: int) -> tk.Text:
        return tk.Text(
            parent,
            height=height,
            wrap="word",
            bg="#0b1626",
            fg="#dbeafe",
            insertbackground="#e0f2fe",
            selectbackground="#1d4ed8",
            selectforeground="#ffffff",
            relief="flat",
            padx=10,
            pady=8,
            font=("Segoe UI", 10),
        )

    def _refresh_all(self) -> None:
        super()._refresh_all()
        self.propnav_trajectory = load_first_propnav_trajectory()
        if self.propnav_trajectory is not None and self.selected_propnav_replay is None:
            self.selected_propnav_replay = build_named_replay(self.propnav_trajectory)
        self.library_items = build_loaded_library_items()
        if hasattr(self, "matrix_tree"):
            self.matrix = build_system_matrix(self.profile, self.analysis)
            self._refresh_matrix_widgets()
        if hasattr(self, "library_tree"):
            self._refresh_library_widgets()

    def _refresh_matrix_widgets(self) -> None:
        if self.matrix is None:
            return
        data = self.matrix.to_dict()
        ready_text = "READY" if data["simulation_ready"] else "NOT READY"
        self.matrix_ready_var.set(ready_text)
        self.matrix_overall_var.set(f"{data['overall_percent']}%")
        self.matrix_path_var.set(f"{len(data['critical_path'])} items")
        self.matrix_next_action_var.set("Next action: " + data["next_action"])

        self.matrix_tree.delete(*self.matrix_tree.get_children())
        for index, row in enumerate(data["rows"]):
            tag = self._status_tag(str(row["status"]))
            status_text = self._status_text(str(row["status"]))
            self.matrix_tree.insert(
                "",
                "end",
                iid=str(index),
                text=row["subsystem"],
                values=(
                    f"{row['complete_percent']}%",
                    status_text,
                    row["next_input"],
                    ", ".join(row["blocks"]),
                ),
                tags=(tag,),
            )
        if data["rows"]:
            self.matrix_tree.selection_set("0")
            self._show_matrix_row(data["rows"][0])

    def _refresh_library_widgets(self) -> None:
        self.library_tree.delete(*self.library_tree.get_children())
        for index, item in enumerate(self.library_items):
            tag = self._library_tag(item.status)
            self.library_tree.insert(
                "",
                "end",
                iid=str(index),
                text=item.name,
                values=(item.library_type, item.status, item.source),
                tags=(tag,),
            )

        if self.library_items:
            self.library_tree.selection_set("0")
            self._show_library_item(self.library_items[0])
        else:
            message = "No loaded libraries found. Add files to sample_data/savage, sample_data/propnav, or sample_data/sensor_events."
            self._set_text(self.library_provides_box, message)
            self._set_text(self.library_useful_box, "No source selected.")
            self._set_text(self.library_missing_box, "No source selected.")
            self._set_text(self.library_next_step_box, "Add a source file, then refresh the app.")
            self._set_text(self.library_metadata_box, "{}")
            self._set_text(self.library_source_box, "sample_data/savage\nsample_data/propnav\nsample_data/sensor_events")

    @staticmethod
    def _library_tag(status: str) -> str:
        value = status.upper()
        if value == "LOADED":
            return "loaded"
        if value == "AVAILABLE":
            return "available"
        if value == "ERROR":
            return "error"
        if value == "EMPTY":
            return "empty"
        return "available"

    def _on_library_selected(self, event: object | None = None) -> None:
        selected = self.library_tree.selection()
        if not selected:
            return
        index = int(selected[0])
        if index < 0 or index >= len(self.library_items):
            return
        self._show_library_item(self.library_items[index])

    def _show_library_item(self, item: LibraryItem) -> None:
        self._set_text(self.library_provides_box, self._lines(item.provides))
        self._set_text(self.library_useful_box, self._lines(item.useful_for))
        self._set_text(self.library_missing_box, self._lines(item.still_missing))
        next_step = (
            f"Name: {item.name}\n"
            f"Type: {item.library_type}\n"
            f"Status: {item.status}\n\n"
            f"Detail:\n{item.detail}\n\n"
            f"Recommended next step:\n{item.recommended_next_step}"
        )
        self._set_text(self.library_next_step_box, next_step)
        self._set_text(self.library_metadata_box, json.dumps(item.metadata, indent=2, sort_keys=True))
        self._set_text(self.library_source_box, item.source)

    @staticmethod
    def _status_tag(status: str) -> str:
        if status == "Blocked":
            return "blocked"
        if status == "Needs Review":
            return "review"
        if status == "Ready":
            return "ready"
        return "neutral"

    @staticmethod
    def _status_text(status: str) -> str:
        if status == "Blocked":
            return "BLOCKED"
        if status == "Needs Review":
            return "REVIEW"
        if status == "Ready":
            return "READY"
        return status.upper()

    def _on_matrix_selected(self, event: object | None = None) -> None:
        if self.matrix is None:
            return
        selected = self.matrix_tree.selection()
        if not selected:
            return
        index = int(selected[0])
        rows = self.matrix.to_dict()["rows"]
        if index < 0 or index >= len(rows):
            return
        self._show_matrix_row(rows[index])

    def _show_matrix_row(self, row: dict[str, object]) -> None:
        self._set_text(self.matrix_why_box, str(row["why_it_matters"]))
        self._set_text(self.matrix_inputs_box, self._lines(row.get("required_inputs", [])))
        self._set_text(self.matrix_tests_box, self._lines(row.get("tests", [])))
        self._set_text(self.matrix_issues_box, self._lines(row.get("issues", [])) or "No issues for this subsystem.")

    def _draw_simulation_scene(self, state: VisualSimulationState) -> None:
        super()._draw_simulation_scene(state)
        self._draw_propnav_trajectory_overlay()

    def _draw_propnav_trajectory_overlay(self) -> None:
        if not hasattr(self, "sim_canvas"):
            return

        canvas = self.sim_canvas
        width = max(canvas.winfo_width(), 900)
        height = max(canvas.winfo_height(), 420)
        x0 = 60.0
        y0 = 90.0
        x1 = float(width - 60)
        y1 = float(height - 55)

        canvas.create_rectangle(x0, y0, x1, y1, outline="#334155", dash=(4, 3))
        canvas.create_text(x0 + 10, y0 + 18, anchor="w", fill="#cbd5e1", font=("Segoe UI", 10, "bold"), text="Selected propNav named replay")

        replay = self.selected_propnav_replay
        if replay is not None and (replay.missile_track is not None or replay.target_track is not None):
            self._draw_named_replay(canvas, replay, x0, y0, x1, y1)
            return

        trajectory = self.propnav_trajectory
        if trajectory is None or trajectory.point_count == 0:
            canvas.create_text(
                x0 + 10,
                y0 + 42,
                anchor="w",
                fill="#94a3b8",
                text="No TXYZ.OUT file loaded. Select an available propNav case or add replay files.",
            )
            return

        numeric_points = [point.values for point in trajectory.points if len(point.values) >= 3]
        clean_points = self._extract_clean_trajectory_points(numeric_points)
        if len(clean_points) < 2:
            canvas.create_text(
                x0 + 10,
                y0 + 42,
                anchor="w",
                fill="#fca5a5",
                text="Loaded propNav file does not contain a clean 2D replay path.",
            )
            return
        self._draw_single_path(canvas, clean_points, x0, y0, x1, y1, "#a78bfa", "single inferred track")
        canvas.create_text(x0 + 10, y0 + 42, anchor="w", fill="#ddd6fe", text=f"{trajectory.source_path}  |  raw {trajectory.point_count} points  |  displayed {len(clean_points)} points")

    def _draw_named_replay(self, canvas: tk.Canvas, replay: PropNavNamedReplay, x0: float, y0: float, x1: float, y1: float) -> None:
        tracks: list[tuple[str, list[PropNavTrackPoint], str]] = []
        if replay.missile_track is not None:
            tracks.append(("missile", replay.missile_track.points, "#60a5fa"))
        if replay.target_track is not None:
            tracks.append(("target", replay.target_track.points, "#f97316"))

        all_points = [(point.x, point.y) for _, points, _ in tracks for point in points]
        if len(all_points) < 2:
            canvas.create_text(x0 + 10, y0 + 42, anchor="w", fill="#fca5a5", text="Named replay exists but does not contain enough x/y points to draw.")
            return

        for name, points, color in tracks:
            clean_points = self._clean_track_points([(point.x, point.y) for point in points])
            self._draw_single_path(canvas, clean_points, x0, y0, x1, y1, color, name, all_points)

        summary = f"{replay.source_path}  |  missile {replay.missile_track.point_count if replay.missile_track else 0} pts  |  target {replay.target_track.point_count if replay.target_track else 0} pts"
        canvas.create_text(x0 + 10, y0 + 42, anchor="w", fill="#ddd6fe", text=summary)
        canvas.create_text(x1 - 150, y0 + 18, anchor="w", fill="#60a5fa", text="blue: missile")
        canvas.create_text(x1 - 150, y0 + 38, anchor="w", fill="#f97316", text="orange: target")

    def _draw_single_path(
        self,
        canvas: tk.Canvas,
        points: list[tuple[float, float]],
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: str,
        label: str,
        bounds_points: list[tuple[float, float]] | None = None,
    ) -> None:
        if len(points) < 2:
            return
        bounds = bounds_points if bounds_points is not None else points
        xs = [point[0] for point in bounds]
        ys = [point[1] for point in bounds]
        min_x = min(xs)
        max_x = max(xs)
        min_y = min(ys)
        max_y = max(ys)
        span_x = max(max_x - min_x, 1.0)
        span_y = max(max_y - min_y, 1.0)

        def map_point(raw_x: float, raw_y: float) -> tuple[float, float]:
            px = x0 + 24.0 + ((raw_x - min_x) / span_x) * ((x1 - x0) - 48.0)
            py = y1 - 24.0 - ((raw_y - min_y) / span_y) * ((y1 - y0) - 84.0)
            return px, py

        mapped_pairs = [map_point(raw_x, raw_y) for raw_x, raw_y in points]
        mapped_flat: list[float] = []
        for px, py in mapped_pairs:
            mapped_flat.extend([px, py])

        if len(mapped_flat) >= 4:
            canvas.create_line(*mapped_flat, fill=color, width=2, smooth=True)

        marker_step = max(len(mapped_pairs) // 35, 1)
        for marker_index, (px, py) in enumerate(mapped_pairs[::marker_step]):
            radius = 2 if marker_index % 5 else 3
            canvas.create_oval(px - radius, py - radius, px + radius, py + radius, fill=color, outline="")

        start_x, start_y = mapped_pairs[0]
        end_x, end_y = mapped_pairs[-1]
        canvas.create_oval(start_x - 6, start_y - 6, start_x + 6, start_y + 6, fill="#22c55e", outline="")
        canvas.create_oval(end_x - 6, end_y - 6, end_x + 6, end_y + 6, fill=color, outline="")
        canvas.create_text(start_x + 8, start_y, anchor="w", fill="#bbf7d0", text=f"{label} start")
        canvas.create_text(end_x + 8, end_y, anchor="w", fill=color, text=f"{label} end")

    @staticmethod
    def _clean_track_points(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
        points = MatrixFirstLauncherGui._remove_duplicate_points(points)
        points = MatrixFirstLauncherGui._remove_large_jump_points(points)
        return MatrixFirstLauncherGui._downsample_points(points, 260)

    @staticmethod
    def _extract_clean_trajectory_points(numeric_points: list[tuple[float, ...]]) -> list[tuple[float, float]]:
        if not numeric_points:
            return []

        candidate_pairs = [(1, 2), (2, 3), (1, 3), (0, 1)]
        best_points: list[tuple[float, float]] = []
        best_score = -1.0

        for x_index, y_index in candidate_pairs:
            if any(len(values) <= max(x_index, y_index) for values in numeric_points):
                continue
            points = [(values[x_index], values[y_index]) for values in numeric_points]
            points = MatrixFirstLauncherGui._clean_track_points(points)
            if len(points) < 2:
                continue
            xs = [point[0] for point in points]
            ys = [point[1] for point in points]
            span_x = max(xs) - min(xs)
            span_y = max(ys) - min(ys)
            score = min(span_x, span_y) + (len(points) * 0.01)
            if score > best_score:
                best_score = score
                best_points = points

        return best_points

    @staticmethod
    def _remove_duplicate_points(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
        cleaned: list[tuple[float, float]] = []
        previous: tuple[float, float] | None = None
        for point in points:
            rounded = (round(point[0], 6), round(point[1], 6))
            if previous is not None and rounded == previous:
                continue
            cleaned.append(point)
            previous = rounded
        return cleaned

    @staticmethod
    def _remove_large_jump_points(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
        if len(points) < 4:
            return points
        distances: list[float] = []
        for index in range(1, len(points)):
            dx = points[index][0] - points[index - 1][0]
            dy = points[index][1] - points[index - 1][1]
            distances.append((dx * dx + dy * dy) ** 0.5)
        sorted_distances = sorted(distances)
        median_distance = sorted_distances[len(sorted_distances) // 2]
        if median_distance <= 0:
            return points
        max_allowed = median_distance * 30.0
        cleaned = [points[0]]
        for index in range(1, len(points)):
            dx = points[index][0] - cleaned[-1][0]
            dy = points[index][1] - cleaned[-1][1]
            distance = (dx * dx + dy * dy) ** 0.5
            if distance <= max_allowed:
                cleaned.append(points[index])
        return cleaned

    @staticmethod
    def _downsample_points(points: list[tuple[float, float]], max_points: int) -> list[tuple[float, float]]:
        if len(points) <= max_points:
            return points
        step = max(len(points) // max_points, 1)
        sampled = points[::step]
        if sampled[-1] != points[-1]:
            sampled.append(points[-1])
        return sampled

    @staticmethod
    def _lines(value: object) -> str:
        if isinstance(value, list):
            return "\n".join("* " + str(item) for item in value)
        return str(value)

    @staticmethod
    def _set_text(widget: tk.Text, text: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")


def run_matrix_builder() -> None:
    app = MatrixFirstLauncherGui()
    app.mainloop()
