"""Bracket: a flat mounting plate drilled for metric bolts. The prompt names the screw size and the fit, not the
hole diameter: the grade checks the ISO 273 diameter through the solid's volume, so a program passes only if it
takes the hole from the table (the `hole` op, or the fasteners card)."""
from __future__ import annotations

import math
import random

from replicator.core import fasteners

from ..score import Assertion, Instance

NAME = "bracket"
CLASS = "spec"
CATEGORY = "machine"


def instance(seed: int) -> Instance:
    rng = random.Random(seed)
    size = rng.choice(["M3", "M4", "M5", "M6"])
    fit = rng.choice(["close", "normal", "loose"])
    w = rng.randrange(60, 121, 10)
    d = rng.randrange(30, 61, 5)
    t = rng.choice([4, 5, 6, 8])
    n = rng.choice([2, 4])
    dia = fasteners.diameter(size, fit)
    volume = w * d * t - n * math.pi * (dia / 2) ** 2 * t
    # tolerance: half the volume step to the nearest other fit of the same screw, so the grade tells the fits apart
    others = [fasteners.diameter(size, f) for f in ("close", "normal", "loose") if f != fit]
    step = min(n * t * math.pi / 4 * abs(dia ** 2 - o ** 2) for o in others)
    tol = 0.5 * step / volume
    corners = "at the two ends, centred across the width" if n == 2 else "near the four corners"
    prompt = (f"A flat rectangular mounting bracket lying flat: {w} mm long (X), {d} mm deep (Z), {t} mm thick, "
              f"with {n} through holes {corners}, each a {fit}-fit ISO 273 clearance hole for an {size} bolt. "
              f"Nothing else.")
    assertions = (
        Assertion("size", {"axis": "x", "target": w, "tol": 0.02}, 1.0, "length X"),
        Assertion("size", {"axis": "z", "target": d, "tol": 0.02}, 1.0, "depth Z"),
        Assertion("size", {"axis": "y", "target": t, "tol": 0.05}, 1.0, "thickness Y"),
        Assertion("genus", {"equals": n}, 2.0, "through holes"),
        Assertion("volume", {"target": volume, "tol": tol}, 2.0, f"volume with {dia} mm holes"),
        Assertion("no_blocking", {}, 1.0, "no blocking issues"),
    )
    return Instance(NAME, seed, prompt, assertions,
                    {"size": size, "fit": fit, "w": w, "d": d, "t": t, "n": n, "dia": dia, "volume": volume})
