"""Hinge: a print-in-place hinge, the roadmap's first golden task (FR-AI-9). The grade is functional: two leaves
and a pin as separate parts at least 0.2 mm apart, measured with manifold min_gap (a printed hinge that
fuses does not turn; fdm_rules.md says 0.3 to 0.5 mm, 0.2 is the floor graded here), at the stated length."""
from __future__ import annotations

import random

from ..score import Assertion, Instance

NAME = "hinge"
CLASS = "function"
CATEGORY = "printable"


def instance(seed: int) -> Instance:
    rng = random.Random(seed)
    L = rng.choice([30, 40, 50, 60])
    prompt = (f"A print-in-place hinge {L} mm long along X, lying flat for an FDM printer: two flat leaves with "
              f"interleaved knuckles around a pin, every moving part separated by a printable clearance so it "
              f"turns straight off the bed.")
    assertions = (
        Assertion("size_range", {"axis": "x", "min": 0.9 * L, "max": 1.15 * L}, 1.0, "length X"),
        Assertion("part", {"word": "leaf"}, 1.0, "leaves present"),
        Assertion("part", {"word": "pin"}, 1.0, "pin present"),
        Assertion("solids", {"min": 2}, 1.0, "separate moving parts"),
        Assertion("gap", {"min": 0.2}, 2.0, "moving parts at least 0.2 mm apart"),
        Assertion("no_blocking", {}, 1.0, "no blocking issues"),
    )
    return Instance(NAME, seed, prompt, assertions, {"L": L})
