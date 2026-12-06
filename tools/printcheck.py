"""Printability report for a BuildProgram: overhang, wall thickness and small features per part.

    .venv/bin/python -m tools.printcheck program.json [--scale 0.1] [--json]

Measured on the exact solid at the replica scale; limits and their source are printed with every warning.
Exit 0 always: printability is advice, not a gate (a rocket engine is not meant to be printed at full size).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from replicator.core import printcheck
from replicator.core.evaluate import Evaluator
from replicator.core.program import check


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("program", type=Path, nargs="+")
    ap.add_argument("--scale", type=float, default=1.0, help="replica scale (0.1 = 1:10)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    for path in a.program:
        prog = check(json.loads(path.read_text()))
        shapes = Evaluator(path.parent).step(prog)
        t0 = time.perf_counter()
        rep = printcheck.report(shapes, prog.get("units", "mm"), a.scale)
        ms = (time.perf_counter() - t0) * 1000
        if a.json:
            print(json.dumps(rep, indent=1))
            continue
        print(f"{path}: {len(rep['parts'])} parts at scale {a.scale:g}, measured in {ms:.0f} ms")
        for i in rep["issues"]:
            print(f"  WARN {i['subject'] or '-'}: {i['message']}")
        print(f"  not checked: {', '.join(rep['not_checked'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
