import numpy as np
import noise

from modules.base import Stroke, ModifierModule


class S1PressureTaper(ModifierModule):
    MODULE_ID = "S1"
    CATEGORY = "S"

    def apply(self, strokes, params, rng):
        gamma_range = params["gamma_range"]
        result = []

        for stroke in strokes:
            n = len(stroke.points)
            if n < 2:
                result.append(stroke)
                continue

            gamma = rng.uniform(gamma_range[0], gamma_range[1])

            # 始終端を細くする: sin(π * i / (N-1)) ^ γ
            # 浮動小数点誤差で sin が微小負になる場合があるため clip する
            indices = np.arange(n, dtype=float)
            taper = np.clip(np.sin(np.pi * indices / (n - 1)), 0.0, 1.0) ** gamma

            # 中間部の微小幅変動（Perlinノイズ）
            noise_freq = 0.08
            noise_amp = 0.12
            y_offset = float(rng.uniform(0, 100))
            noise_vals = np.array([
                noise.snoise2(i * noise_freq, y_offset) for i in range(n)
            ])
            noise_factor = 1.0 + noise_amp * noise_vals

            new_widths = [
                max(0.1, w * float(taper[i]) * float(noise_factor[i]))
                for i, w in enumerate(stroke.widths)
            ]

            result.append(Stroke(
                points=stroke.points,
                widths=new_widths,
                alpha=stroke.alpha,
            ))

        return result


class S5PinchMiddle(ModifierModule):
    MODULE_ID = "S5"
    CATEGORY = "S"

    def apply(self, strokes, params, rng):
        gamma_range = params["gamma_range"]
        pinch_min = params.get("pinch_min", 0.5)
        result = []

        for stroke in strokes:
            n = len(stroke.points)
            if n < 2:
                result.append(stroke)
                continue

            gamma = rng.uniform(gamma_range[0], gamma_range[1])

            # 中間部を細くする: pinch_min + (1 - pinch_min) * |cos| ^ γ
            # → 両端=w、中間=w*pinch_min になる
            indices = np.arange(n, dtype=float)
            cos_val = np.clip(np.abs(np.cos(np.pi * indices / (n - 1))), 0.0, 1.0)
            taper = pinch_min + (1.0 - pinch_min) * cos_val ** gamma

            new_widths = [w * float(taper[i]) for i, w in enumerate(stroke.widths)]

            result.append(Stroke(
                points=stroke.points,
                widths=new_widths,
                alpha=stroke.alpha,
            ))

        return result
