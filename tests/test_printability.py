import json
import math

import pytest

from replicator.core import printability
from replicator.core.evaluate import Evaluator


def prog(*ops):
    return {"version": 1, "units": "mm", "ops": list(ops)}


def report(program, **settings):
    shapes = Evaluator().step(program)
    return printability.check(program, shapes, printability.PrintSettings(**settings) if settings else None)


def checks(r):
    return [f.check for f in r.findings]


def test_a_cube_fits_and_passes():
    r = report(prog({"id": "cube", "op": "box", "params": {"size": [50, 50, 50]}}))
    assert r.ok
    assert r.findings == []
    assert r.fix_count == 0 and r.warn_count == 0


def test_an_oversized_box_fails_bed_fit():
    r = report(prog({"id": "slab", "op": "box", "params": {"size": [300, 20, 20]}}))
    assert not r.ok
    (f,) = r.findings
    assert f.check == "bed_fit" and f.severity == "fix"
    assert f.measured["size"] == [300.0, 20.0, 20.0]
    assert f.measured["bed_footprint"] == [220.0, 220.0]


def test_a_too_tall_part_is_flagged():
    r = report(prog({"id": "tower", "op": "box", "params": {"size": [20, 300, 20]}}))
    (f,) = r.findings
    assert f.check == "tall" and f.severity == "fix"
    assert f.measured["height"] == pytest.approx(300.0)
    assert f.measured["bed_height"] == pytest.approx(250.0)


def test_a_60_degree_overhang_is_flagged():
    # A cone with its apex on the bed: every downward face is 60 degrees from vertical.
    radius = 20 * math.tan(math.radians(60))
    r = report(prog({"id": "cone", "op": "cylinder",
                     "params": {"height": 20, "radius": radius, "radius_top": 0, "segments": 64,
                                "rotate": [180, 0, 0]}}))
    over = [f for f in r.findings if f.check == "overhang"]
    assert len(over) == 1 and over[0].severity == "warn"
    m = over[0].measured
    assert m["min_angle_deg"] == pytest.approx(60, abs=1)
    assert m["area_mm2"] > 0 and 0 < m["share"] < 1
    # A looser threshold keeps the same faces.
    loose = report(prog({"id": "cone", "op": "cylinder",
                         "params": {"height": 20, "radius": radius, "radius_top": 0, "segments": 64,
                                    "rotate": [180, 0, 0]}}), overhang_angle=70)
    assert "overhang" not in checks(loose)


def test_a_thin_fin_is_flagged():
    r = report(prog({"id": "fin", "op": "box", "params": {"size": [0.4, 20, 20]}}))
    thin = [f for f in r.findings if f.check == "thin"]
    assert len(thin) == 1
    f = thin[0]
    assert f.severity == "warn"
    assert f.approximate
    assert f.measured["thickness_mm"] == pytest.approx(0.4, abs=0.02)
    assert f.measured["min_wall_mm"] == pytest.approx(0.8)


def test_a_manifold_result_is_reported_and_json_safe():
    r = report(prog({"id": "cube", "op": "box", "params": {"size": [50, 50, 50]}}))
    p = r.parts[0]
    assert p.status == "NoError"
    assert p.watertight
    assert p.boundary_edges == 0 and p.nonmanifold_edges == 0 and p.inconsistent_edges == 0
    assert p.genus == 0
    assert p.triangles == 12
    assert p.thickness == pytest.approx(50.0, abs=0.1)
    json.dumps(r.as_dict())  # every value handed out is a plain Python type


def test_lengths_are_converted_to_millimetres():
    p = {"version": 1, "units": "cm", "ops": [{"id": "c", "op": "box", "params": {"size": [10, 10, 10]}}]}
    r = printability.check(p, Evaluator().step(p))
    assert r.units == "cm"
    assert r.parts[0].size == (100.0, 100.0, 100.0)
    assert r.parts[0].thickness == pytest.approx(100.0, abs=0.1)
    assert r.ok
