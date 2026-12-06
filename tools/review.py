"""Review sheet: one labelled grid of the views a build is judged on, from the real window.

    .venv/bin/python -m tools.review path/to/program.json [--out out/review.png] [--tiles hero,front,...]

The teardown review loop: you cannot watch the window, so read a sheet of frames, fix, and read it again. Each tile
is one `replicator.app --shot` run (needs WAYLAND_DISPLAY), so a sheet of 6 takes about half a minute.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# name -> (label, extra --shot arguments)
TILES: dict[str, tuple[str, list[str]]] = {
    "hero": ("Build, hero angle", []),
    "front": ("Front, orthographic", ["--cue", "viewport.setView('Front')"]),
    "top": ("Top, orthographic", ["--cue", "viewport.setView('Top')"]),
    "dissect": ("Dissect, exploded", ["--mode", "dissect", "--explode", "0.9"]),
    "cut-x": ("Section X", ["--cue", "viewport.cut = 'x'"]),
    "cut-z": ("Section Z", ["--cue", "viewport.cut = 'z'"]),
    "xray": ("X-ray", ["--cue", "viewport.displayMode = 'xray'"]),
    "showcase": ("Showcase", ["--mode", "showcase"]),
}
DEFAULT = "hero,front,dissect,cut-x,cut-z,showcase"


def shoot(program: Path, name: str, out: Path, size: str) -> Path:
    label, extra = TILES[name]
    cmd = [sys.executable, "-m", "replicator.app", str(program), "--software", "--shot", str(out), "--size", size, *extra]
    run = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if run.returncode or not out.is_file():
        raise RuntimeError(f"{name}: shot failed\n{run.stderr[-800:]}")
    return out


def sheet(tiles: list[tuple[str, Path]], out: Path, cols: int, width: int) -> None:
    imgs = [Image.open(p).convert("RGB") for _, p in tiles]
    w = width
    h = round(imgs[0].height * w / imgs[0].width)
    rows = -(-len(imgs) // cols)
    pad, bar = 8, 34
    canvas = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + bar + pad) + pad), (14, 16, 20))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    for i, ((name, _), img) in enumerate(zip(tiles, imgs)):
        x = pad + (i % cols) * (w + pad)
        y = pad + (i // cols) * (h + bar + pad)
        draw.text((x + 4, y + 6), f"{name}: {TILES[name][0]}", fill=(220, 226, 235), font=font)
        canvas.paste(img.resize((w, h), Image.LANCZOS), (x, y + bar))
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("program", type=Path)
    ap.add_argument("--out", type=Path, default=Path("out/review.png"))
    ap.add_argument("--tiles", default=DEFAULT, help=f"comma list from: {', '.join(TILES)}")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--size", default="1440x900", help="window size of each shot")
    ap.add_argument("--tile-width", type=int, default=640)  # 3 columns stay under 2000 px, the image limit agents read
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    names = [n.strip() for n in a.tiles.split(",") if n.strip()]
    unknown = [n for n in names if n not in TILES]
    if unknown:
        ap.error(f"unknown tiles {unknown}; choose from {', '.join(TILES)}")
    if not os.environ.get("WAYLAND_DISPLAY"):
        ap.error("needs WAYLAND_DISPLAY (Qt Quick 3D cannot draw on the offscreen platform)")
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(a.jobs) as pool:
        shots = list(pool.map(lambda n: shoot(a.program, n, Path(tmp) / f"{n}.png", a.size), names))
        sheet(list(zip(names, shots)), a.out, a.cols, a.tile_width)
    print(f"saved {a.out} ({len(names)} tiles)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
