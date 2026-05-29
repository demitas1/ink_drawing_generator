import importlib
import pkgutil
from pathlib import Path

from modules.base import StrokeModule, ModifierModule

STROKE_REGISTRY: dict[str, type[StrokeModule]] = {}
MODIFIER_REGISTRY: dict[str, type[ModifierModule]] = {}

for _, module_name, _ in pkgutil.iter_modules([str(Path(__file__).parent)]):
    if module_name == "base":
        continue
    mod = importlib.import_module(f"modules.{module_name}")
    for attr_name in dir(mod):
        attr = getattr(mod, attr_name)
        if not isinstance(attr, type):
            continue
        if issubclass(attr, StrokeModule) and attr.MODULE_ID:
            STROKE_REGISTRY[attr.MODULE_ID] = attr
        elif issubclass(attr, ModifierModule) and attr.MODULE_ID:
            MODIFIER_REGISTRY[attr.MODULE_ID] = attr
