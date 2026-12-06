"""Mechanism recipes (FR-AI-3): worked parametric templates the model chooses and fills in instead of inventing.

A program op `{"id": "h", "op": "recipe", "params": {"recipe": "print_in_place_hinge", "length": 40, ...}}` is
expanded by `program.check` into ordinary ops (ids prefixed with the recipe op's id), so the result is a normal,
editable BuildProgram: the recipe only writes the numbers. Every number comes from the params and the formulas
here; the model picks the recipe and its interface values (principle P2).

Each recipe: (required params, optional params with defaults, expand(op) -> list of ops).
"""
from __future__ import annotations

import math

__all__ = ["RECIPES", "expand", "describe"]


class RecipeError(ValueError):
    pass


def _num(p: dict, key: str, lo: float, hi: float) -> float:
    try:
        v = float(p[key])
    except (TypeError, ValueError):
        raise RecipeError(f"{key} must be a number")
    if not math.isfinite(v) or not lo <= v <= hi:
        raise RecipeError(f"{key} must be between {lo:g} and {hi:g}, not {v:g}")
    return v


def _hinge(op: dict) -> list[dict]:
    """Print-in-place hinge lying flat along X, both leaves on the bed (y = 0), knuckle axis at y = R.

    Leaf A carries the pin and the even knuckles; leaf B the odd knuckles, bored to the pin radius plus the
    clearance. Every face between the two leaves is `clearance` apart: knuckle ends along X, the pin in B's bore,
    each leaf plate from the other leaf's knuckles. Defaults follow fdm_rules.md (0.4 mm gap, 3 mm leaves)."""
    p = {**HINGE_DEFAULTS, **op.get("params", {})}
    L = _num(p, "length", 10, 500)
    W = _num(p, "leaf_width", 4, 200)
    t = _num(p, "thickness", 1, 20)
    c = _num(p, "clearance", 0.1, 2)
    n = int(_num(p, "knuckles", 3, 15))
    if n % 2 == 0:
        raise RecipeError("knuckles must be odd, so leaf A has a knuckle at each end")
    R = t                                       # knuckle radius: a knuckle twice the leaf thickness across
    rp = 0.45 * R                               # pin radius
    if rp - c < 0.4 or R - (rp + c) < 0.8:      # pin and bore wall at least a printable line (fdm_rules.md)
        raise RecipeError("thickness too small for this clearance: the pin or the knuckle wall would not print")
    s = (L - (n - 1) * c) / n                   # knuckle segment length
    if s < 2 * c + 1:
        raise RecipeError("too many knuckles for this length")
    oid = op["id"]
    comp = op.get("component", oid)
    mat = op.get("material")
    base = {"component": comp, **({"material": mat} if mat else {})}
    ops: list[dict] = []

    def add(id_, kind, label, params, **extra):
        ops.append({"id": f"{oid}_{id_}", "op": kind, "label": label, **base, "params": params, **extra})

    reach = R + c                                # each plate starts this far from the axis
    add("plate_a", "box", "Leaf A Plate", {"size": [L, t, W], "translate": [0, t / 2, -(reach + W / 2)]})
    add("plate_b", "box", "Leaf B Plate", {"size": [L, t, W], "translate": [0, t / 2, reach + W / 2]})
    a_parts, b_parts = [f"{oid}_plate_a"], [f"{oid}_plate_b"]
    for i in range(n):
        x = -L / 2 + i * (s + c) + s / 2
        side = "a" if i % 2 == 0 else "b"
        sign = -1 if side == "a" else 1
        add(f"knuckle_{i}", "cylinder", f"Leaf {side.upper()} Knuckle {i + 1}",
            {"radius": R, "height": s, "segments": 48, "rotate": [0, 0, 90], "translate": [x, R, 0]})
        add(f"tab_{i}", "box", f"Leaf {side.upper()} Tab {i + 1}",
            {"size": [s, t, reach], "translate": [x, t / 2, sign * reach / 2]})
        (a_parts if side == "a" else b_parts).extend([f"{oid}_knuckle_{i}", f"{oid}_tab_{i}"])
    add("pin", "cylinder", "Hinge Pin", {"radius": rp, "height": L, "segments": 40, "rotate": [0, 0, 90],
                                         "translate": [0, R, 0]})
    a_parts.append(f"{oid}_pin")
    add("bore", "cylinder", "Pin Bore", {"radius": rp + c, "height": L + 2, "segments": 40, "rotate": [0, 0, 90],
                                         "translate": [0, R, 0]})
    add("leaf_b_body", "boolean", "Leaf B Body", {"mode": "union"}, inputs=b_parts)
    ops.append({"id": f"{oid}_leaf_a", "op": "boolean", "label": "Leaf A with Pin", **base,
                "params": {"mode": "union"}, "inputs": a_parts})
    ops.append({"id": f"{oid}_leaf_b", "op": "boolean", "label": "Leaf B", **base,
                "params": {"mode": "difference"}, "inputs": [f"{oid}_leaf_b_body", f"{oid}_bore"]})
    place = {k: op["params"][k] for k in ("translate", "rotate") if k in op.get("params", {})}
    if place:                                    # place both leaves together
        for leaf in ("leaf_a", "leaf_b"):
            ops.append({"id": f"{oid}_{leaf}_placed", "op": "transform", "label": next(
                o["label"] for o in ops if o["id"] == f"{oid}_{leaf}"), **base, "input": f"{oid}_{leaf}",
                "params": dict(place)})
    return ops


HINGE_DEFAULTS = {"leaf_width": 15.0, "thickness": 3.0, "clearance": 0.4, "knuckles": 5}

RECIPES = {
    "print_in_place_hinge": ({"length"}, dict(HINGE_DEFAULTS), _hinge),
}


def describe() -> str:
    """One line per recipe for the program prompt and op_reference."""
    out = []
    for name, (req, opt, _fn) in RECIPES.items():
        o = ", ".join(f"{k} ({v:g})" for k, v in opt.items())
        out.append(f"- {name}: required {', '.join(sorted(req))}; optional {o}; optional translate, rotate")
    return "\n".join(out)


def expand(program: dict) -> list[str]:
    """Replace every `recipe` op in place with the ops it generates. Returns errors (empty when all expanded)."""
    errs: list[str] = []
    ops = program.get("ops")
    if not isinstance(ops, list) or not any(isinstance(o, dict) and o.get("op") == "recipe" for o in ops):
        return errs
    out = []
    for i, op in enumerate(ops):
        if not (isinstance(op, dict) and op.get("op") == "recipe"):
            out.append(op)
            continue
        name = (op.get("params") or {}).get("recipe")
        where = f"ops[{i}] ({op.get('id', '?')})"
        if name not in RECIPES:
            errs.append(f"{where}: unknown recipe {name!r}; recipes: {', '.join(RECIPES)}")
            continue
        req, opt, fn = RECIPES[name]
        params = op.get("params") or {}
        missing = sorted(set(req) - set(params))
        unknown = sorted(set(params) - set(req) - set(opt) - {"recipe", "translate", "rotate"})
        if missing or unknown:
            errs += [f"{where}: {name} needs params {missing}" for _ in [0] if missing]
            errs += [f"{where}: {name} does not take params {unknown}" for _ in [0] if unknown]
            continue
        try:
            out.extend(fn(op))
        except RecipeError as e:
            errs.append(f"{where}: {name}: {e}")
    if not errs:
        ops[:] = out
    return errs
