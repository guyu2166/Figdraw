"""Offline regression for mixed vector and raster exports. Run this file directly."""
from io import BytesIO
from xml.etree import ElementTree as ET

import fitz
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from distributions import panel_labels


def check_png(data, size, dpi, expected):
    # Only captions are red. Compare their actual glyph pixels against an
    # independent, fixed-position rendering of the expected strings.
    ref = plt.figure(figsize=size, dpi=dpi)
    try:
        for name, (x, y) in expected.items():
            ref.text(x / (72 * size[0]), 1 - y / (72 * size[1]), name,
                     color="red", fontsize=9, ha="center", va="baseline")
        ref.canvas.draw()
        with Image.open(data) as image:
            actual = np.asarray(image)
            target = np.asarray(ref.canvas.buffer_rgba())
            np.testing.assert_array_equal(actual[..., 0] - actual[..., 1],
                                          target[..., 0] - target[..., 1])
    finally:
        plt.close(ref)


def check_vectors(data, fmt, expected):
    if fmt == "svg":
        runs = [(t.text, float(t.get("x")), float(t.get("y")))
                for t in ET.parse(data).findall(".//{*}text") if t.text in expected]
    else:
        with fitz.open(stream=data.getvalue(), filetype="pdf") as doc:
            runs = [(s["text"], (s["bbox"][0] + s["bbox"][2]) / 2, s["origin"][1])
                    for b in doc[0].get_text("dict")["blocks"] for line in b["lines"]
                    for s in line["spans"] if s["text"] in expected]
    if sorted(name for name, *_ in runs) != sorted(expected):
        raise AssertionError(f"{fmt}: missing or duplicated captions: {runs}")
    for name, x, y in runs:
        np.testing.assert_allclose((x, y), expected[name], atol=0.5, err_msg=name)


def check(rows, order):
    fig, axes = plt.subplots(rows, 2, squeeze=False, figsize=(6, 2 * rows), dpi=100)
    fig.subplots_adjust(bottom=.46 / rows, top=1 - .1 / rows, hspace=1.5)
    titles = [f"G{i + 1}" for i in range(axes.size)]
    for left, right in axes:
        left.set_xlabel("Mode")
        right.set_xlabel("Mode" if rows > 1 else "Mode\n(number)")
    labels = panel_labels(fig, axes if rows > 1 else axes[0], titles, gap=2, fontsize=9)
    for label in labels:
        label.set_color("red")

    # Read the final row geometry only after every axis has drawn. Use points
    # from the upper left for all backends, independently of the annotations.
    expected = {}
    def measure(event):
        renderer = event.renderer
        pt = renderer.points_to_pixels(1)
        for i, row in enumerate(axes):
            bottom = min(ax.xaxis.label.get_window_extent(renderer).y0 for ax in row)
            for j, ax in enumerate(row):
                k = i * 2 + j
                x = ax.bbox.x0 + ax.bbox.width / 2
                expected[f"({chr(97 + k)}) {titles[k]}"] = (x / pt, (fig.bbox.height - bottom) / pt + 11)

    fig.canvas.mpl_connect("draw_event", measure)
    try:
        if rows > 1:  # Match the original pre-export layout inspection.
            fig.canvas.draw()
        for fmt, dpi in order:
            print(f"{rows}x2 {fmt} {dpi} dpi")
            data = BytesIO()
            expected.clear()
            fig.savefig(data, format=fmt, dpi=dpi)
            if len(expected) != axes.size:
                raise AssertionError("No final axis geometry for this export")
            data.seek(0)
            if fmt == "png":
                check_png(data, fig.get_size_inches(), dpi, expected)
            else:
                check_vectors(data, fmt, expected)
    finally:
        plt.close(fig)


if __name__ == "__main__":
    mpl.rcdefaults()
    mpl.rcParams.update({"svg.fonttype": "none", "pdf.fonttype": 42})
    sequence = [("svg", 300), ("pdf", 300), ("png", 300), ("png", 120)]
    for rows in (2, 1):
        check(rows, sequence)
        check(rows, sequence[::-1])
    print("OK: all panel captions matched.")
