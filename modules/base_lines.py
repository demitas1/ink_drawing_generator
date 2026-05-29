import numpy as np
from modules.base import Stroke, StrokeModule


class L1StraightLine(StrokeModule):
    MODULE_ID = "L1"
    CATEGORY = "L"

    def generate(self, params, canvas_size, rng):
        w, h = canvas_size
        width_range = params["width_range"]
        length_range = params["length_range"]

        length = rng.uniform(length_range[0], length_range[1])
        base_width = rng.uniform(width_range[0], width_range[1])
        angle = rng.uniform(0, 2 * np.pi)

        cx = rng.uniform(0, w)
        cy = rng.uniform(0, h)
        dx = np.cos(angle) * length / 2
        dy = np.sin(angle) * length / 2

        p0 = (cx - dx, cy - dy)
        p1 = (cx + dx, cy + dy)

        return [Stroke(points=[p0, p1], widths=[base_width, base_width])]
