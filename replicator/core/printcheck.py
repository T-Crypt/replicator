"""Printability: what an FDM printer will struggle with, measured on the exact solid (FR-PR-15).

Three measurements per part, after the replica scale. Each part is judged as printed on its own, standing on its
lowest face with program Y up: a chip resting on a board is not an overhang, because a multi-part replica prints
its parts separately (core/fit.py splits it the same way). A part is attributed its own findings, never a figure
pooled across bodies (the dfam-check rule).
- overhang: area of down-facing surface steeper than the self-supporting angle, not resting on the bed;
- wall: local thickness from inward rays at area-weighted surface samples; reported as the 5th percentile (p05)
  and the minimum, and judged on p05 because one ray grazing an edge can fake a thin minimum (the dfam-check rule);
- feature: the part's smallest bounding extent, the size of a pin, fin or railing.

The measurements are facts; the verdicts compare them with the cited limits in LIMITS and say which limit they
used. Wall thickness from rays is an approximation near edges and corners, labelled as such. Nothing here
certifies a print.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np

from .critique import Issue
from .evaluate import Shape

__all__ = ["LIMITS", "PartPrint", "measure", "issues", "report"]

UNIT_TO_MM = {"mm": 1.0, "cm": 10.0, "m": 1000.0}
# FDM with a 0.4 mm nozzle. Source: Protolabs Network (hubs.com) FDM design guide and key design considerations,
# fetched 2026-12-05 (replicator/knowledge/fdm_rules.md).
LIMITS = {
    "wall_mm": 0.8,            # "all 3D printers can print walls thicker than 0.8 mm"
    "overhang_deg": 45.0,      # self-supporting up to 45 degrees from vertical
    "feature_mm": 0.8,         # a feature thinner than a wall does not print
    "source": "Protolabs Network FDM design guide (hubs.com), fetched 2026-12-05",
}
_RAYS_PER_PART = 300
_TRI_CHUNK = 20000


@dataclass
class PartPrint:
    id: str
    label: str
    component: str
    overhang_mm2: float
    overhang_fraction: float
    wall_p05_mm: float | None
    wall_min_mm: float | None
    wall_samples: int
    feature_mm: float

    def as_dict(self) -> dict:
        return asdict(self)


def _mesh(shape: Shape, k: float) -> tuple[np.ndarray, np.ndarray]:
    mesh = shape.manifold.to_mesh()
    V = np.asarray(mesh.vert_properties[:, :3], np.float64) * k
    F = np.asarray(mesh.tri_verts, np.int64)
    return V, F


def _ray_hits(origins: np.ndarray, dirs: np.ndarray, tri: np.ndarray) -> np.ndarray:
    """Nearest positive hit distance of each ray against triangles tri [m, 3, 3] (Moller-Trumbore); inf on a miss."""
    best = np.full(len(origins), np.inf)
    eps = 1e-9
    for s in range(0, len(tri), _TRI_CHUNK):
        t3 = tri[s:s + _TRI_CHUNK]
        v0, e1, e2 = t3[:, 0], t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]
        p = np.cross(dirs[:, None, :], e2[None])                     # [r, m, 3]
        det = np.einsum("mk,rmk->rm", e1, p)
        ok = np.abs(det) > eps
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        tv = origins[:, None, :] - v0[None]
        u = np.einsum("rmk,rmk->rm", tv, p) * inv
        q = np.cross(tv, e1[None])
        v = np.einsum("rk,rmk->rm", dirs, q) * inv
        t = np.einsum("mk,rmk->rm", e2, q) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
        t = np.where(hit, t, np.inf)
        best = np.minimum(best, t.min(axis=1))
    return best


def _thickness(V: np.ndarray, F: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    tri = V[F]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area2 = np.linalg.norm(n, axis=1)
    keep = area2 > 1e-12
    if not keep.any():
        return np.array([])
    tri, n, area2 = tri[keep], n[keep], area2[keep]
    n = n / area2[:, None]
    k = min(_RAYS_PER_PART, len(tri))
    idx = rng.choice(len(tri), size=k, replace=len(tri) < k, p=area2 / area2.sum())
    a, b = rng.random(k), rng.random(k)
    flip = a + b > 1
    a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
    pts = tri[idx, 0] + a[:, None] * (tri[idx, 1] - tri[idx, 0]) + b[:, None] * (tri[idx, 2] - tri[idx, 0])
    dirs = -n[idx]                                                    # outward normals, so inward is minus
    d = _ray_hits(pts + dirs * 1e-4, dirs, tri)
    return d[np.isfinite(d)]


def measure(shapes: list[Shape], units: str = "mm", scale: float = 1.0, seed: int = 0) -> list[PartPrint]:
    """Measure every part at `scale` (the replica factor; 1 = full size), in millimetres."""
    k = UNIT_TO_MM.get(units, 1.0) * float(scale)
    limit = math.cos(math.radians(LIMITS["overhang_deg"]))         # a normal pointing down more steeply than this
    rng = np.random.default_rng(seed)
    out = []
    for s in shapes:
        V, F = _mesh(s, k)
        if len(F) == 0:
            continue
        tri = V[F]
        bed = V[:, 1].min()                                           # this part's own print bed
        cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        area = np.linalg.norm(cross, axis=1) / 2
        with np.errstate(invalid="ignore", divide="ignore"):
            ny = np.where(area > 0, cross[:, 1] / (2 * area), 0.0)
        on_bed = tri[:, :, 1].max(axis=1) <= bed + 0.2              # faces lying on the plate need no support
        over = (ny < -limit) & ~on_bed
        total = float(area.sum()) or 1.0
        th = _thickness(V, F, rng)
        ext = V.max(axis=0) - V.min(axis=0)
        out.append(PartPrint(
            id=s.id, label=s.label, component=s.component,
            overhang_mm2=round(float(area[over].sum()), 1),
            overhang_fraction=round(float(area[over].sum()) / total, 4),
            wall_p05_mm=round(float(np.percentile(th, 5)), 3) if len(th) else None,
            wall_min_mm=round(float(th.min()), 3) if len(th) else None,
            wall_samples=int(len(th)),
            feature_mm=round(float(ext.min()), 3),
        ))
    return out


def issues(parts: list[PartPrint], min_overhang_fraction: float = 0.02) -> list[Issue]:
    """Warnings for the critic and the Issues panel; each names the limit and its source. Never `fix`: a model
    should not chase a printability warning on a build nobody asked to print."""
    src = LIMITS["source"]
    found = []
    for p in parts:
        subject = p.component or p.id
        if p.feature_mm < LIMITS["feature_mm"]:
            found.append(Issue("print", "warn", subject,
                               f"{p.label} is {p.feature_mm:.2f} mm at its thinnest, under the "
                               f"{LIMITS['feature_mm']} mm a printer can lay down ({src}); thicken or drop it"))
        elif p.wall_p05_mm is not None and p.wall_p05_mm < LIMITS["wall_mm"]:
            found.append(Issue("print", "warn", subject,
                               f"{p.label} has walls near {p.wall_p05_mm:.2f} mm (p05 of {p.wall_samples} rays, "
                               f"min {p.wall_min_mm:.2f}; measured by rays, approximate near edges), under "
                               f"{LIMITS['wall_mm']} mm ({src})"))
        if p.overhang_fraction >= min_overhang_fraction:
            found.append(Issue("print", "warn", subject,
                               f"{p.label}: {p.overhang_mm2:.0f} mm2 ({p.overhang_fraction:.0%} of its surface) "
                               f"overhangs past {LIMITS['overhang_deg']:.0f} degrees and needs support or a new "
                               f"orientation ({src})"))
    return found


def report(shapes: list[Shape], units: str = "mm", scale: float = 1.0) -> dict:
    parts = measure(shapes, units, scale)
    return {"scale": scale, "limits": dict(LIMITS), "parts": [p.as_dict() for p in parts],
            "issues": [i.as_dict() for i in issues(parts)],
            "not_checked": ["bridges", "trapped resin or powder", "warping", "layer-direction strength"]}
