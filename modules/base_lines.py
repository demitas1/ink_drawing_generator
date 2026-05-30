import numpy as np
from scipy.interpolate import splprep, splev, PchipInterpolator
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

        p0 = np.array([cx - dx, cy - dy])
        p1 = np.array([cx + dx, cy + dy])

        n_samples = int(np.clip(length / 5, 2, 400))
        ts = np.linspace(0, 1, n_samples)
        pts = [tuple((p0 + t * (p1 - p0)).tolist()) for t in ts]

        return [Stroke(points=pts, widths=[base_width] * n_samples)]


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


class L3Polyline(StrokeModule):
    MODULE_ID = "L3"
    CATEGORY = "L"

    def generate(self, params, canvas_size, rng):
        w, h = canvas_size
        vc_range = params["vertex_count"]
        width_range = params["width_range"]

        n_vert = int(rng.integers(vc_range[0], vc_range[1] + 1))
        base_width = rng.uniform(width_range[0], width_range[1])

        vx = rng.uniform(0, w, size=n_vert)
        vy = rng.uniform(0, h, size=n_vert)

        points = []
        for i in range(n_vert - 1):
            x0, y0 = vx[i], vy[i]
            x1, y1 = vx[i + 1], vy[i + 1]
            seg_len = np.hypot(x1 - x0, y1 - y0)
            n_seg = max(2, int(seg_len / 5))
            is_last = (i == n_vert - 2)
            ts = np.linspace(0, 1, n_seg, endpoint=is_last)
            xs = x0 + ts * (x1 - x0)
            ys = y0 + ts * (y1 - y0)
            points.extend(zip(xs.tolist(), ys.tolist()))

        return [Stroke(points=points, widths=[base_width] * len(points))]


class L4BentCurve(StrokeModule):
    MODULE_ID = "L4"
    CATEGORY = "L"

    def generate(self, params, canvas_size, rng):
        w, h = canvas_size
        vc_range = params["vertex_count"]
        width_range = params["width_range"]

        n_vert = int(rng.integers(vc_range[0], vc_range[1] + 1))
        base_width = rng.uniform(width_range[0], width_range[1])

        vx = rng.uniform(0, w, size=n_vert)
        vy = rng.uniform(0, h, size=n_vert)

        # 累積距離パラメータ（頂点間の実距離を反映し形状の歪みを防ぐ）
        dists = np.concatenate([[0], np.cumsum(np.hypot(np.diff(vx), np.diff(vy)))])
        total_len = dists[-1]

        interp_x = PchipInterpolator(dists, vx)
        interp_y = PchipInterpolator(dists, vy)

        n_samples = int(np.clip(total_len / 5, 20, 400))
        t_fine = np.linspace(0, total_len, n_samples)
        points = list(zip(interp_x(t_fine).tolist(), interp_y(t_fine).tolist()))

        return [Stroke(points=points, widths=[base_width] * n_samples)]
