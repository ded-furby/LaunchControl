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
        self.rowconfigure(2, weight=1)

        self.current_replay: PropNavNamedReplay | None = None
        self.current_points: list[PropNavTrackPoint] = []
        self.default_elev = 22.0
        self.default_azim = -58.0

        self.header_frame = ttk.Frame(self, style="Matrix.TFrame")
        self.header_frame.grid(row=0, column=0, sticky="ew")
        self.header_frame.columnconfigure(0, weight=1)
        self.status_var = tk.StringVar(value="Select an available propNav case to view a 3D replay.")
        ttk.Label(self.header_frame, textvariable=self.status_var, style="Subtle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(self.header_frame, text="Reset 3D View", command=self.reset_view).grid(row=0, column=1, sticky="e")

        self.figure = Figure(figsize=(9, 6), dpi=100)
        self.figure.patch.set_facecolor("#0b1626")
        self.axis = self.figure.add_subplot(111, projection="3d")
        self._style_axis()

        self.toolbar_frame = ttk.Frame(self, style="Matrix.TFrame")
        self.toolbar_frame.grid(row=1, column=0, sticky="ew", pady=(4, 4))

        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.toolbar_frame, pack_toolbar=False)
        self.toolbar.update()
        self.toolbar.pack(side="left", fill="x", expand=False)

        widget = self.canvas.get_tk_widget()
        widget.configure(bg="#0b1626", highlightthickness=0)
        widget.grid(row=2, column=0, sticky="nsew")

        self.canvas.mpl_connect("scroll_event", self._on_scroll_zoom)
        self.canvas.mpl_connect("button_press_event", self._on_mouse_press)
        self.canvas.mpl_connect("key_press_event", self._on_key_press)

        self.draw_empty("Select an available propNav case to view a 3D replay.")

    def draw_empty(self, message: str) -> None:
        self.current_replay = None
        self.current_points = []
        self.status_var.set(message)
        self.axis.clear()
        self._style_axis()
        self.axis.text2D(0.05, 0.92, message, transform=self.axis.transAxes, color="#dbeafe")
        self.axis.text2D(0.05, 0.86, "Mouse drag rotates. Mouse wheel zooms. Toolbar pan inspects close areas.", transform=self.axis.transAxes, color="#94a3b8")
        self.canvas.draw_idle()

    def draw_replay(self, replay: PropNavNamedReplay | None) -> None:
        if replay is None:
            self.draw_empty("No named propNav replay is loaded.")
            return

        self.current_replay = replay
        self.axis.clear()
        self._style_axis()

        plotted_points: list[PropNavTrackPoint] = []
        if replay.missile_track is not None:
            missile_points = _downsample_track(replay.missile_track.points, 1400)
            plotted_points.extend(missile_points)
            self._plot_track(replay.missile_track, missile_points, "missile")
        if replay.target_track is not None:
            target_points = _downsample_track(replay.target_track.points, 1400)
            plotted_points.extend(target_points)
            self._plot_track(replay.target_track, target_points, "target")

        if not plotted_points:
            self.draw_empty("Named replay has no drawable 3D points.")
            return

        self.current_points = plotted_points
        self._set_equalish_bounds(plotted_points)
        self.axis.set_title("Selected propNav 3D Replay", color="#f8fafc", pad=16)
        self.axis.legend(facecolor="#0b1626", edgecolor="#334155", labelcolor="#e0f2fe")
        self.axis.view_init(elev=self.default_elev, azim=self.default_azim)
        self.status_var.set(
            f"Loaded {replay.source_path}    Missile points: {replay.missile_track.point_count if replay.missile_track else 0}    Target points: {replay.target_track.point_count if replay.target_track else 0}"
        )
        self.canvas.draw_idle()

    def reset_view(self) -> None:
        if self.current_replay is None:
            self.draw_empty("Select an available propNav case to view a 3D replay.")
            return
        self.draw_replay(self.current_replay)

    def _plot_track(self, track: PropNavNamedTrack, points: list[PropNavTrackPoint], label: str) -> None:
        xs = [point.x for point in points]
        ys = [point.y for point in points]
        zs = [point.z if point.z is not None else 0.0 for point in points]
        if len(xs) < 2:
            return

        self.axis.plot(xs, ys, zs, linewidth=2.0, label=label)
        self.axis.scatter([xs[0]], [ys[0]], [zs[0]], s=36, marker="o")
        self.axis.scatter([xs[-1]], [ys[-1]], [zs[-1]], s=52, marker="x")
        self.axis.text(xs[0], ys[0], zs[0], f" {label} start", color="#dbeafe")
        self.axis.text(xs[-1], ys[-1], zs[-1], f" {label} end", color="#dbeafe")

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
