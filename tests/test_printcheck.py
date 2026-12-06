import pytest

from replicator.core import printcheck
from replicator.core.evaluate import Evaluator
from replicator.core.program import check


def shapes(*ops):
    prog = {"version": 1, "name": "t", "units": "mm", "materials": {}, "components": [], "ops": list(ops)}
    return Evaluator().step(check(prog))


def test_a_plain_block_prints_with_no_warnings():
    parts = printcheck.measure(shapes({"id": "b", "op": "box", "params": {"size": [20, 20, 20], "translate": [0, 10, 0]}}))
    assert parts[0].overhang_fraction == 0.0               # its bottom face rests on the bed
    assert parts[0].wall_p05_mm == pytest.approx(20, abs=0.5)
    assert printcheck.issues(parts) == []


def test_a_thin_plate_is_reported_with_its_measured_thickness():
    s = shapes({"id": "b", "op": "box", "params": {"size": [30, 30, 30], "translate": [0, 15, 0]}},
               {"id": "fin", "op": "box", "params": {"size": [0.5, 20, 20], "translate": [30, 10, 0]}})
    parts = {p.id: p for p in printcheck.measure(s)}
    assert parts["fin"].feature_mm == pytest.approx(0.5)
    msgs = [i.message for i in printcheck.issues(list(parts.values()))]
    assert len(msgs) == 1 and "0.50 mm at its thinnest" in msgs[0] and "hubs.com" in msgs[0]


def test_a_hollow_shell_reports_its_wall_from_rays():
    s = shapes({"id": "t", "op": "tube", "params": {"radius": 20, "wall": 0.6, "height": 30, "translate": [0, 15, 0]}})
    p = printcheck.measure(s)[0]
    assert p.wall_p05_mm == pytest.approx(0.6, abs=0.1)
    assert any("walls near" in i.message for i in printcheck.issues([p]))


def test_overhang_counts_the_arms_of_one_solid_not_a_separate_part_resting_on_another():
    s = shapes({"id": "stem", "op": "box", "params": {"size": [10, 20, 10], "translate": [0, 10, 0]}},
               {"id": "bar", "op": "box", "params": {"size": [50, 5, 10], "translate": [0, 22.5, 0]}})
    parts = {p.id: p for p in printcheck.measure(s)}
    assert parts["stem"].overhang_mm2 == 0
    assert parts["bar"].overhang_mm2 == 0          # printed on its own, the bar lies on its underside

    # one solid T: the arms hang past the stem and need support
    s = shapes({"id": "stem", "op": "box", "params": {"size": [10, 20, 10], "translate": [0, 10, 0]}},
               {"id": "bar", "op": "box", "params": {"size": [50, 5, 10], "translate": [0, 22.5, 0]}},
               {"id": "t", "op": "boolean", "inputs": ["stem", "bar"], "params": {"mode": "union"}})
    p = printcheck.measure(s)[0]
    assert p.overhang_mm2 == pytest.approx(40 * 10, rel=0.01)   # the underside of both arms, 20 + 20 by 10
    assert any("overhangs past 45 degrees" in i.message for i in printcheck.issues([p]))


def test_scaling_a_replica_down_shrinks_its_features():
    s = shapes({"id": "b", "op": "box", "params": {"size": [40, 40, 4], "translate": [0, 20, 0]}})
    assert printcheck.measure(s, scale=1.0)[0].feature_mm == pytest.approx(4)
    assert printcheck.measure(s, scale=0.1)[0].feature_mm == pytest.approx(0.4)
    assert printcheck.issues(printcheck.measure(s, scale=0.1))
