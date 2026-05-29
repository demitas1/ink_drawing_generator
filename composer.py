from typing import Any

import numpy as np

from modules import STROKE_REGISTRY, MODIFIER_REGISTRY
from modules.base import Stroke
from renderer import render


_MODIFIER_COMPATIBLE_CATEGORIES = {"L", "A", "F"}


def _resolve_modules(module_ids: list[str], cfg: dict) -> tuple[list[str], list[str]]:
    stroke_ids = [m for m in module_ids if m in STROKE_REGISTRY]
    modifier_ids = [m for m in module_ids if m in MODIFIER_REGISTRY]
    return stroke_ids, modifier_ids


def compose_image(
    cfg: dict,
    image_index: int,
    base_seed: int | None,
    output_path: str,
) -> dict[str, Any]:
    comp_cfg = cfg["composition"]
    available = comp_cfg["modules"]
    min_n = comp_cfg.get("min_modules", 2)
    max_n = comp_cfg["max_modules"]
    canvas_cfg = cfg["canvas"]
    size = cfg["output"]["size"]
    canvas_size = (size, size)

    seed = None if base_seed is None else base_seed + image_index
    rng = np.random.default_rng(seed)

    stroke_ids, modifier_ids = _resolve_modules(available, cfg)

    # drop modifiers that have no usable stroke module to attach to
    usable_stroke = [m for m in stroke_ids if STROKE_REGISTRY[m].CATEGORY in _MODIFIER_COMPATIBLE_CATEGORIES or True]

    n = int(rng.integers(min_n, max_n + 1))
    selected_stroke_ids = list(rng.choice(stroke_ids, size=min(n, len(stroke_ids)), replace=False))

    all_strokes: list[Stroke] = []
    used_modules = []

    for mod_id in selected_stroke_ids:
        mod_cls = STROKE_REGISTRY[mod_id]
        mod = mod_cls()
        params = cfg["module_params"].get(mod_id, {})

        strokes = mod.generate(params, canvas_size, rng)

        # apply S-modifiers to compatible categories
        applied_modifiers = []
        if mod_cls.CATEGORY in _MODIFIER_COMPATIBLE_CATEGORIES and modifier_ids:
            for s_id in modifier_ids:
                s_mod = MODIFIER_REGISTRY[s_id]()
                s_params = cfg["module_params"].get(s_id, {})
                strokes = s_mod.apply(strokes, s_params, rng)
                applied_modifiers.append({"id": s_id, "params": s_params})

        all_strokes.extend(strokes)
        used_modules.append({"id": mod_id, "params": params, "modifiers": applied_modifiers})

    render(
        all_strokes,
        canvas_size,
        output_path,
        background=tuple(canvas_cfg["background"]),
        ink_color=tuple(canvas_cfg["ink_color"]),
    )

    return {"modules": used_modules, "seed": seed, "size": size}
