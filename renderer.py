from pathlib import Path
from typing import List, Tuple

import cairo
import numpy as np

from modules.base import Stroke


def render(
    strokes: List[Stroke],
    canvas_size: Tuple[int, int],
    output_path: str | Path,
    background: Tuple[int, int, int] = (255, 255, 255),
    ink_color: Tuple[int, int, int] = (0, 0, 0),
) -> None:
    w, h = canvas_size
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surface)

    ctx.set_antialias(cairo.ANTIALIAS_DEFAULT)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    r, g, b = (c / 255 for c in background)
    ctx.set_source_rgb(r, g, b)
    ctx.paint()

    ir, ig, ib = (c / 255 for c in ink_color)

    for stroke in strokes:
        if len(stroke.points) < 2:
            continue
        alphas = stroke.alpha if stroke.alpha else [1.0] * len(stroke.points)

        for i in range(len(stroke.points) - 1):
            x0, y0 = stroke.points[i]
            x1, y1 = stroke.points[i + 1]
            w0 = stroke.widths[i]
            w1 = stroke.widths[i + 1] if i + 1 < len(stroke.widths) else w0
            a0 = alphas[i]
            a1 = alphas[i + 1] if i + 1 < len(alphas) else a0

            seg_width = (w0 + w1) / 2
            seg_alpha = (a0 + a1) / 2

            ctx.set_line_width(seg_width)
            ctx.set_source_rgba(ir, ig, ib, seg_alpha)
            ctx.move_to(x0, y0)
            ctx.line_to(x1, y1)
            ctx.stroke()

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    surface.write_to_png(str(output_path))
