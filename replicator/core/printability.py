"""Printability checks: measure a built program against a printer's limits.

Pure CPU, no Qt. The input is a validated BuildProgram and the shapes an ``Evaluator`` produced. Nothing is
re-oriented or repaired: the checks report what the model already is. Every finding carries the numbers it was
measured from; a measurement that is only an estimate says so.

    from replicator.core.evaluate import Evaluator
    from replicator.core import printability
    shapes = Evaluator().step(program)
    report = printability.check(program, shapes)
    report.fix_count

Checks (one finding per problem, per part):

- ``bed_fit``: part bounding box footprint (X by Z) against the bed, orientation unchanged.
- ``tall``: part height (Y) against the bed height.
- ``manifold``: the solid's status plus measured mesh edge counts (boundary, non-manifold, inconsistent).
- ``overhang``: area and share of downward triangles steeper than the overhang angle, from face normals.
- ``thin``: local thickness measured by casting a ray inward from sampled faces; approximate by nature.

Bed sizes are given in printer order (X, Y, Z) with Z up. The model is Y-up, so the height limit is the bed's
third number and the depth limit its second. Program lengths in cm or m are converted to millimetres for the
report; angles and counts are unaffected.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

# A face is unsupported when its surface makes an angle with the vertical larger than this. A vertical wall is
# 0 degrees; a horizontal ceiling is 90. Downward face normals give the angle directly: asin(-n.y).
DEFAULT_BED = (220.0, 220.0, 250.0)  # printer X, Y (depth), Z (height)
UNIT_MM = {"mm": 1.0, "cm": 10.0, "m": 1000.0}  # report lengths are converted to millimetres


@dataclass(frozen=True)
class PrintSettings:
    """Printer limits, all in millimetres."""

    nozzle_diameter: float = 0.4
    layer_height: float = 0.2
    overhang_angle: float = 45.0  # degrees from vertical
    min_wall: float = 0.8
    bed: tuple[float, float, float] = DEFAULT_BED  # printer X, Y (depth), Z (height)
    thickness_samples: int = 200

    def bed_limits(self) -> tuple[float, float, float]:
        """Bed limits in model axes (X, Y height, Z depth)."""
        return (float(self.bed[0]), float(self.bed[2]), float(self.bed[1]))

    def validate(self) -> None:
        if self.nozzle_diameter <= 0 or not np.isfinite(self.nozzle_diameter):
            raise ValueError("nozzle_diameter must be a positive number")
        if self.layer_height <= 0 or not np.isfinite(self.layer_height):
            raise ValueError("layer_height must be a positive number")
        if not 0 < self.overhang_angle < 90:
            raise ValueError("overhang_angle must be between 0 and 90 degrees")
        if self.min_wall <= 0 or not np.isfinite(self.min_wall):
            raise ValueError("min_wall must be a positive number")
        if len(self.bed) != 3 or any(b <= 0 for b in self.bed):
            raise ValueError("bed must be three positive numbers (X, Y, Z)")
        if self.thickness_samples < 1:
            raise ValueError("thickness_samples must be at least 1")


@dataclass
class Finding:
    part: str
    label: str
    check: str
    severity: str  # "fix" or "warn"
    message: str
    measured: dict[str, Any] = field(default_factory=dict)
    approximate: bool = False

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PartReport:
    part: str
    label: str
    component: str
    status: str  # "NoError" for a built solid, "NotManifold" for an imported raw mesh
    watertight: bool
    genus: int
    triangles: int
    volume: float
    bbox: tuple[float, float, float, float, float, float]
    size: tuple[float, float, float]
    boundary_edges: int
    nonmanifold_edges: int
    inconsistent_edges: int
    thickness: float | None = None  # approximate min local thickness, None when not measured
    thickness_samples: int = 0
    findings: list[Finding] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["findings"] = [f.as_dict() if isinstance(f, Finding) else f for f in self.findings]
        return d


@dataclass
class PrintReport:
    settings: dict[str, Any]
    units: str = "mm"
    parts: list[PartReport] = field(default_factory=list)

    @property
    def findings(self) -> list[Finding]:
        return [f for p in self.parts for f in p.findings]

    @property
    def fix_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "fix")

    @property
    def warn_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "warn")

    @property
    def ok(self) -> bool:
        return self.fix_count == 0

    def as_dict(self) -> dict[str, Any]:
        return {"units": self.units, "settings": self.settings,
                "parts": [p.as_dict() for p in self.parts],
                "fix_count": self.fix_count, "warn_count": self.warn_count}


def check(program: dict, shapes: list, settings: PrintSettings | None = None) -> PrintReport:
    """Measure every shape in ``shapes`` (the visible parts of ``program``) and return a report."""
    st = settings or PrintSettings()
    st.validate()
    units = str(program.get("units", "mm"))
    scale = UNIT_MM.get(units)
    if scale is None:
        raise ValueError(f"unsupported units {units!r}; use mm, cm or m")
    report = PrintReport(settings=_settings_dict(st), units=units)
    for shape in shapes:
        report.parts.append(_part(shape, st, scale))
    return report


def _settings_dict(st: PrintSettings) -> dict[str, Any]:
    d = asdict(st)
    d["bed"] = [float(v) for v in st.bed]
    return d


def _part(shape, st: PrintSettings, scale: float = 1.0) -> PartReport:
    m = shape.manifold
    mesh = m.to_mesh()
    V = np.asarray(mesh.vert_properties[:, :3], np.float64)
    F = np.asarray(mesh.tri_verts, np.int64).reshape(-1, 3)
    tri = _triangles(V, F)
    status = _status_name(m)
    raw_bbox = tuple(float(v) for v in m.bounding_box())
    bbox = tuple(v * scale for v in raw_bbox)
    size = (bbox[3] - bbox[0], bbox[4] - bbox[1], bbox[5] - bbox[2])
    edges = _edge_health(F)
    watertight = status == "NoError" and edges["boundary"] == 0 and edges["nonmanifold"] == 0 \
        and edges["inconsistent"] == 0
    try:
        genus = int(m.genus())
    except Exception:  # noqa: BLE001 - raw meshes and older kernels may not answer
        genus = -1
    part = PartReport(
        part=str(shape.id), label=str(shape.label), component=str(getattr(shape, "component", "")),
        status=status, watertight=watertight, genus=genus, triangles=int(len(F)),
        volume=float(m.volume()) * scale ** 3, bbox=bbox, size=size, boundary_edges=edges["boundary"],
        nonmanifold_edges=edges["nonmanifold"], inconsistent_edges=edges["inconsistent"])

    _check_bed(part, st)
    if not watertight:
        part.findings.append(Finding(
            part=part.part, label=part.label, check="manifold", severity="fix",
            message=f"{status}: {edges['boundary']} boundary edges, {edges['nonmanifold']} non-manifold edges, "
                    f"{edges['inconsistent']} inconsistently wound edges",
            measured={"status": status, "boundary_edges": edges["boundary"],
                      "nonmanifold_edges": edges["nonmanifold"],
                      "inconsistent_edges": edges["inconsistent"], "triangles": int(len(F))}))
    if tri is not None:
        _check_overhang(part, tri, st, scale)
        if status == "NoError":  # a ray cast needs a closed solid to be meaningful
            _check_thin(part, m, tri, st, scale)
    return part


def _status_name(m) -> str:
    try:
        return str(m.status().name)
    except Exception:  # noqa: BLE001
        return "Unknown"


def _triangles(V: np.ndarray, F: np.ndarray):
    """Unit outward face normals, triangle areas and centroids, or None for an empty mesh."""
    if len(F) == 0 or len(V) == 0:
        return None
    a, b, c = (V[F[:, i]] for i in range(3))
    cross = np.cross(b - a, c - a)
    areas = 0.5 * np.linalg.norm(cross, axis=1)
    good = areas > 1e-12
    normals = np.zeros_like(cross)
    normals[good] = cross[good] / (2.0 * areas[good, None])
    centroids = (a + b + c) / 3.0
    return {"normals": normals, "areas": areas, "centroids": centroids, "good": good,
            "V": V, "F": F}


def _edge_health(F: np.ndarray) -> dict[str, int]:
    """Count mesh edges by how many triangles use them; also count inconsistent winding on shared edges."""
    if len(F) == 0:
        return {"boundary": 0, "nonmanifold": 0, "inconsistent": 0}
    directed = np.stack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], axis=1).reshape(-1, 2)
    undirected = np.sort(directed, axis=1)
    _, inverse, counts = np.unique(undirected, axis=0, return_inverse=True, return_counts=True)
    # A closed, consistently wound mesh has two uses per edge, in opposite directions.
    sign = np.where(directed[:, 0] < directed[:, 1], 1.0, -1.0)
    flow = np.bincount(inverse.reshape(-1), weights=sign, minlength=len(counts))
    boundary = int(np.count_nonzero(counts == 1))
    nonmanifold = int(np.count_nonzero(counts > 2))
    inconsistent = int(np.count_nonzero((counts == 2) & (np.abs(flow) > 0.5)))
    return {"boundary": boundary, "nonmanifold": nonmanifold, "inconsistent": inconsistent}


def _check_bed(part: PartReport, st: PrintSettings) -> None:
    limits = st.bed_limits()
    sx, sz = part.size[0], part.size[2]
    footprint_over = []
    if sx > limits[0] + 1e-6:
        footprint_over.append(f"X {sx:.1f} > {limits[0]:.0f}")
    if sz > limits[2] + 1e-6:
        footprint_over.append(f"Z {sz:.1f} > {limits[2]:.0f}")
    if footprint_over:
        part.findings.append(Finding(
            part=part.part, label=part.label, check="bed_fit", severity="fix",
            message=f"footprint does not fit the bed ({', '.join(footprint_over)} mm; part is "
                    f"{sx:.1f} x {sz:.1f} mm, bed is {limits[0]:.0f} x {limits[2]:.0f} mm)",
            measured={"size": [float(v) for v in part.size],
                      "bed_footprint": [limits[0], limits[2]]}))
    if part.size[1] > limits[1] + 1e-6:
        part.findings.append(Finding(
            part=part.part, label=part.label, check="tall", severity="fix",
            message=f"too tall for the bed: {part.size[1]:.1f} mm high, the bed allows {limits[1]:.0f} mm",
            measured={"height": float(part.size[1]), "bed_height": limits[1]}))


def _check_overhang(part: PartReport, tri: dict, st: PrintSettings, scale: float = 1.0) -> None:
    n, areas, centroids = tri["normals"], tri["areas"], tri["centroids"]
    down = n[:, 1] < -1e-9
    # The model is not moved or re-seated, so treat the part as resting on the bed: downward faces within one
    # layer of its lowest point lie on the bed and need no support.
    if np.any(down):
        floor = float(tri["V"][:, 1].min())
        down &= centroids[:, 1] > floor + st.layer_height
    if not np.any(down):
        return
    angles = np.degrees(np.arcsin(np.clip(-n[down, 1], 0.0, 1.0)))
    bad = angles > st.overhang_angle + 1e-9
    if not np.any(bad):
        return
    area = float(areas[down][bad].sum()) * scale ** 2
    total = float(areas.sum()) * scale ** 2
    share = area / total if total > 0 else 0.0
    thr = float(st.overhang_angle)
    part.findings.append(Finding(
        part=part.part, label=part.label, check="overhang", severity="warn",
        message=f"{area:.0f} mm2 ({share:.0%}) of downward faces are steeper than {thr:g} deg from vertical "
                f"(steepest {float(angles[bad].max()):.1f} deg); they need support or a different orientation",
        measured={"area_mm2": area, "share": share, "face_count": int(bad.sum()),
                  "min_angle_deg": float(angles[bad].min()), "max_angle_deg": float(angles[bad].max()),
                  "threshold_deg": thr}))


def _check_thin(part: PartReport, m, tri: dict, st: PrintSettings, scale: float = 1.0) -> None:
    V, F = tri["V"], tri["F"]
    areas, normals, centroids = tri["areas"], tri["normals"], tri["centroids"]
    # Skip slivers: a triangle narrower than half the minimum wall gives an unreliable centroid ray.
    a, b, c = (V[F[:, i]] for i in range(3))
    longest = np.maximum.reduce([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1),
                                 np.linalg.norm(a - c, axis=1)])
    altitude = 2.0 * areas / np.maximum(longest, 1e-12)
    usable = np.flatnonzero(tri["good"] & (areas > 0) & (altitude > 0.5 * st.min_wall / scale))
    if len(usable) == 0:
        return
    count = min(int(st.thickness_samples), len(usable))
    rng = np.random.default_rng(0)  # deterministic
    weights = areas[usable] / areas[usable].sum()
    pick = rng.choice(usable, size=count, replace=False, p=weights)
    diag = float(np.linalg.norm(V.max(0) - V.min(0)))
    eps = max(1e-4, diag * 1e-6)
    limit = diag * 2.0 + st.min_wall * 4.0 / scale
    thicknesses: list[float] = []
    for tid in pick:
        origin = centroids[tid] - normals[tid] * eps
        hits = m.ray_cast(tuple(origin), tuple(centroids[tid] - normals[tid] * limit))
        for h in hits:
            d = float(np.linalg.norm(np.asarray(h.position, np.float64) - origin))
            if d > eps * 2.0:
                thicknesses.append((d + eps) * scale)
                break
    if not thicknesses:
        return
    thicknesses = np.sort(np.asarray(thicknesses))
    # A single ray can graze a sharp rim. The 5th percentile is the reported thickness; the raw minimum is
    # kept in `measured` so nothing is hidden.
    t = float(np.percentile(thicknesses, 5))
    part.thickness_samples = len(thicknesses)
    part.thickness = t
    if t >= st.min_wall:
        return
    severity = "fix" if t < st.nozzle_diameter else "warn"
    part.findings.append(Finding(
        part=part.part, label=part.label, check="thin", severity=severity,
        message=f"thin feature about {t:.2f} mm (below the {st.min_wall:g} mm minimum; nozzle "
                f"{st.nozzle_diameter:g} mm); 5th percentile of {part.thickness_samples} sampled faces, "
                f"raw minimum {float(thicknesses[0]):.2f} mm",
        measured={"thickness_mm": t, "min_mm": float(thicknesses[0]), "min_wall_mm": st.min_wall,
                  "nozzle_diameter_mm": st.nozzle_diameter, "samples": part.thickness_samples},
        approximate=True))
