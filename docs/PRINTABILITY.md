# Printability

A headless check of a built program against a printer's limits. It is a core module
(`replicator/core/printability.py`) with a CLI (`tools/printcheck.py`). It is not wired into the GUI or the critic
yet, and it does not slice anything.

```sh
.venv/bin/python -m tools.printcheck fixtures/rocket_engine.json
.venv/bin/python -m tools.printcheck program.json --json
```

The command exits `1` when any finding is a `fix`. `--json` prints every part record and finding with its measured
numbers.

```python
from replicator.core import printability
from replicator.core.evaluate import Evaluator

shapes = Evaluator().step(program)
report = printability.check(program, shapes)          # defaults, or PrintSettings(...)
report.ok, report.fix_count, report.warn_count
for part in report.parts:
    for finding in part.findings:
        print(finding.severity, finding.check, finding.message, finding.measured)
```

## Defaults

| Setting | Default | Used for |
|---|---|---|
| `nozzle_diameter` | 0.4 mm | thin features below it are a fix |
| `layer_height` | 0.2 mm | bed-contact band for overhangs |
| `overhang_angle` | 45 deg from vertical | unsupported downward faces |
| `min_wall` | 0.8 mm | thin features below it are a warning |
| `bed` | 220 x 220 x 250 mm | footprint (X by Z) and height, printer order |
| `thickness_samples` | 200 | faces sampled for local thickness |

Settings are in millimetres. Program lengths in `cm` or `m` are converted to millimetres before measurement, and
the report says which source units it came from. The bed is given in printer order (X, Y depth, Z height). The model is Y-up, so the bed limits in model axes are X = 220, Y (height) = 250,
Z (depth) = 220.

Severity: `fix` means the part fails a hard limit (does not fit, too tall, not a closed manifold, or a feature
thinner than the nozzle). `warn` means it needs attention but can be printed (supports, or a wall between the
nozzle and the minimum wall).

## What is measured

Each check runs per visible part (the leaves `Evaluator.step` returns). All numbers come from the built mesh.

- **Bed fit.** The part's bounding box in X and Z against the bed footprint. The part is not moved or re-oriented.
  An oversize axis is named with both numbers. `fix`.
- **Too tall.** The part's Y extent against the bed height. `fix`. Bed fit covers the model's X and Z footprint;
  this check covers its Y height.
- **Manifold / watertight.** The solid's status (`NoError` for a built solid, `NotManifold` for an imported raw
  mesh) plus measured mesh edge counts: edges used by one triangle (boundary), by more than two (non-manifold),
  and shared edges whose two triangles wind in the same direction (inconsistent). A part is watertight only when
  all four are clean. `fix` when not.
- **Overhang.** Every triangle's normal gives its surface angle from vertical: `asin(-n.y)` in degrees for a
  downward face (a vertical wall is 0, a ceiling is 90). The area and share of downward triangles above the
  threshold are reported, with the gentlest and steepest angles and the face count. Downward faces within one
  layer height of the part's lowest point are treated as sitting on the bed and are not counted. `warn`.
  Measured exactly from face normals, but see the limits below.
- **Thin features.** Up to `thickness_samples` triangles are chosen by area, and from each centroid a ray is cast
  inward along the face normal. The first hit gives a local thickness. Triangles whose shortest altitude is below
  half the minimum wall are skipped because their centroid ray can graze a sharp rim. The reported thickness is
  the 5th percentile of the samples; the raw minimum is kept in `measured`. Below `min_wall` it is a `warn`; below
  `nozzle_diameter` it is a `fix`. `approximate` is always true for this check.

The report also carries per part: status, watertight flag, genus, triangle count, volume, bounding box, size and
the three edge counts. All values are plain Python types, safe for JSON and QML.

## What is not measured

- **Wall thickness as the slicer defines it.** The ray method estimates local material thickness, not the width
  of a sliced wall. A thin vertical wall is measured across its faces; sharp rims, fillets and blade edges give
  small values. The 5th percentile and the sliver filter reduce noise but do not guarantee a printable minimum.
  Imported raw meshes are not measured at all (no closed solid, so no meaningful ray).
- **Supports, bridges and orientation.** Overhang area is reported; no support is generated, no bridge is
  detected, and the model is never rotated to fit or print better. A flat ceiling over a gap is counted as an
  overhang even when a slicer could bridge it.
- **Bed position.** Bed fit compares sizes, not where the part sits. A part whose bounding box is inside the bed
  but lies far from the origin is not flagged. Overhang assumes the part rests on the bed at its lowest point.
- **Slicing results.** No layer count, print time, material use, toolpath, tolerance, shrinkage, thermal or
  structural analysis. `layer_height` only sets the bed-contact band; it is not used for slicing.
- **Assembly layout.** Each part is checked on its own. Several parts that fit individually are not packed onto
  one bed, and clearances between parts are not checked.
- **Nozzle and material limits beyond the thresholds above.** No minimum feature width in the XY plane, no
  maximum overhang for a specific material, no bed adhesion or warp model.

## Tests

`tests/test_printability.py` builds each case with the existing `Evaluator`: a cube fits, a 300 mm box fails the
bed, a 300 mm-tall box fails the height, an apex-down cone exposes 60-degree downward faces, a 0.4 mm fin is
reported as thin, and a built cube reports `NoError` with clean edge counts. It also checks that the report
serializes to JSON.
