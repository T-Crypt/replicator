"""Audit a PC water-cooling loop against cited hydraulic and thermal data.

    .venv/bin/python -m tools.cooling fixtures/gaming_pc_liquid.json
    .venv/bin/python -m tools.cooling build.json --json
    .venv/bin/python -m tools.cooling build.json --sources

Reads the top-level `cooling` object (or `blueprint.cooling`). Exits 1 when any finding is a `fix`; `--strict` also
fails on warnings. A program with no loop parts and no cooling object exits 0 with "no PC water loop detected".
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from replicator.core import assembly, cooling
from replicator.core.evaluate import EvalError, Evaluator
from replicator.core.program import ProgramError, check


def report(path: Path, as_json: bool = False, sources: bool = False, strict: bool = False) -> bool:
    try:
        program = check(json.loads(path.read_text()))
        shapes = Evaluator(path.parent).step(program)
        comps = assembly.components(program, shapes)
    except (OSError, json.JSONDecodeError, ProgramError, EvalError) as e:
        print(f"{path}: INVALID: {e}")
        return False
    rep = cooling.audit(program, shapes, comps)
    if as_json:
        print(json.dumps({"path": str(path), **rep.as_dict()}, indent=1))
    else:
        print(cooling.format_report(rep, str(path)))
        if sources and rep.detected:
            print("  all sources:")
            for s in cooling.SOURCES.values():
                print("    " + s.line())
    bad = rep.blocking() or (strict and rep.issues)
    return not bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="tools.cooling", description=__doc__)
    ap.add_argument("programs", nargs="+")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--sources", action="store_true", help="print every source, not only the cited ones")
    ap.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    a = ap.parse_args(argv)
    ok = [report(Path(p), a.json, a.sources, a.strict) for p in a.programs]
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main())
