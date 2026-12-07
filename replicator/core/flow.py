"""Flow paths and 1D hydraulics for visible lines: coolant loops, fuel lines and other pipe runs.

Two layers:

* `segments(program)` turns `pipe` ops (or an explicit `flow.segments` list) into polylines the viewport can animate.
  Direction follows `flow.path` / `cooling.flow_path` when it names component ids; without a path the pipe's own
  point order is used. Speed comes from the stated flow rate, so a slower line visibly moves slower.
* `hydraulic_report(program, spec)` measures tube length and diameter from the geometry and applies Darcy-Weisbach
  for water at 25 C. It reports the tube friction only unless the program supplies component pressure drops; block
  and radiator losses are not invented.

No Qt, plain Python types.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .assembly import Component

WATER = {"density": 997.0, "viscosity": 0.00089, "name": "water at 25 C"}
MEDIA = {
    "coolant": {"color": [0.05, 0.80, 1.0], "density": 1000.0, "viscosity": 0.0010},
    "water": {"color": [0.20, 0.60, 1.0], "density": 997.0, "viscosity": 0.00089},
    "fuel": {"color": [1.0, 0.55, 0.15], "density": 800.0, "viscosity": 0.0012},
    "oil": {"color": [0.95, 0.75, 0.25], "density": 880.0, "viscosity": 0.030},
    "current": {"color": [1.0, 0.85, 0.25], "density": 0.0, "viscosity": 0.0},
}
G = 9.80665


@dataclass
class Leg:
    id: str
    label: str
    length_m: float
    diameter_mm: float
    velocity_m_s: float
    reynolds: float
    friction: float
    drop_pa: float


@dataclass
class Hydraulics:
    flow_lph: float | None
    medium: str
    legs: list[Leg] = field(default_factory=list)
    tube_drop_pa: float = 0.0
    minor_drop_pa: float = 0.0
    required_head_m: float | None = None
    pump_head_m: float | None = None
    notes: list[str] = field(default_factory=list)

    @property
    def total_drop_pa(self) -> float:
        return self.tube_drop_pa + self.minor_drop_pa

    @property
    def velocity_m_s(self) -> float | None:
        return self.legs[0].velocity_m_s if self.legs else None

    @property
    def reynolds(self) -> float | None:
        return self.legs[0].reynolds if self.legs else None

    def as_dict(self) -> dict:
        return {"flow_lph": self.flow_lph, "medium": self.medium, "tube_drop_pa": round(self.tube_drop_pa, 1),
                "minor_drop_pa": round(self.minor_drop_pa, 1), "total_drop_pa": round(self.total_drop_pa, 1),
                "required_head_m": None if self.required_head_m is None else round(self.required_head_m, 3),
                "pump_head_m": self.pump_head_m, "velocity_m_s": self.velocity_m_s,
                "reynolds": self.reynolds, "notes": self.notes,
                "legs": [{"id": l.id, "label": l.label, "length_m": round(l.length_m, 3),
                          "diameter_mm": round(l.diameter_mm, 2), "velocity_m_s": round(l.velocity_m_s, 3),
                          "reynolds": round(l.reynolds), "friction": round(l.friction, 4),
                          "drop_pa": round(l.drop_pa, 1)} for l in self.legs]}


def _points(v) -> list[list[float]] | None:
    if not isinstance(v, list) or len(v) < 2:
        return None
    out = []
    for p in v:
        if not (isinstance(p, (list, tuple)) and len(p) == 3):
            return None
        try:
            out.append([float(p[0]), float(p[1]), float(p[2])])
        except (TypeError, ValueError):
            return None
    return out


def _length(points: list[list[float]]) -> float:
    total = 0.0
    for a, b in zip(points, points[1:]):
        total += sum((b[i] - a[i]) ** 2 for i in range(3)) ** 0.5
    return total


def _color(v, medium: str) -> list[float]:
    if isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v):
        return [max(0.0, min(1.0, float(x))) for x in v]
    return list(MEDIA.get(medium.lower(), MEDIA["coolant"])["color"])


def _centers(comps: list[Component] | None) -> dict[str, list[float]]:
    return {c.id: [float(c.center[0]), float(c.center[1]), float(c.center[2])] for c in comps or []}


def _nearest(point: list[float], centers: dict[str, list[float]]) -> str:
    best, key = None, ""
    for cid, c in centers.items():
        d = sum((point[i] - c[i]) ** 2 for i in range(3))
        if best is None or d < best:
            best, key = d, cid
    return key


def _flow_spec(program: dict) -> dict:
    f = program.get("flow")
    if isinstance(f, dict):
        return f
    return {}


def _cooling_spec(program: dict) -> dict:
    c = program.get("cooling")
    if isinstance(c, dict):
        return c
    b = program.get("blueprint")
    if isinstance(b, dict) and isinstance(b.get("cooling"), dict):
        return b["cooling"]
    return {}


def segments(program: dict, comps: list[Component] | None = None) -> list[dict]:
    """Polylines with a direction and a visual speed. Explicit `flow.segments` wins; otherwise every pipe op."""
    f = _flow_spec(program)
    c = _cooling_spec(program)
    medium = str(f.get("medium") or c.get("medium") or "coolant").lower()
    rate = f.get("rate_lph") or c.get("flow_lph")
    try:
        rate = float(rate) if rate is not None else None
    except (TypeError, ValueError):
        rate = None
    path = f.get("path") or c.get("flow_path")
    centers = _centers(comps)
    explicit = f.get("segments")
    out: list[dict] = []
    if isinstance(explicit, list):
        for i, s in enumerate(explicit):
            if not isinstance(s, dict):
                continue
            pts = _points(s.get("points"))
            if not pts:
                continue
            out.append(_segment(f"flow_{i}", str(s.get("label") or f"Flow run {i + 1}"), pts,
                                s.get("radius_mm"), s.get("color"), medium, rate, s.get("speed_mm_s")))
        if out:
            return out
    ops = [o for o in program.get("ops") or [] if isinstance(o, dict) and o.get("op") == "pipe"]
    for op in ops:
        p = op.get("params") or {}
        pts = _points(p.get("path"))
        if not pts:
            continue
        radius = p.get("radius")
        try:
            radius = float(radius) if radius is not None else None
        except (TypeError, ValueError):
            radius = None
        if isinstance(path, list) and len(path) >= 2 and centers:
            first, last = _nearest(pts[0], centers), _nearest(pts[-1], centers)
            if first in path and last in path and path.index(last) < path.index(first):
                pts = list(reversed(pts))
        out.append(_segment(str(op.get("id", "")), str(op.get("label") or op.get("id", "flow")), pts,
                            radius * 2.0 if radius else None, f.get("color"), medium, rate))
    return out


def _segment(oid: str, label: str, pts: list[list[float]], diameter_mm, color, medium: str,
             rate_lph: float | None, speed_mm_s=None) -> dict:
    d = 12.0
    try:
        d = float(diameter_mm) if diameter_mm else d
    except (TypeError, ValueError):
        pass
    speed = None
    try:
        speed = float(speed_mm_s) if speed_mm_s is not None else None
    except (TypeError, ValueError):
        speed = None
    if speed is None:
        if rate_lph:
            q_mm3_s = float(rate_lph) * 1e6 / 3600.0
            area = 3.141592653589793 * (d / 2.0) ** 2
            speed = q_mm3_s / area if area > 0 else 120.0
        else:
            speed = 120.0
    return {"id": oid, "label": label, "points": pts, "diameter_mm": round(d, 2),
            "length_mm": round(_length(pts), 2),
            "speed_mm_s": round(speed, 2), "color": _color(color, medium), "medium": medium,
            "calibrated": bool(rate_lph)}


def hydraulic_report(program: dict, spec: dict | None = None) -> Hydraulics:
    """Darcy-Weisbach for the tube runs at the stated flow. Component losses are added only when supplied."""
    spec = spec if isinstance(spec, dict) and spec else _cooling_spec(program)
    f = _flow_spec(program)
    rate = spec.get("flow_lph") or f.get("rate_lph")
    try:
        flow = float(rate) if rate is not None else None
    except (TypeError, ValueError):
        flow = None
    medium = str(f.get("medium") or spec.get("medium") or "coolant").lower()
    props = MEDIA.get(medium, MEDIA["coolant"])
    tube = spec.get("tube") if isinstance(spec.get("tube"), dict) else {}
    try:
        id_mm = float(tube.get("id_mm")) if tube.get("id_mm") is not None else None
    except (TypeError, ValueError):
        id_mm = None
    rep = Hydraulics(flow_lph=flow, medium=medium)
    if flow is None:
        rep.notes.append("No flow rate: the report cannot compute velocity or pressure drop.")
        return rep
    q = flow / 3.6e6  # L/h -> m3/s
    rho, mu = props["density"], props["viscosity"]
    for op in program.get("ops") or []:
        if not isinstance(op, dict) or op.get("op") != "pipe":
            continue
        p = op.get("params") or {}
        pts = _points(p.get("path"))
        if not pts:
            continue
        length_m = _length(pts) / 1000.0
        d_mm = id_mm
        if d_mm is None:
            try:
                d_mm = 2.0 * float(p.get("radius"))
            except (TypeError, ValueError):
                d_mm = 12.0
        d = max(d_mm / 1000.0, 1e-6)
        area = 3.141592653589793 * (d / 2.0) ** 2
        v = q / area
        re = rho * v * d / mu if mu > 0 else 0.0
        friction = 64.0 / re if 0 < re < 2300 else (0.316 / re ** 0.25 if re > 0 else 0.0)
        drop = friction * (length_m / d) * (rho * v * v / 2.0)
        rep.legs.append(Leg(str(op.get("id", "")), str(op.get("label") or op.get("id", "")), length_m,
                            d_mm, v, re, friction, drop))
        rep.tube_drop_pa += drop
    drops = spec.get("pressure_drops_pa")
    if isinstance(drops, dict):
        vals = [v for v in drops.values() if isinstance(v, (int, float)) and not isinstance(v, bool)]
        rep.minor_drop_pa = float(sum(vals))
        rep.notes.append("Component pressure drops came from the program's pressure_drops_pa; they are not measured "
                         "by Replicator.")
    elif isinstance(spec.get("minor_loss_pa"), (int, float)):
        rep.minor_drop_pa = float(spec["minor_loss_pa"])
        rep.notes.append("Minor loss is the program's minor_loss_pa, not a measurement.")
    else:
        rep.notes.append("Tube friction only. Blocks, radiators and fittings add loss; supply pressure_drops_pa to "
                         "include them.")
    rep.required_head_m = rep.total_drop_pa / (rho * G) if rho else None
    pump = spec.get("pump") if isinstance(spec.get("pump"), dict) else {}
    try:
        rep.pump_head_m = float(pump.get("head_m")) if pump.get("head_m") is not None else None
    except (TypeError, ValueError):
        rep.pump_head_m = None
    if rep.legs:
        rep.notes.append(f"{len(rep.legs)} pipe runs, {sum(l.length_m for l in rep.legs):.2f} m of tube. "
                         f"Water at 25 C: rho {rho:g} kg/m3, mu {mu:g} Pa s.")
    return rep


def _point_tangent(points: list[list[float]], t: float) -> tuple[list[float], list[float]]:
    total = max(_length(points), 1e-9)
    d = max(0.0, min(1.0, t)) * total
    for a, b in zip(points, points[1:]):
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        L = (dx * dx + dy * dy + dz * dz) ** 0.5
        if d <= L or (a, b) == (points[-2], points[-1]):
            f = d / L if L > 0 else 0.0
            f = max(0.0, min(1.0, f))
            return [a[0] + dx * f, a[1] + dy * f, a[2] + dz * f], [dx / L, dy / L, dz / L] if L > 0 else [0.0, 0.0, 1.0]
        d -= L
    return list(points[-1]), [0.0, 0.0, 1.0]


def markers(program: dict, comps: list[Component] | None = None, spacing_mm: float = 90.0) -> list[dict]:
    """Static arrow positions along every flow run: position, tangent, colour and size, all plain lists.

    The viewport uses these instead of computing tangents in QML; a marker is a fixed-size arrow so its binding cannot
    fail before the segment data is ready.
    """
    out: list[dict] = []
    for i, seg in enumerate(segments(program, comps)):
        pts = seg.get("points") or []
        if len(pts) < 2:
            continue
        total = max(_length(pts), 1.0)
        n = max(2, min(12, round(total / max(spacing_mm, 30.0))))
        for k in range(n):
            pos, tangent = _point_tangent(pts, (k + 0.5) / n)
            out.append({"segment": seg["id"], "index": k, "count": n, "position": pos,
                        "direction": tangent, "color": seg["color"], "diameter_mm": seg["diameter_mm"],
                        "medium": seg["medium"]})
    return out
