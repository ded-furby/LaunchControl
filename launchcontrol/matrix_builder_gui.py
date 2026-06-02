from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .launcher_builder_gui_with_examples import LauncherBuilderGuiWithExamples
from .system_matrix import SystemMatrix, build_system_matrix


class MatrixFirstLauncherGui(LauncherBuilderGuiWithExamples):
    def __init__(self) -> None:
        self.matrix: SystemMatrix | None = None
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
