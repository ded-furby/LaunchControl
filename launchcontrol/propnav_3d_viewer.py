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
        self.rowconfigure(1, weight=1)

        self.figure = Figure(figsize=(8, 5), dpi=100)
        self.figure.patch.set_facecolor("#0b1626")
        self.axis = self.figure.add_subplot(111, projection="3d")
        self._style_axis()

        self.toolbar_frame = ttk.Frame(self, style="Matrix.TFrame")
        self.toolbar_frame.grid(row=0, column=0, sticky="ew")

        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.toolbar_frame, pack_toolbar=False)
        self.toolbar.update()
        self.toolbar.pack(side="left", fill="x", expand=False)

        widget = self.canvas.get_tk_widget()
        widget.configure(bg="#0b1626", highlightthickness=0)
        widget.grid(row=1, column=0, sticky="nsew")

        self.draw_empty("Select an available propNav case to view a 3D replay.")

    def draw_empty(self, message: str) -> None:
        self.axis.clear()
        self._style_axis()
        self.axis.text2D(0.05, 0.92, message, transform=self.axis.transAxes, color="#dbeafe")
        self.canvas.draw_idle()

    def draw_replay(self, replay: PropNavNamedReplay | None) -> None:
        if replay is None:
            self.draw_empty("No named propNav replay is loaded.")
            return

        self.axis.clear()
        self._style_axis()

        plotted_points: list[PropNavTrackPoint] = []
        if replay.missile_track is not None:
            plotted_points.extend(replay.missile_track.points)
            self._plot_track(replay.missile_track, "missile")
        if replay.target_track is not None:
            plotted_points.extend(replay.target_track.points)
            self._plot_track(replay.target_track, "target")

        if not plotted_points:
            self.draw_empty("Named replay has no drawable 3D points.")
            return

        self._set_equalish_bounds(plotted_points)
        self.axis.set_title("Selected propNav 3D Replay", color="#f8fafc", pad=16)
        self.axis.legend(facecolor="#0b1626", edgecolor="#334155", labelcolor="#e0f2fe")
        self.axis.view_init(elev=22, azim=-58)
        self.canvas.draw_idle()

    def _plot_track(self, track: PropNavNamedTrack, label: str) -> None:
        points = _downsample_track(track.points, 900)
        xs = [point.x for point in points]
        ys = [point.y for point in points]
        zs = [point.z if point.z is not None else 0.0 for point in points]
        if len(xs) < 2:
            return

        self.axis.plot(xs, ys, zs, linewidth=2.0, label=label)
        self.axis.scatter([xs[0]], [ys[0]], [zs[0]], s=32, marker="o")
        self.axis.scatter([xs[-1]], [ys[-1]], [zs[-1]], s=44, marker="x")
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


def _downsample_track(points: list[PropNavTrackPoint], max_points: int) -> list[PropNavTrackPoint]:
    if len(points) <= max_points:
        return points
    step = max(len(points) // max_points, 1)
    sampled = points[::step]
    if sampled[-1] is not points[-1]:
        sampled.append(points[-1])
    return sampled
