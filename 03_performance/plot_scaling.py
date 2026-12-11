"""Create a vector chart from the archived or checked local timing results."""
from __future__ import annotations

import csv
import math
from pathlib import Path

from reportlab.graphics import renderSVG
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing, Group, Line, String
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.lib.colors import HexColor


HERE = Path(__file__).resolve().parent
SERIES = (
    ("pinhole", "GPS Pinhole", "#465363", "FilledSquare"),
    ("dof16", "Ours · DoF", "#245BB3", "FilledCircle"),
    ("mbcam48", "Ours · Camera Motion Blur", "#B55220", "FilledTriangle"),
)


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def chart(points, title, path):
    curve = [s for s in SERIES if len(points.get(s[0], ())) > 1]
    if not curve:
        return
    sizes = sorted({x for mode, *_ in curve for x, _ in points[mode]})
    drawing = Drawing(610, 375)
    plot = LinePlot()
    plot.x, plot.y, plot.width, plot.height = 75, 67, 485, 247
    plot.data = [points[m] for m, *_ in curve]
    plot.xValueAxis.valueMin = 0
    plot.xValueAxis.valueMax = sizes[-1] * 1.06
    plot.xValueAxis.valueSteps = sizes
    plot.xValueAxis.labelTextFormat = "%.1f"
    plot.yValueAxis.valueMin = 0
    ymax = max(y for mode, *_ in curve for _, y in points[mode])
    plot.yValueAxis.valueMax = 5 * math.ceil(1.08 * ymax / 5)
    plot.yValueAxis.visibleGrid = True
    plot.yValueAxis.gridStrokeColor = HexColor("#E0E5EB")
    for axis in (plot.xValueAxis, plot.yValueAxis):
        axis.strokeColor = HexColor("#334155")
        axis.labels.fontName = "Helvetica"
        axis.labels.fontSize = 12
    for index, (_, _, color, mark) in enumerate(curve):
        line = plot.lines[index]
        line.strokeColor = HexColor(color)
        line.strokeWidth = 2
        line.symbol = makeMarker(mark)
        line.symbol.fillColor = HexColor(color)
        line.symbol.size = 5
    drawing.add(plot)
    drawing.add(String(317, 346, title, textAnchor="middle", fontName="Helvetica-Bold", fontSize=15))
    drawing.add(String(317, 26, "Gaussians (millions)", textAnchor="middle", fontName="Helvetica", fontSize=13))
    ylabel = Group(String(0, 0, "GPU time per frame (ms)", textAnchor="middle", fontName="Helvetica", fontSize=13))
    ylabel.translate(24, 191)
    ylabel.rotate(90)
    drawing.add(ylabel)
    x = 90
    for _, label, color, _ in curve:
        drawing.add(Line(x, 326, x + 15, 326, strokeColor=HexColor(color), strokeWidth=2))
        drawing.add(String(x + 21, 323, label, fontName="Helvetica", fontSize=10))
        x += 108
    renderSVG.drawToFile(drawing, str(path))


def main():
    historical = HERE / "historical_a100"
    history = [r for r in read_rows(historical / "e8_ours_scaling.csv") if r["dataset_tag"].startswith("x")]
    columns = {"pinhole": "gps_pinhole_ms", "dof16": "ours_dof16_ms", "mbcam48": "ours_mbcam48_ms"}
    points = {mode: [(int(r["gaussians"]) / 1e6, float(r[column])) for r in history]
              for mode, column in columns.items()}
    chart(points, "Historical A100 · Patch 0010", historical / "a100_bicycle_scaling.svg")
    local = HERE / "local_rtx3060"
    path = local / "tile_scaling_summary.csv"
    if path.is_file():
        rows = read_rows(path)
        points = {mode: [(int(r["gaussians"]) / 1e6, float(r["gpu_ms_median_of_view_medians"]))
                         for r in rows if r["mode"] == mode] for mode, *_ in SERIES}
        chart(points, "RTX 3060 · G0", local / "rtx3060_bicycle_scaling.svg")


if __name__ == "__main__":
    main()
