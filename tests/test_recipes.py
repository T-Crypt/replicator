import copy

import pytest

from replicator.core import recipes
from replicator.core.evaluate import Evaluator
from replicator.core.program import ProgramError, check


def hinge(**params):
    return {"version": 1, "name": "Hinge", "units": "mm", "materials": {}, "components": [{"id": "h", "label": "Hinge"}],
            "ops": [{"id": "h", "op": "recipe", "component": "h",
                     "params": {"recipe": "print_in_place_hinge", "length": 40, **params}}]}


def test_the_hinge_recipe_expands_into_a_plain_program_of_two_separate_leaves():
    prog = check(hinge())
    assert all(op["op"] != "recipe" for op in prog["ops"])
    shapes = Evaluator().step(prog)
    assert [s.label for s in shapes] == ["Leaf A with Pin", "Leaf B"]
    lo = [min(s.manifold.bounding_box()[i] for s in shapes) for i in range(3)]
    hi = [max(s.manifold.bounding_box()[i + 3] for s in shapes) for i in range(3)]
    assert hi[0] - lo[0] == pytest.approx(40)
    assert lo[1] == pytest.approx(0, abs=1e-6)                    # both leaves on the bed


@pytest.mark.parametrize("clearance", [0.3, 0.5])
def test_the_leaves_are_exactly_the_clearance_apart(clearance):
    a, b = Evaluator().step(check(hinge(clearance=clearance)))
    assert a.manifold.min_gap(b.manifold, 3.0) == pytest.approx(clearance, abs=0.01)


def test_a_placed_hinge_moves_both_leaves_together():
    a, b = Evaluator().step(check(hinge(translate=[100, 0, 0])))
    assert a.manifold.bounding_box()[0] == pytest.approx(80)
    assert a.manifold.min_gap(b.manifold, 3.0) == pytest.approx(0.4, abs=0.01)


def test_bad_recipe_params_come_back_as_errors_the_model_can_repair():
    with pytest.raises(ProgramError, match="knuckles must be odd"):
        check(hinge(knuckles=4))
    with pytest.raises(ProgramError, match="unknown recipe"):
        p = hinge(); p["ops"][0]["params"]["recipe"] = "flux_capacitor"; check(p)
    with pytest.raises(ProgramError, match="does not take params"):
        check(hinge(colour="red"))
    with pytest.raises(ProgramError, match="would not print"):
        check(hinge(thickness=1, clearance=0.5))


def test_expansion_is_deterministic():
    assert check(copy.deepcopy(hinge())) == check(copy.deepcopy(hinge()))
    assert "print_in_place_hinge" in recipes.describe()
