"""Synthetic conveyor-camera image generator for the scissor line.

Produces 128x128 grayscale PNGs of stylized scissors on a noisy belt
background. Five classes are emitted; defects are introduced procedurally so
that a small CNN can reach > 90% test accuracy without real-world data.

Usage:
    python data/generate_synthetic_data.py --out data/raw --n-per-class 400 --seed 42
"""

from __future__ import annotations

import argparse
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CLASSES = ["ok", "missing_bolt", "rust_spot", "bent_blade", "broken_tip", "missing_grip"]
IMG_SIZE = 128


def _belt_background(rng: random.Random) -> Image.Image:
    """Noisy gray conveyor-belt background."""
    arr = np.full((IMG_SIZE, IMG_SIZE), 180, dtype=np.uint8)
    noise = np.array(
        [[rng.gauss(0, 8) for _ in range(IMG_SIZE)] for _ in range(IMG_SIZE)],
        dtype=np.float32,
    )
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    # belt seams
    for y in (32, 96):
        arr[y - 1 : y + 1, :] = 150
    return Image.fromarray(arr, mode="L")


def _draw_scissor(
    img: Image.Image,
    *,
    angle_deg: float = 0.0,
    defect: str = "ok",
    rng: random.Random,
) -> None:
    """Draw an all-steel scissor (tips to the right) on top of the belt."""
    layer = Image.new("L", (IMG_SIZE, IMG_SIZE), 0)
    draw = ImageDraw.Draw(layer)
    cx, cy = IMG_SIZE // 2, IMG_SIZE // 2
    bad_side = rng.choice((1, -1))

    for side, shade in ((1, 95), (-1, 75)):  # one-piece blade + finger hole
        def pt(dx, dy, side=side):
            return (cx + dx, cy + side * dy)

        draw.line([pt(0, 0), pt(-24, 13)], fill=shade, width=8)
        hx, hy = pt(-37, 20)
        draw.ellipse([hx - 16, hy - 12, hx + 16, hy + 12], outline=shade, width=6)
        if not (defect == "missing_grip" and side == bad_side):   # rubber grip
            draw.ellipse([hx - 19, hy - 15, hx + 19, hy + 15], outline=22, width=9)

        blade = [pt(-6, 3), pt(52, -15), pt(10, 6)]
        if side == bad_side and defect == "bent_blade":
            blade = [pt(-6, 3), pt(24, -8), pt(46, 6), pt(27, 0), pt(10, 6)]
        elif side == bad_side and defect == "broken_tip":
            blade = [pt(-6, 3), pt(28, -7), pt(25, -3), pt(31, -1), pt(10, 6)]
        draw.polygon(blade, fill=shade)

    if defect == "missing_bolt":
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=180)  # empty hole
    else:
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=30)
        draw.line([cx - 4, cy, cx + 4, cy], fill=210, width=2)

    if defect == "rust_spot":
        bx = cx + rng.randint(14, 30)
        by = cy - bad_side * ((bx - cx) // 5)
        for r in range(7, 0, -1):
            draw.ellipse([bx - r, by - r, bx + r, by + r], fill=20 + (7 - r) * 3)

    # rotate slightly to simulate pose variation
    if angle_deg != 0.0:
        layer = layer.rotate(angle_deg, resample=Image.BILINEAR)

    base = np.array(img, dtype=np.uint8).copy()
    part = np.array(layer, dtype=np.uint8)
    base[part > 0] = part[part > 0]
    img.paste(Image.fromarray(base, mode="L"))


def make_image(label: str, rng: random.Random) -> Image.Image:
    if label not in CLASSES:
        raise ValueError(f"unknown class: {label}")
    img = _belt_background(rng)
    _draw_scissor(img, angle_deg=rng.uniform(-8, 8), defect=label, rng=rng)
    return img


def make_part_image(kind: str, rng: random.Random) -> tuple[Image.Image, str]:
    """Picture of one defective blade or bolt, plus the defect drawn on it."""
    img = _belt_background(rng)
    draw = ImageDraw.Draw(img)
    if kind == "rubber_grip":
        defect = rng.choice(["torn", "flash", "air_bubble"])
        draw.ellipse([30, 42, 98, 86], outline=22, width=13)
        if defect == "torn":
            draw.line([88, 50, 96, 66, 84, 74], fill=180, width=5)
        elif defect == "flash":
            for dx, dy in ((-8, -10), (6, -12), (14, 10)):
                draw.line([64 + dx * 4, 64 + dy * 3, 64 + dx * 4 + dx, 64 + dy * 3 + dy], fill=22, width=3)
        else:
            for bx, by in ((40, 62), (52, 46), (80, 80)):
                draw.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=200)
        return img, defect
    if kind == "pivot_bolt":
        defect = rng.choice(["cracked_head", "no_slot", "rust_spot"])
        draw.ellipse([40, 40, 88, 88], fill=70, outline=30, width=3)
        if defect != "no_slot":
            draw.line([48, 64, 80, 64], fill=210, width=7)
        if defect == "cracked_head":
            draw.line([64, 40, 57, 53, 69, 61, 60, 76, 66, 88], fill=15, width=3)
        elif defect == "rust_spot":
            draw.ellipse([66, 68, 82, 82], fill=25)
        return img, defect

    side = 1 if kind == "upper_blade" else -1
    defect = rng.choice(["bent_blade", "broken_tip", "rust_spot"])

    def pt(dx, dy):
        return (64 + dx, 64 + side * dy)

    draw.line([pt(0, 0), pt(-24, 13)], fill=80, width=8)
    hx, hy = pt(-37, 20)
    draw.ellipse([hx - 16, hy - 12, hx + 16, hy + 12], outline=80, width=6)
    blade = [pt(-8, 4), pt(54, -16), pt(10, 8), pt(-4, -6)]
    if defect == "bent_blade":
        blade = [pt(-8, 4), pt(24, -9), pt(48, 7), pt(28, 1), pt(10, 8), pt(-4, -6)]
    elif defect == "broken_tip":
        blade = [pt(-8, 4), pt(28, -8), pt(24, -3), pt(32, 0), pt(10, 8), pt(-4, -6)]
    draw.polygon(blade, fill=80)
    draw.ellipse([60, 60, 68, 68], fill=180)  # hole for the pivot bolt
    if defect == "rust_spot":
        x, y = pt(18, -3)
        draw.ellipse([x - 6, y - 6, x + 6, y + 6], fill=20)
    return img, defect


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("data/raw"))
    p.add_argument("--n-per-class", type=int, default=400)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    rng = random.Random(args.seed)
    args.out.mkdir(parents=True, exist_ok=True)

    for cls in CLASSES:
        cls_dir = args.out / cls
        cls_dir.mkdir(exist_ok=True)
        for i in range(args.n_per_class):
            img = make_image(cls, rng)
            img.save(cls_dir / f"{i:04d}.png")
        print(f"  {cls}: {args.n_per_class} images -> {cls_dir}")

    print(f"Done. Total: {args.n_per_class * len(CLASSES)} images at {args.out}")


if __name__ == "__main__":
    main()
