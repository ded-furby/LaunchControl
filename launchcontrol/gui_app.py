from __future__ import annotations

import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any

from .controller_specs import DATA_POINT_CATALOG, evaluate_node, load_controller_specs, save_controller_spec
from .scenario import load_scenario
from .visual_simulation import VisualSimulation, VisualSimulationState


class LaunchControlGui(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("LaunchControl Visual Simulator")
        self.geometry("1200x760")
        self.minsize(1000, 640)

        self.scenario_path = Path("scenarios/simple-training-range.json")
        self.scenario = load_scenario(self.scenario_path)
        self.simulation = VisualSimulation(self.scenario)
        self.controllers = load_controller_specs()
        self.controller_spec = self.controllers[0]
        self.auto_running = False
        self.after_id: str | None = None
        self.current_state = VisualSimulationState()

        self._build_layout()
        self._refresh_controller_list()
        self._draw_controller_diagram({})
        self._draw_scene(self.current_state)
        self._populate_data_points({})
        self._log("Loaded scenario: " + self.scenario.name)

    def _build_layout(self) -> None:
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="ns")
        left.rowconfigure(7, weight=1)

        main = ttk.Frame(self, padding=10)
        main.grid(row=0, column=1, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(0, weight=3)
        main.rowconfigure(1, weight=2)
        main.rowconfigure(2, weight=1)

        ttk.Label(left, text="Controller").grid(row=0, column=0, sticky="w")
        self.controller_var = tk.StringVar()
        self.controller_combo = ttk.Combobox(left, textvariable=self.controller_var, state="readonly", width=32)
        self.controller_combo.grid(row=1, column=0, sticky="ew", pady=(4, 8))
        self.controller_combo.bind("<<ComboboxSelected>>", self._on_controller_selected)

        ttk.Button(left, text="Load Controller JSON", command=self._load_controller_file).grid(row=2, column=0, sticky="ew", pady=2)
        ttk.Button(left, text="Save Controller Copy", command=self._save_controller_copy).grid(row=3, column=0, sticky="ew", pady=2)
        ttk.Button(left, text="Open Controller Editor", command=self._open_controller_editor).grid(row=4, column=0, sticky="ew", pady=2)

        ttk.Separator(left).grid(row=5, column=0, sticky="ew", pady=10)

        ttk.Label(left, text="Simulation").grid(row=6, column=0, sticky="w")
        sim_buttons = ttk.Frame(left)
        sim_buttons.grid(row=7, column=0, sticky="new", pady=(4, 8))
        sim_buttons.columnconfigure(0, weight=1)
        sim_buttons.columnconfigure(1, weight=1)

        ttk.Button(sim_buttons, text="Step", command=self._step_once).grid(row=0, column=0, sticky="ew", padx=(0, 2))
        ttk.Button(sim_buttons, text="Run", command=self._toggle_run).grid(row=0, column=1, sticky="ew", padx=(2, 0))
        ttk.Button(sim_buttons, text="Reset", command=self._reset).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 0))

        ttk.Separator(left).grid(row=8, column=0, sticky="ew", pady=10)
        ttk.Label(left, text="Data points").grid(row=9, column=0, sticky="w")

        self.data_tree = ttk.Treeview(left, columns=("value",), show="tree headings", height=20)
        self.data_tree.heading("#0", text="Point")
        self.data_tree.heading("value", text="Value")
        self.data_tree.column("#0", width=170)
        self.data_tree.column("value", width=110)
        self.data_tree.grid(row=10, column=0, sticky="nsew", pady=(4, 0))

        self.scene_canvas = tk.Canvas(main, bg="#111827", highlightthickness=0)
        self.scene_canvas.grid(row=0, column=0, sticky="nsew")

        self.controller_canvas = tk.Canvas(main, bg="#0f172a", highlightthickness=0)
        self.controller_canvas.grid(row=1, column=0, sticky="nsew", pady=(10, 0))

        log_frame = ttk.Frame(main)
        log_frame.grid(row=2, column=0, sticky="nsew", pady=(10, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_box = tk.Text(log_frame, height=8, wrap="word")
        self.log_box.grid(row=0, column=0, sticky="nsew")
        log_scroll = ttk.Scrollbar(log_frame, command=self.log_box.yview)
        log_scroll.grid(row=0, column=1, sticky="ns")
        self.log_box.configure(yscrollcommand=log_scroll.set)

    def _refresh_controller_list(self) -> None:
        names = [str(spec.get("name", "Unnamed Controller")) for spec in self.controllers]
        self.controller_combo["values"] = names
        if names:
            self.controller_var.set(names[0])

    def _on_controller_selected(self, event: object | None = None) -> None:
        selected = self.controller_var.get()
        for spec in self.controllers:
            if spec.get("name") == selected:
                self.controller_spec = spec
                self._draw_controller_diagram(self.current_state.data_points)
                self._populate_data_points(self.current_state.data_points)
                self._log("Selected controller: " + selected)
                break

    def _load_controller_file(self) -> None:
        file_name = filedialog.askopenfilename(
            title="Load Controller JSON",
            filetypes=(("JSON files", "*.json"), ("All files", "*.*")),
        )
        if not file_name:
            return
        with open(file_name, "r", encoding="utf-8") as handle:
            spec = json.load(handle)
        spec["source_path"] = file_name
        self.controllers.append(spec)
        self.controller_spec = spec
        self._refresh_controller_list()
        self.controller_var.set(str(spec.get("name", "Loaded Controller")))
        self._draw_controller_diagram(self.current_state.data_points)
        self._populate_data_points(self.current_state.data_points)
        self._log("Loaded controller JSON: " + file_name)

    def _save_controller_copy(self) -> None:
        path = save_controller_spec(self.controller_spec)
        self._log("Saved controller copy: " + str(path))
        messagebox.showinfo("Controller saved", "Saved controller copy to:\n" + str(path))

    def _open_controller_editor(self) -> None:
        editor = tk.Toplevel(self)
        editor.title("Controller JSON Editor")
        editor.geometry("760x620")
        editor.columnconfigure(0, weight=1)
        editor.rowconfigure(0, weight=1)

        text = tk.Text(editor, wrap="none")
        text.grid(row=0, column=0, sticky="nsew")
        text.insert("1.0", json.dumps(self.controller_spec, indent=2))

        def apply_changes() -> None:
            try:
                updated = json.loads(text.get("1.0", "end"))
            except json.JSONDecodeError as exc:
                messagebox.showerror("Invalid JSON", str(exc))
                return
            self.controller_spec = updated
            self.controllers.append(updated)
            self._refresh_controller_list()
            self.controller_var.set(str(updated.get("name", "Edited Controller")))
            self._draw_controller_diagram(self.current_state.data_points)
            self._populate_data_points(self.current_state.data_points)
            self._log("Applied controller editor changes")
            editor.destroy()

        ttk.Button(editor, text="Apply Controller", command=apply_changes).grid(row=1, column=0, sticky="ew", padx=10, pady=10)

    def _step_once(self) -> None:
        self.current_state = self.simulation.step()
        self._draw_scene(self.current_state)
        self._draw_controller_diagram(self.current_state.data_points)
        self._populate_data_points(self.current_state.data_points)
        self._log(self.current_state.message)
        if self.current_state.complete:
            self.auto_running = False

    def _toggle_run(self) -> None:
        self.auto_running = not self.auto_running
        if self.auto_running:
            self._run_loop()

    def _run_loop(self) -> None:
        if not self.auto_running:
            return
        self._step_once()
        if not self.current_state.complete:
            self.after_id = self.after(500, self._run_loop)

    def _reset(self) -> None:
        self.auto_running = False
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.current_state = self.simulation.reset()
        self._draw_scene(self.current_state)
        self._draw_controller_diagram({})
        self._populate_data_points({})
        self._log("Simulation reset")

    def _draw_scene(self, state: VisualSimulationState) -> None:
        canvas = self.scene_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 900)
        height = max(canvas.winfo_height(), 340)

        canvas.create_text(20, 18, anchor="w", fill="#e5e7eb", font=("Segoe UI", 16, "bold"), text="Visual Training Scenario")
        canvas.create_text(20, 45, anchor="w", fill="#94a3b8", font=("Segoe UI", 10), text="Synthetic observations, estimated track, controller state, and toy vehicle path")

        margin = 60
        x_scale = (width - margin * 2) / 130.0
        y_scale = (height - margin * 2) / 160.0

        def map_point(x_value: float, y_value: float) -> tuple[float, float]:
            return margin + x_value * x_scale, height - margin - y_value * y_scale

        canvas.create_rectangle(margin, margin, width - margin, height - margin, outline="#334155")
        canvas.create_text(margin, height - margin + 24, anchor="w", fill="#64748b", text="fictional local coordinate grid")

        if state.measurement is not None and state.measurement.detected:
            sx, sy = map_point(state.measurement.x, state.measurement.y)
            canvas.create_oval(sx - 7, sy - 7, sx + 7, sy + 7, fill="#38bdf8", outline="")
            canvas.create_text(sx + 10, sy, anchor="w", fill="#bae6fd", text="sensor")

        if state.track is not None:
            tx, ty = map_point(state.track.x, state.track.y)
            canvas.create_oval(tx - 8, ty - 8, tx + 8, ty + 8, fill="#facc15", outline="")
            canvas.create_text(tx + 10, ty, anchor="w", fill="#fde68a", text="track")

        if state.vehicle is not None:
            vx, vy = map_point(state.vehicle.x, state.vehicle.y)
            canvas.create_rectangle(vx - 8, vy - 8, vx + 8, vy + 8, fill="#22c55e", outline="")
            canvas.create_text(vx + 10, vy, anchor="w", fill="#bbf7d0", text="vehicle sim")

        state_text = state.data_points.get("sequence.state", "ready")
        quality = state.data_points.get("track.quality", "")
        canvas.create_text(width - 20, 20, anchor="ne", fill="#e5e7eb", font=("Segoe UI", 12, "bold"), text="State: " + str(state_text))
        canvas.create_text(width - 20, 44, anchor="ne", fill="#94a3b8", text="Track quality: " + str(quality))

    def _draw_controller_diagram(self, data_points: dict[str, Any]) -> None:
        canvas = self.controller_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 900)
        height = max(canvas.winfo_height(), 220)
        nodes = self.controller_spec.get("nodes", [])
        if not isinstance(nodes, list):
            nodes = []

        canvas.create_text(20, 18, anchor="w", fill="#e5e7eb", font=("Segoe UI", 15, "bold"), text=str(self.controller_spec.get("name", "Controller")))
        canvas.create_text(20, 42, anchor="w", fill="#94a3b8", text=str(self.controller_spec.get("description", "")))

        if not nodes:
            canvas.create_text(20, 90, anchor="w", fill="#f87171", text="No nodes defined in controller JSON")
            return

        node_width = 180
        node_height = 92
        gap = max(24, int((width - 60 - len(nodes) * node_width) / max(len(nodes) - 1, 1)))
        y = 85
        x = 30

        previous_center: tuple[float, float] | None = None
        for node in nodes:
            ready = evaluate_node(node, data_points)
            fill = "#14532d" if ready else "#1e293b"
            outline = "#22c55e" if ready else "#475569"
            title = str(node.get("title", node.get("id", "Node")))
            point_ids = node.get("data_points", [])
            if not isinstance(point_ids, list):
                point_ids = []

            if previous_center is not None:
                canvas.create_line(previous_center[0], previous_center[1], x, y + node_height / 2, fill="#64748b", width=2, arrow=tk.LAST)

            canvas.create_rectangle(x, y, x + node_width, y + node_height, fill=fill, outline=outline, width=2)
            canvas.create_text(x + 10, y + 12, anchor="w", fill="#e5e7eb", font=("Segoe UI", 11, "bold"), text=title)

            line_y = y + 36
            for point_id in point_ids[:3]:
                value = data_points.get(str(point_id), "")
                canvas.create_text(x + 10, line_y, anchor="w", fill="#cbd5e1", font=("Segoe UI", 9), text=f"{point_id}: {value}")
                line_y += 18

            previous_center = (x + node_width, y + node_height / 2)
            x += node_width + gap

    def _populate_data_points(self, data_points: dict[str, Any]) -> None:
        self.data_tree.delete(*self.data_tree.get_children())
        selected_points = self.controller_spec.get("data_points", [])
        if not isinstance(selected_points, list):
            selected_points = []

        labels = {item["id"]: item["label"] for item in DATA_POINT_CATALOG}
        for point_id in selected_points:
            point_text = str(point_id)
            label = labels.get(point_text, point_text)
            value = data_points.get(point_text, "")
            self.data_tree.insert("", "end", text=label, values=(value,))

    def _log(self, message: str) -> None:
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")


def run_gui() -> None:
    app = LaunchControlGui()
    app.mainloop()
