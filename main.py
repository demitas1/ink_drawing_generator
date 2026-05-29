import json
from pathlib import Path

from config import load_config
from composer import compose_image


def main():
    cfg = load_config()
    out_cfg = cfg["output"]
    out_dir = Path(out_cfg["dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    count = out_cfg["count"]
    base_seed = out_cfg["seed"]
    save_metadata = out_cfg["metadata"]

    for i in range(count):
        name = f"image_{i + 1:04d}"
        png_path = out_dir / f"{name}.png"

        meta = compose_image(cfg, image_index=i, base_seed=base_seed, output_path=str(png_path))

        print(f"[{i + 1}/{count}] {png_path}")

        if save_metadata:
            json_path = out_dir / f"{name}.json"
            payload = {
                "image": f"{name}.png",
                "seed": meta["seed"],
                "size": meta["size"],
                "modules": meta["modules"],
            }
            json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
