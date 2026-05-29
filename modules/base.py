from dataclasses import dataclass, field
from typing import List, Tuple
import numpy as np


@dataclass
class Stroke:
    points: List[Tuple[float, float]]
    widths: List[float]
    alpha: List[float] = field(default_factory=list)


class StrokeModule:
    MODULE_ID: str = ""
    CATEGORY: str = ""
    MODIFIER_COMPATIBLE: bool = True

    def generate(
        self,
        params: dict,
        canvas_size: Tuple[int, int],
        rng: np.random.Generator,
    ) -> List[Stroke]:
        raise NotImplementedError


class ModifierModule:
    MODULE_ID: str = ""
    CATEGORY: str = "S"

    def apply(
        self,
        strokes: List[Stroke],
        params: dict,
        rng: np.random.Generator,
    ) -> List[Stroke]:
        raise NotImplementedError
