#!/usr/bin/env python3
"""Verify the six clean/public GrainChief PNG pairs against approved RGBA templates."""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageChops

TEMPLATE_ROOT = Path(__file__).resolve().parents[1] / "assets" / "watermark"
LEGACY_ASSETS = {
    "01-phone-2160x4800.png": ((2160, 4800), "vertical-2160x4800"),
    "02-phone-2160x4800.png": ((2160, 4800), "vertical-2160x4800"),
    "03-phone-2160x4800.png": ((2160, 4800), "vertical-2160x4800"),
    "desktop-01-3840x2160.png": ((3840, 2160), "horizontal-3840x2160-v2"),
    "desktop-02-3840x2160.png": ((3840, 2160), "horizontal-3840x2160-v2"),
    "xhs-cover-2160x2880.png": ((2160, 2880), "cover-2160x2880"),
}


def read_png(path: Path, size: tuple[int, int], mode: str) -> Image.Image:
    with Image.open(path) as image:
        if image.format != "PNG" or image.size != size:
            raise ValueError(f"{path.name}: expected PNG {size}, got {image.format} {image.size}")
        return image.convert(mode)


def verify_set(root: Path, template_root: Path) -> None:
    clean_dir = root / "wallpaper-clean"
    assets = LEGACY_ASSETS.copy()
    for index in range(1, 4):
        current = f"phone-{index:02d}-2160x4800.png"
        legacy = f"{index:02d}-phone-2160x4800.png"
        if (clean_dir / current).is_file():
            assets[current] = assets.pop(legacy)

    current_desktop = [f"desktop-{index:02d}-6144x3456.png" for index in (1, 2)]
    if any((clean_dir / name).is_file() for name in current_desktop):
        for index, name in enumerate(current_desktop, start=1):
            del assets[f"desktop-{index:02d}-3840x2160.png"]
            assets[name] = ((6144, 3456), "horizontal-6144x3456-v2")

    for name, (size, template_name) in assets.items():
        clean = read_png(root / "wallpaper-clean" / name, size, "RGBA")
        public = read_png(root / "wallpaper-watermarked" / name, size, "RGB")
        path = template_root / f"grainchief-watermark-position-template-{template_name}.png"
        with Image.open(path) as image:
            if image.format != "PNG" or image.mode != "RGBA" or image.size != size:
                raise ValueError(f"Invalid RGBA template: {path.name}")
            template = image.copy()
        if template.getchannel("A").getbbox() is None:
            raise ValueError(f"Empty watermark template: {path.name}")
        expected = Image.alpha_composite(clean, template).convert("RGB")
        if ImageChops.difference(clean.convert("RGB"), public).getbbox() is None:
            raise ValueError(f"Watermark is invisible: {name}")
        if ImageChops.difference(expected, public).getbbox() is not None:
            raise ValueError(f"Watermark pixels differ: {name}")
        print(f"PASS {name}: {size}, exact template composite")
    print("Verified all 12 PNG exports.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--template-root", type=Path, default=TEMPLATE_ROOT)
    args = parser.parse_args()
    verify_set(args.root, args.template_root)


if __name__ == "__main__":
    main()

