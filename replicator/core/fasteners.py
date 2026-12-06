"""Metric fastener tables: ISO 273 clearance holes, coarse-thread tap drills and heat-set insert holes, in mm.

The `hole` op reads these so the model picks a size and a fit and the code computes the diameter (principle P2).
Sources, fetched 2026-12-05 and kept in replicator/knowledge/fasteners.md: isocnc.com clearance-hole and
thread-size charts (ISO 273, tap drills), forgent3d.com clearance-hole chart (CNC Kitchen insert holes, the
0.2 mm printed allowance).
"""
from __future__ import annotations

__all__ = ["CLEARANCE", "TAP_DRILL", "INSERT", "FITS", "diameter", "sizes"]

# size -> (fine/close, medium/normal, coarse/loose)
CLEARANCE: dict[str, tuple[float, float, float]] = {
    "M2": (2.2, 2.4, 2.6), "M2.5": (2.7, 2.9, 3.1), "M3": (3.2, 3.4, 3.6), "M4": (4.3, 4.5, 4.8),
    "M5": (5.3, 5.5, 5.8), "M6": (6.4, 6.6, 7.0), "M8": (8.4, 9.0, 10.0), "M10": (10.5, 11.0, 12.0),
    "M12": (13.0, 13.5, 14.5),
}
TAP_DRILL: dict[str, float] = {"M3": 2.5, "M4": 3.3, "M5": 4.2, "M6": 5.0, "M8": 6.8, "M10": 8.5, "M12": 10.2}
# size -> (hole diameter, insert length, minimum wall), CNC Kitchen standard length
INSERT: dict[str, tuple[float, float, float]] = {
    "M2": (3.2, 3.0, 1.3), "M3": (4.0, 5.7, 1.6), "M4": (5.7, 8.1, 2.1), "M5": (6.5, 9.5, 2.6), "M6": (8.1, 12.7, 3.3),
}
FITS = ("close", "normal", "loose", "tap", "insert")


def sizes(fit: str) -> list[str]:
    table = TAP_DRILL if fit == "tap" else INSERT if fit == "insert" else CLEARANCE
    return list(table)


def diameter(size: str, fit: str = "normal", allowance: float = 0.0) -> float:
    """The hole diameter for a metric screw `size` ("M3") and `fit`, plus a printed-hole `allowance`.

    Raises ValueError naming the sizes that exist, so the model's repair round can pick one."""
    size = str(size).upper().strip()
    if fit not in FITS:
        raise ValueError(f"fit must be one of {', '.join(FITS)}, not {fit!r}")
    if fit == "tap":
        table = TAP_DRILL
    elif fit == "insert":
        table = INSERT
    else:
        table = CLEARANCE
    if size not in table:
        raise ValueError(f"no {fit} hole for {size}; sizes: {', '.join(table)}")
    if fit == "tap":
        d = TAP_DRILL[size]
    elif fit == "insert":
        d = INSERT[size][0]
    else:
        d = CLEARANCE[size][("close", "normal", "loose").index(fit)]
    return round(d + float(allowance), 3)
