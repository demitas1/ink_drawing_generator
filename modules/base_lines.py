import numpy as np
from scipy.interpolate import splprep, splev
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


class L2BSplineCurve(StrokeModule):
    MODULE_ID = "L2"
    CATEGORY = "L"

    def generate(self, params, canvas_size, rng):
        w, h = canvas_size
        cp_range = params["control_points"]
        width_range = params["width_range"]

        n_cp = int(rng.integers(cp_range[0], cp_range[1] + 1))
        base_width = rng.uniform(width_range[0], width_range[1])

        ctrl_x = rng.uniform(0, w, size=n_cp)
        ctrl_y = rng.uniform(0, h, size=n_cp)

        k = min(3, n_cp - 1)
        tck, _ = splprep([ctrl_x, ctrl_y], s=0, k=k)

        # 粗い点列で近似長を計算し、5px あたり 1 点になるようサンプル数を決定
        x_c, y_c = splev(np.linspace(0, 1, 20), tck)
        diffs = np.diff(np.column_stack([x_c, y_c]), axis=0)
        approx_len = np.sum(np.hypot(diffs[:, 0], diffs[:, 1]))
        n_samples = int(np.clip(approx_len / 5, 20, 400))

        x_fine, y_fine = splev(np.linspace(0, 1, n_samples), tck)
        points = list(zip(x_fine.tolist(), y_fine.tolist()))
        return [Stroke(points=points, widths=[base_width] * n_samples)]
