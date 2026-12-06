"""Slice a BuildProgram with OrcaSlicer and report print time, filament and cost. Never contacts a printer.

    .venv/bin/python -m tools.print_job program.json [--scale 0.1] [--settings process.json printer.json]
        [--filament pla.json] [--price-per-kg 20] [--rate-per-hour 0] [--out out/job] [--dry-run]

Exports the build as 3MF (scaled, Z up), runs OrcaSlicer headless (find: --slicer, $REPLICATOR_SLICER, or
orca-slicer on PATH) and reads the sliced 3MF's Metadata/slice_info.config. Times and grams are the slicer's
estimates. --dry-run prints the command without slicing.
"""
from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path

from replicator.core import export, slicer
from replicator.core.evaluate import Evaluator
from replicator.core.program import check, scale_program


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("program", type=Path)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--settings", type=Path, nargs="*", default=[], help="Orca process and printer JSON")
    ap.add_argument("--filament", type=Path, nargs="*", default=[])
    ap.add_argument("--price-per-kg", type=float, default=20.0, help="filament price; state your own")
    ap.add_argument("--rate-per-hour", type=float, default=0.0)
    ap.add_argument("--slicer")
    ap.add_argument("--out", type=Path, default=Path("out/job"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    prog = check(json.loads(a.program.read_text()))
    if a.scale != 1.0:
        prog = scale_program(prog, a.scale)
    shapes = Evaluator(a.program.parent).step(prog)
    a.out.mkdir(parents=True, exist_ok=True)
    model = export.export(shapes, prog.get("materials", {}), a.out / f"{a.program.stem}.3mf",
                          name=prog.get("name", ""), units=prog.get("units", "mm"))
    sliced = a.out / f"{a.program.stem}.sliced.3mf"
    binary = slicer.find(a.slicer)
    cmd = slicer.command(binary or "orca-slicer", model, sliced, a.settings, a.filament)
    if a.dry_run or binary is None:
        print(("no OrcaSlicer found (install it, or pass --slicer / set REPLICATOR_SLICER); " if binary is None
               else "") + "command:\n  " + shlex.join(cmd))
        return 0 if a.dry_run else 2
    res = slicer.slice_3mf(model, sliced, binary, a.settings, a.filament)
    total = slicer.cost(res.grams, a.price_per_kg, res.seconds, a.rate_per_hour)
    for p in res.plates:
        t = f"{p.seconds / 60:.0f} min" if p.seconds is not None else "time unknown"
        g = f"{p.grams:.1f} g" if p.grams is not None else "weight unknown"
        print(f"plate {p.index}: {t}, {g}")
    print(f"total: {'%.0f min' % (res.seconds / 60) if res.seconds is not None else 'unknown'}, "
          f"{'%.1f g' % res.grams if res.grams is not None else 'unknown'}, cost "
          f"{total if total is not None else 'unknown'} at {a.price_per_kg}/kg (slicer estimates)")
    print(f"sliced file: {sliced}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
