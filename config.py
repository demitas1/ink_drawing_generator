import argparse
import json
from pathlib import Path
from typing import Any


_DEFAULT_PATH = Path(__file__).parent / "settings_default.json"


def _deep_merge(base: dict, override: dict) -> dict:
    result = base.copy()
    for k, v in override.items():
        if k in result and isinstance(result[k], dict) and isinstance(v, dict):
            result[k] = _deep_merge(result[k], v)
        else:
            result[k] = v
    return result


def load_config(argv: list[str] | None = None) -> dict[str, Any]:
    with open(_DEFAULT_PATH) as f:
        cfg = json.load(f)

    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--options", type=str, default=None)
    parser.add_argument("--output-dir", type=str, default=None)
    parser.add_argument("--count", type=int, default=None)
    parser.add_argument("--size", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--metadata", action="store_true", default=None)
    parser.add_argument("--modules", nargs="+", default=None)
    parser.add_argument("--max-modules", type=int, default=None)

    args = parser.parse_args(argv)

    if args.options:
        with open(args.options) as f:
            user_cfg = json.load(f)
        cfg = _deep_merge(cfg, user_cfg)

    if args.output_dir is not None:
        cfg["output"]["dir"] = args.output_dir
    if args.count is not None:
        cfg["output"]["count"] = args.count
    if args.size is not None:
        cfg["output"]["size"] = args.size
    if args.seed is not None:
        cfg["output"]["seed"] = args.seed
    if args.metadata:
        cfg["output"]["metadata"] = True
    if args.modules is not None:
        cfg["composition"]["modules"] = args.modules
    if args.max_modules is not None:
        cfg["composition"]["max_modules"] = args.max_modules

    return cfg
