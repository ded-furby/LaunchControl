from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from .adapters.propnav_tracks import PropNavNamedReplay, PropNavNamedTrack, PropNavTrackPoint


class PropNav3DViewer(ttk.Frame):
    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent)
        self.configure(style="Matrix.TFrame")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        self.current_replay: PropNavNamedReplay | None = None
        self.current_points: list[PropNavTrackPoint] = []
        self.missile_points: list[PropNavTrackPoint] = []
        self.target_points: list[PropNavTrackPoint] = []
        self.animation_index = 1
        self.animation_running = False
        self.animation_after_id: str | None = None
        self.animation_step = 12
        self.animation_delay_ms = 45
        self.default_elev = 22.0
        self.default_azim = -58.0

        self.header_frame = ttk.Frame(self, style="Matrix.TFrame")
        self.header_frame.grid(row=0, column=0, sticky="ew")
        self.header_frame.columnconfigure(0, weight=1)
        self.status_var = tk.StringVar(value="Select an available propNav case to view a 3D replay.")
        ttk.Label(self.header_frame, textvariable=self.status_var, style="Subtle.TLabel").grid(row=0, column=0, sticky="w")

        self.control_frame = ttk.Frame(self, style="Matrix.TFrame")
        self.control_frame.grid(row=1, column=0, sticky="ew", pady=(4, 4))
        self.control_frame.columnconfigure(6, weight=1)
        ttk.Button(self.control_frame, text="Play", command=self.play).grid(row=0, column=0, padx=(0, 4))
        ttk.Button(self.control_frame, text="Pause", command=self.pause).grid(row=0, column=1, padx=4)
        ttk.Button(self.control_frame, text="Step", command=self.step_once).grid(row=0, column=2, padx=4)
        ttk.Button(self.control_frame, text="Reset Replay", command=self.reset_replay).grid(row=0, column=3, padx=4)
        ttk.Button(self.control_frame, text="Reset 3D View", command=self.reset_view).grid(row=0, column=4, padx=4)
        ttk.Label(self.control_frame, text="Speed", style="Subtle.TLabel").grid(row=0, column=5, padx=(12, 4))
        self.speed_var = tk.StringVar(value="12")
        self.speed_box = ttk.Combobox(self.control_frame, textvariable=self.speed_var, width=6, values=("1", "4", "8", "12", "24", "48", "96"), state="readonly")
        self.speed_box.grid(row=0, column=6, sticky="w")
        self.speed_box.bind("<<ComboboxSelected>>", self._on_speed_changed)

        self.figure = Figure(figsize=(9, 6), dpi=100)
        self.figure.patch.set_facecolor("#0b1626")
        self.axis = self.figure.add_subplot(111, projection="3d")
        self._style_axis()

        self.toolbar_frame = ttk.Frame(self, style="Matrix.TFrame")
        self.toolbar_frame.grid(row=2, column=0, sticky="ew", pady=(4, 4))

        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.toolbar_frame, pack_toolbar=False)
        self.toolbar.update()
        self.toolbar.pack(side="left", fill="x", expand=False)

        widget = self.canvas.get_tk_widget()
        widget.configure(bg="#0b1626", highlightthickness=0)
        widget.grid(row=3, column=0, sticky="nsew")

        self.canvas.mpl_connect("scroll_event", self._on_scroll_zoom)
        self.canvas.mpl_connect("button_press_event", self._on_mouse_press)
        self.canvas.mpl_connect("key_press_event", self._on_key_press)

        self.draw_empty("Select an available propNav case to view a 3D replay.")

    def draw_empty(self, message: str) -> None:
        self.pause()
        self.current_replay = None
        self.current_points = []
        self.missile_points = []
        self.target_points = []
        self.animation_index = 1
        self.status_var.set(message)
        self.axis.clear()
        self._style_axis()
        self.axis.text2D(0.05, 0.92, message, transform=self.axis.transAxes, color="#dbeafe")
        self.axis.text2D(0.05, 0.86, "Mouse drag rotates. Mouse wheel zooms. Toolbar pan inspects close areas.", transform=self.axis.transAxes, color="#94a3b8")
        self.canvas.draw_idle()

    def draw_replay(self, replay: PropNavNamedReplay | None) -> None:
        self.pause()
        if replay is None:
            self.draw_empty("No named propNav replay is loaded.")
            return

        self.current_replay = replay
        self.missile_points = _downsample_track(replay.missile_track.points, 1600) if replay.missile_track is not None else []
        self.target_points = _downsample_track(replay.target_track.points, 1600) if replay.target_track is not None else []
        self.current_points = self.missile_points + self.target_points
        self.animation_index = 1

        if not self.current_points:
            self.draw_empty("Named replay has no drawable 3D points.")
            return

        self._draw_animation_frame()
        self.status_var.set(self._status_text())

    def play(self) -> None:
        if self.current_replay is None or not self.current_points:
            return
        if self.animation_running:
            return
        self.animation_running = True
        self._schedule_next_frame()

    def pause(self) -> None:
        self.animation_running = False
        if self.animation_after_id is not None:
            try:
                self.after_cancel(self.animation_after_id)
            except tk.TclError:
                pass
            self.animation_after_id = None

    def step_once(self) -> None:
        if self.current_replay is None or not self.current_points:
            return
        self.pause()
        self.animation_index = min(self.animation_index + self.animation_step, self._max_track_length())
        self._draw_animation_frame()

    def reset_replay(self) -> None:
        self.pause()
        if self.current_replay is None:
            self.draw_empty("Select an available propNav case to view a 3D replay.")
            return
        self.animation_index = 1
        self._draw_animation_frame()

    def reset_view(self) -> None:
        if self.current_replay is None:
            self.draw_empty("Select an available propNav case to view a 3D replay.")
            return
        self.axis.view_init(elev=self.default_elev, azim=self.default_azim)
        self._set_equalish_bounds(self.current_points)
        self.canvas.draw_idle()

    def _schedule_next_frame(self) -> None:
        if not self.animation_running:
            return
        self.animation_after_id = self.after(self.animation_delay_ms, self._animation_tick)

    def _animation_tick(self) -> None:
        if not self.animation_running:
            return
        self.animation_index = min(self.animation_index + self.animation_step, self._max_track_length())
        self._draw_animation_frame()
        if self.animation_index >= self._max_track_length():
            self.animation_running = False
            self.animation_after_id = None
            return
        self._schedule_next_frame()

    def _draw_animation_frame(self) -> None:
        self.axis.clear()
        self._style_axis()

        frame_points: list[PropNavTrackPoint] = []
        if self.missile_points:
            missile_frame = self.missile_points[: min(self.animation_index, len(self.missile_points))]
            frame_points.extend(missile_frame)
            self._plot_active_track(missile_frame, "missile", "#60a5fa")
        if self.target_points:
            target_frame = self.target_points[: min(self.animation_index, len(self.target_points))]
            frame_points.extend(target_frame)
            self._plot_active_track(target_frame, "target", "#f97316")

        if self.current_points:
            self._set_equalish_bounds(self.current_points)
        self.axis.view_init(elev=self.axis.elev, azim=self.axis.azim)
        self.axis.set_title("Active propNav 3D Replay", color="#f8fafc", pad=16)
        if frame_points:
            self.axis.legend(facecolor="#0b1626", edgecolor="#334155", labelcolor="#e0f2fe")
        self.status_var.set(self._status_text())
        self.canvas.draw_idle()

    def _plot_active_track(self, points: list[PropNavTrackPoint], label: str, color: str) -> None:
        if not points:
            return
        xs = [point.x for point in points]
        ys = [point.y for point in points]
        zs = [point.z if point.z is not None else 0.0 for point in points]

        if len(xs) >= 2:
            self.axis.plot(xs, ys, zs, linewidth=2.6, label=label, color=color)
        self.axis.scatter([xs[0]], [ys[0]], [zs[0]], s=36, marker="o", color=color)
        self.axis.scatter([xs[-1]], [ys[-1]], [zs[-1]], s=58, marker="o", color="#facc15")
        self.axis.text(xs[-1], ys[-1], zs[-1], f" {label} active", color="#facc15")
        if self.animation_index >= self._max_track_length():
            self.axis.scatter([xs[-1]], [ys[-1]], [zs[-1]], s=60, marker="x", color=color)
            self.axis.text(xs[-1], ys[-1], zs[-1], f" {label} end", color="#dbeafe")

    def _status_text(self) -> str:
        if self.current_replay is None:
            return "No replay loaded."
        max_length = self._max_track_length()
        percent = 0.0 if max_length <= 0 else min((self.animation_index / max_length) * 100.0, 100.0)
        state = "Running" if self.animation_running else "Paused"
        if self.animation_index >= max_length:
            state = "Complete"
        return (
            f"{state}    Frame {self.animation_index} of {max_length}    {percent:.1f}%    "
            f"Missile points: {len(self.missile_points)}    Target points: {len(self.target_points)}"
        )

    def _max_track_length(self) -> int:
        return max(len(self.missile_points), len(self.target_points), 1)

    def _on_speed_changed(self, event: object | None = None) -> None:
        try:
            self.animation_step = max(int(self.speed_var.get()), 1)
        except ValueError:
            self.animation_step = 12

    def _style_axis(self) -> None:
        self.axis.set_facecolor("#0b1626")
        self.axis.set_xlabel("X", color="#dbeafe")
        self.axis.set_ylabel("Y", color="#dbeafe")
        self.axis.set_zlabel("Z", color="#dbeafe")
        self.axis.tick_params(colors="#94a3b8")
        self.axis.xaxis.pane.set_facecolor((0.04, 0.09, 0.15, 1.0))
        self.axis.yaxis.pane.set_facecolor((0.04, 0.09, 0.15, 1.0))
        self.axis.zaxis.pane.set_facecolor((0.04, 0.09, 0.15, 1.0))
        self.axis.xaxis.pane.set_edgecolor("#334155")
        self.axis.yaxis.pane.set_edgecolor("#334155")
        self.axis.zaxis.pane.set_edgecolor("#334155")
        self.axis.grid(True)

    def _set_equalish_bounds(self, points: list[PropNavTrackPoint]) -> None:
        xs = [point.x for point in points]
        ys = [point.y for point in points]
        zs = [point.z if point.z is not None else 0.0 for point in points]

        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        min_z, max_z = min(zs), max(zs)
        span_x = max(max_x - min_x, 1.0)
        span_y = max(max_y - min_y, 1.0)
        span_z = max(max_z - min_z, 1.0)
        span = max(span_x, span_y, span_z)

        center_x = (min_x + max_x) / 2.0
        center_y = (min_y + max_y) / 2.0
        center_z = (min_z + max_z) / 2.0
        padding = span * 0.08
        half = (span / 2.0) + padding

        self.axis.set_xlim(center_x - half, center_x + half)
        self.axis.set_ylim(center_y - half, center_y + half)
        self.axis.set_zlim(center_z - half, center_z + half)

    def _on_scroll_zoom(self, event: object) -> None:
        button = getattr(event, "button", None)
        if button == "up":
            scale = 0.82
        elif button == "down":
            scale = 1.22
        else:
            step = getattr(event, "step", 0)
            scale = 0.82 if step > 0 else 1.22
        self._scale_axes(scale)
        self.canvas.draw_idle()

    def _scale_axes(self, scale: float) -> None:
        x_limits = self.axis.get_xlim3d()
        y_limits = self.axis.get_ylim3d()
        z_limits = self.axis.get_zlim3d()
        self.axis.set_xlim3d(_scaled_limits(x_limits, scale))
        self.axis.set_ylim3d(_scaled_limits(y_limits, scale))
        self.axis.set_zlim3d(_scaled_limits(z_limits, scale))

    def _on_mouse_press(self, event: object) -> None:
        self.canvas.get_tk_widget().focus_set()

    def _on_key_press(self, event: object) -> None:
        key = getattr(event, "key", "")
        if key in {"r", "R", "home"}:
            self.reset_view()
        if key in {" ", "space"}:
            if self.animation_running:
                self.pause()
            else:
                self.play()


def _scaled_limits(limits: tuple[float, float], scale: float) -> tuple[float, float]:
    low, high = limits
    center = (low + high) / 2.0
    half = ((high - low) / 2.0) * scale
    return center - half, center + half


def _downsample_track(points: list[PropNavTrackPoint], max_points: int) -> list[PropNavTrackPoint]:
    if len(points) <= max_points:
        return points
    step = max(len(points) // max_points, 1)
    sampled = points[::step]
    if sampled[-1] is not points[-1]:
        sampled.append(points[-1])
    return sampled
