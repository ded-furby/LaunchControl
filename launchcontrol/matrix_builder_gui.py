from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .adapters.propnav_adapter import PropNavTrajectory, load_first_propnav_trajectory
from .launcher_builder_gui_with_examples import LauncherBuilderGuiWithExamples
from .system_matrix import SystemMatrix, build_system_matrix
from .visual_simulation import VisualSimulationState


class MatrixFirstLauncherGui(LauncherBuilderGuiWithExamples):
    def __init__(self) -> None:
        self.matrix: SystemMatrix | None = None
        self.propnav_trajectory: PropNavTrajectory | None = None
        super().__init__()
        self._add_system_matrix_tab()
        self._refresh_all()
        self.notebook.select(self.matrix_tab)

    def _add_system_matrix_tab(self) -> None:
        self.matrix_tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.insert(0, self.matrix_tab, text="System Matrix")
        self.matrix_tab.columnconfigure(0, weight=1)
        self.matrix_tab.rowconfigure(2, weight=1)
        self.matrix_tab.rowconfigure(5, weight=1)

        self.matrix_status_var = tk.StringVar(value="System matrix not loaded")
        ttk.Label(self.matrix_tab, textvariable=self.matrix_status_var, font=("Segoe UI", 15, "bold")).grid(row=0, column=0, sticky="w")

        self.matrix_next_action_var = tk.StringVar(value="")
        ttk.Label(self.matrix_tab, textvariable=self.matrix_next_action_var, wraplength=900).grid(row=1, column=0, sticky="w", pady=(4, 8))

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
        self.matrix_tree.column("#0", width=210)
        self.matrix_tree.column("complete", width=90)
        self.matrix_tree.column("status", width=110)
        self.matrix_tree.column("next", width=430)
        self.matrix_tree.column("blocks", width=340)
        self.matrix_tree.grid(row=2, column=0, sticky="nsew", pady=(4, 10))
        self.matrix_tree.bind("<<TreeviewSelect>>", self._on_matrix_selected)

        details_frame = ttk.Frame(self.matrix_tab)
        details_frame.grid(row=3, column=0, sticky="ew")
        details_frame.columnconfigure(0, weight=1)
        details_frame.columnconfigure(1, weight=1)
        details_frame.columnconfigure(2, weight=1)

        ttk.Label(details_frame, text="Why it matters").grid(row=0, column=0, sticky="w")
        ttk.Label(details_frame, text="Required inputs").grid(row=0, column=1, sticky="w")
        ttk.Label(details_frame, text="Tests").grid(row=0, column=2, sticky="w")

        self.matrix_why_box = tk.Text(details_frame, height=7, wrap="word")
        self.matrix_inputs_box = tk.Text(details_frame, height=7, wrap="word")
        self.matrix_tests_box = tk.Text(details_frame, height=7, wrap="word")
        self.matrix_why_box.grid(row=1, column=0, sticky="ew", padx=(0, 5), pady=(4, 0))
        self.matrix_inputs_box.grid(row=1, column=1, sticky="ew", padx=5, pady=(4, 0))
        self.matrix_tests_box.grid(row=1, column=2, sticky="ew", padx=(5, 0), pady=(4, 0))

        ttk.Label(self.matrix_tab, text="Issues for selected subsystem").grid(row=4, column=0, sticky="w", pady=(10, 0))
        self.matrix_issues_box = tk.Text(self.matrix_tab, height=8, wrap="word")
        self.matrix_issues_box.grid(row=5, column=0, sticky="nsew", pady=(4, 0))

    def _refresh_all(self) -> None:
        super()._refresh_all()
        self.propnav_trajectory = load_first_propnav_trajectory()
        if hasattr(self, "matrix_tree"):
            self.matrix = build_system_matrix(self.profile, self.analysis)
            self._refresh_matrix_widgets()

    def _refresh_matrix_widgets(self) -> None:
        if self.matrix is None:
            return
        data = self.matrix.to_dict()
        ready_text = "ready" if data["simulation_ready"] else "not ready"
        self.matrix_status_var.set(f"System matrix: {ready_text}  |  {data['overall_percent']}% overall")
        self.matrix_next_action_var.set("Next action: " + data["next_action"])

        self.matrix_tree.delete(*self.matrix_tree.get_children())
        for index, row in enumerate(data["rows"]):
            self.matrix_tree.insert(
                "",
                "end",
                iid=str(index),
                text=row["subsystem"],
                values=(
                    f"{row['complete_percent']}%",
                    row["status"],
                    row["next_input"],
                    ", ".join(row["blocks"]),
                ),
            )
        if data["rows"]:
            self.matrix_tree.selection_set("0")
            self._show_matrix_row(data["rows"][0])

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
        canvas.create_text(x0 + 10, y0 + 18, anchor="w", fill="#cbd5e1", font=("Segoe UI", 10, "bold"), text="External propNav trajectory replay")

        trajectory = self.propnav_trajectory
        if trajectory is None or trajectory.point_count == 0:
            canvas.create_text(
                x0 + 10,
                y0 + 42,
                anchor="w",
                fill="#94a3b8",
                text="No TXYZ.OUT file loaded. Drop a propNav trajectory file into sample_data/propnav.",
            )
            return

        numeric_points = [point.values for point in trajectory.points if len(point.values) >= 3]
        if len(numeric_points) < 2:
            canvas.create_text(
                x0 + 10,
                y0 + 42,
                anchor="w",
                fill="#fca5a5",
                text="Loaded propNav file does not have enough numeric columns to draw a trajectory.",
            )
            return

        # TXYZ files vary. Use the first two spatial looking columns after an optional time/index column.
        column_offset = 1 if len(numeric_points[0]) >= 4 else 0
        xs = [values[column_offset] for values in numeric_points]
        ys = [values[column_offset + 1] for values in numeric_points]

        min_x = min(xs)
        max_x = max(xs)
        min_y = min(ys)
        max_y = max(ys)
        span_x = max(max_x - min_x, 1.0)
        span_y = max(max_y - min_y, 1.0)

        def map_point(raw_x: float, raw_y: float) -> tuple[float, float]:
            px = x0 + 20.0 + ((raw_x - min_x) / span_x) * ((x1 - x0) - 40.0)
            py = y1 - 20.0 - ((raw_y - min_y) / span_y) * ((y1 - y0) - 70.0)
            return px, py

        mapped: list[float] = []
        for raw_x, raw_y in zip(xs, ys):
            px, py = map_point(raw_x, raw_y)
            mapped.extend([px, py])

        if len(mapped) >= 4:
            canvas.create_line(*mapped, fill="#a78bfa", width=2)

        start_x, start_y = map_point(xs[0], ys[0])
        end_x, end_y = map_point(xs[-1], ys[-1])
        canvas.create_oval(start_x - 5, start_y - 5, start_x + 5, start_y + 5, fill="#22c55e", outline="")
        canvas.create_oval(end_x - 5, end_y - 5, end_x + 5, end_y + 5, fill="#f97316", outline="")
        canvas.create_text(x0 + 10, y0 + 42, anchor="w", fill="#ddd6fe", text=f"{trajectory.source_path}  |  {trajectory.point_count} points  |  {trajectory.column_count} columns")
        canvas.create_text(start_x + 8, start_y, anchor="w", fill="#bbf7d0", text="start")
        canvas.create_text(end_x + 8, end_y, anchor="w", fill="#fed7aa", text="end")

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
