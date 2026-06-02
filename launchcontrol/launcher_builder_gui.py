from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any

from .hardware_schema import (
    FIELD_HINTS,
    REQUIRED_FIELDS,
    check_hardware_readiness,
    empty_launcher_profile,
    load_hardware_profile,
    save_hardware_profile,
)
from .launcher_analysis import LauncherAnalysis, analyze_launcher
from .reporting import write_markdown_report
from .scenario import load_scenario
from .visual_simulation import VisualSimulation, VisualSimulationState


class LauncherBuilderGui(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("LaunchControl Launcher Builder")
        self.geometry("1360x860")
        self.minsize(1120, 720)

        self.profile_path = Path("hardware_profiles/example_incomplete_launcher.json")
        if self.profile_path.exists():
            self.profile = load_hardware_profile(self.profile_path)
        else:
            self.profile = empty_launcher_profile()

        self.field_vars: dict[tuple[str, str], tk.StringVar] = {}
        self.current_section = list(REQUIRED_FIELDS.keys())[0]
        self.readiness = check_hardware_readiness(self.profile)
        self.analysis: LauncherAnalysis = analyze_launcher(self.profile)

        self.scenario = load_scenario("scenarios/simple-training-range.json")
        self.simulation = VisualSimulation(self.scenario)
        self.current_state = VisualSimulationState()
        self.auto_running = False
        self.after_id: str | None = None

        self._build_layout()
        self._refresh_all()
        self._draw_launcher_overview()
        self._draw_simulation_scene(self.current_state)
        self._log("Loaded launcher hardware profile: " + str(self.profile_path))

    def _build_layout(self) -> None:
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="ns")
        left.columnconfigure(0, weight=1)
        left.rowconfigure(6, weight=1)

        right = ttk.Frame(self, padding=10)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)

        ttk.Label(left, text="Launcher Hardware", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(left, text="Simulation unlocks only after launcher data and analysis checks pass.", wraplength=330).grid(row=1, column=0, sticky="w", pady=(2, 10))

        button_frame = ttk.Frame(left)
        button_frame.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        ttk.Button(button_frame, text="Load Profile", command=self._load_profile).grid(row=0, column=0, sticky="ew", padx=(0, 3))
        ttk.Button(button_frame, text="Save Profile", command=self._save_profile).grid(row=0, column=1, sticky="ew", padx=(3, 0))
        ttk.Button(button_frame, text="New Blank", command=self._new_blank_profile).grid(row=1, column=0, sticky="ew", padx=(0, 3), pady=(4, 0))
        ttk.Button(button_frame, text="Export Report", command=self._export_report).grid(row=1, column=1, sticky="ew", padx=(3, 0), pady=(4, 0))

        ttk.Label(left, text="Readiness").grid(row=3, column=0, sticky="w")
        self.readiness_var = tk.StringVar(value="0% complete")
        self.readiness_bar = ttk.Progressbar(left, maximum=100)
        self.readiness_bar.grid(row=4, column=0, sticky="ew", pady=(4, 0))
        ttk.Label(left, textvariable=self.readiness_var).grid(row=5, column=0, sticky="new", pady=(4, 8))

        self.missing_tree = ttk.Treeview(left, columns=("field",), show="tree headings", height=15)
        self.missing_tree.heading("#0", text="Section")
        self.missing_tree.heading("field", text="Missing field")
        self.missing_tree.column("#0", width=150)
        self.missing_tree.column("field", width=180)
        self.missing_tree.grid(row=6, column=0, sticky="nsew", pady=(4, 8))
        self.missing_tree.bind("<<TreeviewSelect>>", self._on_missing_selected)

        self.guide_box = tk.Text(left, height=9, wrap="word")
        self.guide_box.grid(row=7, column=0, sticky="ew")
        self.guide_box.insert("1.0", "Select a missing field to see what the user needs to define first.")
        self.guide_box.configure(state="disabled")

        self.notebook = ttk.Notebook(right)
        self.notebook.grid(row=0, column=0, sticky="nsew")

        self.builder_tab = ttk.Frame(self.notebook, padding=10)
        self.analysis_tab = ttk.Frame(self.notebook, padding=10)
        self.sim_tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.builder_tab, text="Launcher Data")
        self.notebook.add(self.analysis_tab, text="Analysis")
        self.notebook.add(self.sim_tab, text="Visual Simulation")

        self._build_builder_tab()
        self._build_analysis_tab()
        self._build_sim_tab()

    def _build_builder_tab(self) -> None:
        self.builder_tab.columnconfigure(0, weight=0)
        self.builder_tab.columnconfigure(1, weight=1)
        self.builder_tab.rowconfigure(1, weight=1)

        ttk.Label(self.builder_tab, text="Build the launcher profile", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")

        section_frame = ttk.Frame(self.builder_tab)
        section_frame.grid(row=1, column=0, sticky="ns", pady=(10, 0), padx=(0, 10))
        ttk.Label(section_frame, text="Sections").pack(anchor="w")
        self.section_list = tk.Listbox(section_frame, height=16, width=28)
        self.section_list.pack(fill="y", expand=True, pady=(4, 0))
        for section in REQUIRED_FIELDS:
            self.section_list.insert("end", self._section_title(section))
        self.section_list.selection_set(0)
        self.section_list.bind("<<ListboxSelect>>", self._on_section_selected)

        form_outer = ttk.Frame(self.builder_tab)
        form_outer.grid(row=1, column=1, sticky="nsew", pady=(10, 0))
        form_outer.columnconfigure(0, weight=1)
        form_outer.rowconfigure(1, weight=1)

        self.section_title_var = tk.StringVar(value=self._section_title(self.current_section))
        ttk.Label(form_outer, textvariable=self.section_title_var, font=("Segoe UI", 13, "bold")).grid(row=0, column=0, sticky="w")

        self.form_frame = ttk.Frame(form_outer)
        self.form_frame.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        self.form_frame.columnconfigure(1, weight=1)
        self._render_section_form()

        self.overview_canvas = tk.Canvas(self.builder_tab, bg="#0f172a", height=220, highlightthickness=0)
        self.overview_canvas.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(14, 0))

    def _build_analysis_tab(self) -> None:
        self.analysis_tab.columnconfigure(0, weight=1)
        self.analysis_tab.columnconfigure(1, weight=1)
        self.analysis_tab.rowconfigure(1, weight=1)
        self.analysis_tab.rowconfigure(3, weight=1)

        self.analysis_status_var = tk.StringVar(value="Analysis not run")
        ttk.Label(self.analysis_tab, textvariable=self.analysis_status_var, font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")

        ttk.Label(self.analysis_tab, text="Blocking issues").grid(row=1, column=0, sticky="nw")
        ttk.Label(self.analysis_tab, text="Recommendations").grid(row=1, column=1, sticky="nw")

        self.issues_box = tk.Text(self.analysis_tab, height=13, wrap="word")
        self.issues_box.grid(row=2, column=0, sticky="nsew", padx=(0, 6), pady=(4, 10))
        self.recommendations_box = tk.Text(self.analysis_tab, height=13, wrap="word")
        self.recommendations_box.grid(row=2, column=1, sticky="nsew", padx=(6, 0), pady=(4, 10))

        ttk.Label(self.analysis_tab, text="Calculated summaries").grid(row=3, column=0, columnspan=2, sticky="nw")
        self.summary_tree = ttk.Treeview(self.analysis_tab, columns=("value",), show="tree headings", height=14)
        self.summary_tree.heading("#0", text="Metric")
        self.summary_tree.heading("value", text="Value")
        self.summary_tree.column("#0", width=320)
        self.summary_tree.column("value", width=180)
        self.summary_tree.grid(row=4, column=0, columnspan=2, sticky="nsew", pady=(4, 0))

    def _build_sim_tab(self) -> None:
        self.sim_tab.columnconfigure(0, weight=1)
        self.sim_tab.rowconfigure(1, weight=1)
        self.sim_tab.rowconfigure(2, weight=0)

        self.sim_status_var = tk.StringVar()
        ttk.Label(self.sim_tab, textvariable=self.sim_status_var, font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")

        self.sim_canvas = tk.Canvas(self.sim_tab, bg="#111827", highlightthickness=0)
        self.sim_canvas.grid(row=1, column=0, sticky="nsew", pady=(8, 8))

        controls = ttk.Frame(self.sim_tab)
        controls.grid(row=2, column=0, sticky="ew")
        controls.columnconfigure(0, weight=1)
        controls.columnconfigure(1, weight=1)
        controls.columnconfigure(2, weight=1)
        self.step_button = ttk.Button(controls, text="Step Simulation", command=self._step_once)
        self.run_button = ttk.Button(controls, text="Run Simulation", command=self._toggle_run)
        self.reset_button = ttk.Button(controls, text="Reset", command=self._reset_simulation)
        self.step_button.grid(row=0, column=0, sticky="ew", padx=3)
        self.run_button.grid(row=0, column=1, sticky="ew", padx=3)
        self.reset_button.grid(row=0, column=2, sticky="ew", padx=3)

        self.log_box = tk.Text(self.sim_tab, height=8, wrap="word")
        self.log_box.grid(row=3, column=0, sticky="ew", pady=(8, 0))

    def _render_section_form(self) -> None:
        for child in self.form_frame.winfo_children():
            child.destroy()

        fields = REQUIRED_FIELDS[self.current_section]
        section_values = self.profile["sections"][self.current_section]
        for row, field in enumerate(fields):
            label = field.replace("_", " ").title()
            ttk.Label(self.form_frame, text=label).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 8))
            var = tk.StringVar(value=str(section_values.get(field, "")))
            self.field_vars[(self.current_section, field)] = var
            entry = ttk.Entry(self.form_frame, textvariable=var)
            entry.grid(row=row, column=1, sticky="ew", pady=4)
            entry.bind("<KeyRelease>", lambda event: self._on_field_changed())
            ttk.Label(self.form_frame, text=FIELD_HINTS.get(field, ""), wraplength=420, foreground="#64748b").grid(row=row, column=2, sticky="w", pady=4, padx=(8, 0))

    def _on_section_selected(self, event: object | None = None) -> None:
        selection = self.section_list.curselection()
        if not selection:
            return
        self._sync_profile_from_vars()
        self.current_section = list(REQUIRED_FIELDS.keys())[selection[0]]
        self.section_title_var.set(self._section_title(self.current_section))
        self._render_section_form()

    def _on_field_changed(self) -> None:
        self._refresh_all()
        self._draw_launcher_overview()
        self._draw_simulation_scene(self.current_state)

    def _sync_profile_from_vars(self) -> None:
        for (section, field), var in self.field_vars.items():
            if section in self.profile["sections"] and field in self.profile["sections"][section]:
                self.profile["sections"][section][field] = var.get()

    def _refresh_all(self) -> None:
        self._sync_profile_from_vars()
        self.readiness = check_hardware_readiness(self.profile)
        self.analysis = analyze_launcher(self.profile)
        self._refresh_readiness_widgets()
        self._refresh_analysis_widgets()

    def _refresh_readiness_widgets(self) -> None:
        self.readiness_bar["value"] = self.readiness["score"]
        self.readiness_var.set(f"{self.readiness['score']}% complete  |  {self.readiness['completed']} of {self.readiness['total']} fields")

        self.missing_tree.delete(*self.missing_tree.get_children())
        for item in self.readiness["missing"]:
            self.missing_tree.insert("", "end", text=self._section_title(item["section"]), values=(item["field"].replace("_", " "),), tags=(item["section"], item["field"]))

        ready = bool(self.analysis.simulation_ready)
        state = "normal" if ready else "disabled"
        if hasattr(self, "step_button"):
            self.step_button.configure(state=state)
            self.run_button.configure(state=state)
            self.sim_status_var.set("Simulation unlocked. Launcher profile and analysis checks passed." if ready else "Simulation locked. Complete missing fields and resolve blocking analysis issues first.")

    def _refresh_analysis_widgets(self) -> None:
        if not hasattr(self, "issues_box"):
            return
        data = self.analysis.to_dict()
        ready_text = "ready" if data["simulation_ready"] else "not ready"
        self.analysis_status_var.set(f"Launcher analysis: {ready_text}  |  {data['readiness']['score']}% profile complete")

        self.issues_box.configure(state="normal")
        self.issues_box.delete("1.0", "end")
        if data["blocking_issues"]:
            for issue in data["blocking_issues"]:
                self.issues_box.insert("end", "* " + issue + "\n")
        else:
            self.issues_box.insert("end", "No blocking issues.\n")
        self.issues_box.configure(state="disabled")

        self.recommendations_box.configure(state="normal")
        self.recommendations_box.delete("1.0", "end")
        if data["recommendations"]:
            for recommendation in data["recommendations"]:
                self.recommendations_box.insert("end", "* " + recommendation + "\n")
        else:
            self.recommendations_box.insert("end", "No recommendations generated.\n")
        self.recommendations_box.configure(state="disabled")

        self.summary_tree.delete(*self.summary_tree.get_children())
        self._summary("Required digital inputs", data["io"]["required_digital_inputs"])
        self._summary("Available digital inputs", data["io"]["available_digital_inputs"])
        self._summary("Required digital outputs", data["io"]["required_digital_outputs"])
        self._summary("Available digital outputs", data["io"]["available_digital_outputs"])
        self._summary("Required analog inputs", data["io"]["required_analog_inputs"])
        self._summary("Available analog inputs", data["io"]["available_analog_inputs"])
        self._summary("Peak power W", data["power"]["peak_power_w"])
        self._summary("Average power W", data["power"]["average_power_w"])
        self._summary("Energy estimate Wh", data["power"]["estimated_energy_wh"])
        self._summary("Angle travel deg", data["geometry"]["required_angle_travel_deg"])
        self._summary("Approx required moment in lb", data["geometry"]["approximate_required_moment_in_lb"])
        self._summary("Approx available moment in lb", data["geometry"]["approximate_available_moment_in_lb"])
        self._summary("Fault injection enabled", data["faults"]["enabled"])
        self._summary("Fault cases", len(data["faults"]["cases"]))

    def _summary(self, label: str, value: object) -> None:
        self.summary_tree.insert("", "end", text=label, values=(str(value),))

    def _on_missing_selected(self, event: object | None = None) -> None:
        selected = self.missing_tree.selection()
        if not selected:
            return
        tags = self.missing_tree.item(selected[0], "tags")
        if len(tags) < 2:
            return
        section = str(tags[0])
        field = str(tags[1])
        hint = FIELD_HINTS.get(field, "Enter this value before running the simulator.")
        self.guide_box.configure(state="normal")
        self.guide_box.delete("1.0", "end")
        self.guide_box.insert("1.0", f"Section: {self._section_title(section)}\nField: {field.replace('_', ' ')}\n\nWhat to figure out first:\n{hint}")
        self.guide_box.configure(state="disabled")
        self._select_section(section)

    def _select_section(self, section: str) -> None:
        sections = list(REQUIRED_FIELDS.keys())
        if section not in sections:
            return
        index = sections.index(section)
        self.section_list.selection_clear(0, "end")
        self.section_list.selection_set(index)
        self.section_list.see(index)
        self._sync_profile_from_vars()
        self.current_section = section
        self.section_title_var.set(self._section_title(section))
        self._render_section_form()

    def _load_profile(self) -> None:
        path = filedialog.askopenfilename(title="Load launcher hardware profile", filetypes=(("JSON files", "*.json"), ("All files", "*.*")))
        if not path:
            return
        self.profile_path = Path(path)
        self.profile = load_hardware_profile(self.profile_path)
        self.field_vars.clear()
        self._render_section_form()
        self._refresh_all()
        self._draw_launcher_overview()
        self._draw_simulation_scene(self.current_state)
        self._log("Loaded profile: " + str(path))

    def _save_profile(self) -> None:
        self._sync_profile_from_vars()
        path = filedialog.asksaveasfilename(title="Save launcher hardware profile", defaultextension=".json", filetypes=(("JSON files", "*.json"), ("All files", "*.*")))
        if not path:
            return
        save_hardware_profile(self.profile, path)
        self.profile_path = Path(path)
        self._log("Saved profile: " + str(path))

    def _new_blank_profile(self) -> None:
        self.profile = empty_launcher_profile()
        self.profile_path = Path("hardware_profiles/custom_launcher_profile.json")
        self.field_vars.clear()
        self._render_section_form()
        self._refresh_all()
        self._draw_launcher_overview()
        self._draw_simulation_scene(self.current_state)
        self._log("Started a blank launcher hardware profile")

    def _export_report(self) -> None:
        self._refresh_all()
        path = filedialog.asksaveasfilename(title="Export launcher readiness report", defaultextension=".md", filetypes=(("Markdown files", "*.md"), ("All files", "*.*")))
        if not path:
            return
        write_markdown_report(path, self.profile, self.analysis)
        self._log("Exported readiness report: " + str(path))
        messagebox.showinfo("Report exported", "Report exported to:\n" + str(path))

    def _step_once(self) -> None:
        if not self._simulation_allowed():
            return
        self.current_state = self.simulation.step()
        self._draw_simulation_scene(self.current_state)
        self._log(self.current_state.message)

    def _toggle_run(self) -> None:
        if not self._simulation_allowed():
            return
        self.auto_running = not self.auto_running
        if self.auto_running:
            self._run_loop()

    def _run_loop(self) -> None:
        if not self.auto_running:
            return
        self._step_once()
        if not self.current_state.complete:
            self.after_id = self.after(500, self._run_loop)
        else:
            self.auto_running = False

    def _reset_simulation(self) -> None:
        self.auto_running = False
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.current_state = self.simulation.reset()
        self._draw_simulation_scene(self.current_state)
        self._log("Simulation reset")

    def _simulation_allowed(self) -> bool:
        self._refresh_all()
        if not self.analysis.simulation_ready:
            messagebox.showwarning("Simulation locked", "Resolve missing fields and blocking launcher analysis issues before running the simulator.")
            self.notebook.select(self.analysis_tab)
            return False
        return True

    def _draw_launcher_overview(self) -> None:
        canvas = self.overview_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 900)
        height = 220
        canvas.create_text(20, 18, anchor="w", fill="#e5e7eb", font=("Segoe UI", 14, "bold"), text="Launcher Readiness Flow")

        sections = list(REQUIRED_FIELDS.keys())
        node_width = 135
        node_height = 55
        gap = max(10, int((width - 50 - len(sections) * node_width) / max(len(sections) - 1, 1)))
        x = 20
        y = 75
        section_missing = {item["section"] for item in self.readiness["missing"]}

        previous_center: tuple[float, float] | None = None
        for section in sections:
            complete = section not in section_missing
            fill = "#14532d" if complete else "#7f1d1d"
            outline = "#22c55e" if complete else "#ef4444"
            if previous_center is not None:
                canvas.create_line(previous_center[0], previous_center[1], x, y + node_height / 2, fill="#64748b", width=2, arrow=tk.LAST)
            canvas.create_rectangle(x, y, x + node_width, y + node_height, fill=fill, outline=outline, width=2)
            canvas.create_text(x + node_width / 2, y + 18, fill="#f8fafc", text=self._short_section_title(section), font=("Segoe UI", 9, "bold"))
            canvas.create_text(x + node_width / 2, y + 38, fill="#cbd5e1", text="complete" if complete else "missing data", font=("Segoe UI", 8))
            previous_center = (x + node_width, y + node_height / 2)
            x += node_width + gap

    def _draw_simulation_scene(self, state: VisualSimulationState) -> None:
        canvas = self.sim_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 900)
        height = max(canvas.winfo_height(), 420)
        canvas.create_text(20, 22, anchor="w", fill="#e5e7eb", font=("Segoe UI", 16, "bold"), text="Launcher Focused Visual Simulation")
        canvas.create_text(20, 50, anchor="w", fill="#94a3b8", text="The scenario remains locked until the launcher profile passes readiness and analysis checks.")

        base_y = height - 90
        canvas.create_rectangle(80, base_y - 30, 300, base_y + 30, fill="#1f2937", outline="#64748b", width=2)
        canvas.create_text(190, base_y, fill="#e5e7eb", text="Launcher Base")
        canvas.create_line(300, base_y - 20, 480, base_y - 110, fill="#38bdf8", width=8)
        canvas.create_oval(470, base_y - 125, 500, base_y - 95, fill="#facc15", outline="")
        canvas.create_text(505, base_y - 110, anchor="w", fill="#fde68a", text="elevation interface")

        state_text = state.data_points.get("sequence.state", "ready")
        canvas.create_text(width - 30, 28, anchor="ne", fill="#e5e7eb", font=("Segoe UI", 12, "bold"), text="State: " + str(state_text))

        if state.vehicle is not None:
            vx = 520 + state.vehicle.x * 2.0
            vy = base_y - 120 - state.vehicle.y * 0.9
            canvas.create_rectangle(vx - 8, vy - 8, vx + 8, vy + 8, fill="#22c55e", outline="")
            canvas.create_text(vx + 12, vy, anchor="w", fill="#bbf7d0", text="sim object")

        if not self.analysis.simulation_ready:
            canvas.create_rectangle(320, 150, width - 80, 285, fill="#7f1d1d", outline="#ef4444", width=2)
            canvas.create_text(340, 180, anchor="w", fill="#fee2e2", font=("Segoe UI", 14, "bold"), text="Simulation Locked")
            canvas.create_text(340, 215, anchor="w", fill="#fecaca", text="Complete missing data and resolve blocking analysis issues first.")
            first_issue = self.analysis.blocking_issues[0] if self.analysis.blocking_issues else "No blocking issue text available."
            canvas.create_text(340, 248, anchor="w", fill="#fecaca", text="First issue: " + first_issue[:90])

    def _log(self, message: str) -> None:
        if hasattr(self, "log_box"):
            self.log_box.insert("end", message + "\n")
            self.log_box.see("end")

    @staticmethod
    def _section_title(section: str) -> str:
        return section.replace("_", " ").title()

    @staticmethod
    def _short_section_title(section: str) -> str:
        words = section.replace("_", " ").title().split()
        if len(words) > 2:
            return " ".join(words[:2])
        return " ".join(words)


def run_launcher_builder() -> None:
    app = LauncherBuilderGui()
    app.mainloop()
