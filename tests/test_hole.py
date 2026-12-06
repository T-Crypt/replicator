import math

import pytest

from replicator.core import fasteners
from replicator.core.evaluate import EvalError, Evaluator
from replicator.core.program import check


def build(*hole_ops):
    ops = [{"id": "plate", "op": "box", "params": {"size": [40, 6, 20], "translate": [0, 3, 0]}}]
    prev = "plate"
    for i, params in enumerate(hole_ops):
        ops.append({"id": f"h{i}", "op": "hole", "input": prev, "params": params})
        prev = f"h{i}"
    return Evaluator().step(check({"version": 1, "name": "t", "units": "mm", "materials": {}, "components": [],
                                   "ops": ops}))[-1].manifold


def test_diameters_come_from_the_iso_and_insert_tables():
    assert fasteners.diameter("M4") == 4.5
    assert fasteners.diameter("m3", "close") == 3.2
    assert fasteners.diameter("M6", "tap") == 5.0
    assert fasteners.diameter("M3", "insert") == 4.0
    assert fasteners.diameter("M3", "normal", allowance=0.2) == 3.6
    with pytest.raises(ValueError, match="sizes: M2, M2.5"):
        fasteners.diameter("M7")


def test_through_holes_remove_a_cylinder_of_the_table_diameter():
    plate = 40 * 6 * 20
    m = build({"size": "M4", "at": [[-12, 0, 0], [12, 0, 0]]})
    removed = plate - m.volume()
    assert removed == pytest.approx(2 * math.pi * 2.25 ** 2 * 6, rel=0.02)


def test_a_blind_insert_hole_stops_at_its_depth():
    m = build({"size": "M3", "fit": "insert", "at": [0, 6, 0], "depth": 4})
    assert 40 * 6 * 20 - m.volume() == pytest.approx(math.pi * 2.0 ** 2 * 4, rel=0.02)


def test_a_hole_that_misses_the_part_is_an_error_the_model_can_repair():
    with pytest.raises(EvalError, match="no point in at touches the part"):
        build({"size": "M4", "at": [100, 0, 0]})
    with pytest.raises(EvalError, match="no tap hole for M2"):
        build({"size": "M2", "fit": "tap", "at": [0, 0, 0]})
