"""Printability report for one or more BuildPrograms.

    .venv/bin/python -m tools.printcheck fixtures/rocket_engine.json [more.json ...] [--json]

Builds each program, measures it against the printer defaults (0.4 mm nozzle, 0.2 mm layers, 45 deg overhang,
0.8 mm minimum wall, 220 x 220 x 250 mm bed) and prints per-part findings. Exits 1 when any finding is a `fix`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from replicator.core import printability
from replicator.core.evaluate import EvalError, Evaluator
from replicator.core.program import ProgramError, check


def build(path: Path, settings: printability.PrintSettings | None = None) -> printability.PrintReport:
    program = check(json.loads(path.read_text()))
    shapes = Evaluator(path.parent).step(program)
    return printability.check(program, shapes, settings)


def show(path: Path, report: printability.PrintReport) -> None:
    print(f"{path}: {len(report.parts)} part{'s' if len(report.parts) != 1 else ''}, "
          f"{report.fix_count} fix, {report.warn_count} warn")
    for part in report.parts:
        height = part.size[1]
        print(f"  {part.part} ({part.label}): {part.triangles} tris, {part.status}, "
              f"{part.size[0]:.0f} x {height:.0f} x {part.size[2]:.0f} mm, {part.volume / 1000:.1f} cm3"
              + (f", thickness ~{part.thickness:.2f} mm" if part.thickness is not None else ""))
        for f in part.findings:
            print(f"    {f.severity.upper():4} {f.check:9} {f.message}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("programs", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true", help="print the full report as JSON")
    args = ap.parse_args(argv)

    failed = False
    dump = []
    for path in args.programs:
        try:
            report = build(path)
        except (OSError, json.JSONDecodeError, ProgramError, EvalError, ValueError) as e:
            print(f"{path}: INVALID: {e}")
            failed = True
            continue
        if not args.json:
            show(path, report)
        dump.append({"path": str(path), **report.as_dict()})
        failed = failed or not report.ok
    if args.json:
        print(json.dumps(dump, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
