from replicator.core import assembly, flow
from replicator.core.evaluate import Evaluator


def program(path=None, **flow_over):
    p = {
        "version": 1, "units": "mm",
        "components": [{"id": "a", "label": "Pump"}, {"id": "b", "label": "Block"}],
        "ops": [
            {"id": "a", "op": "box", "component": "a", "params": {"size": [20, 20, 20], "translate": [0, 100, 0]}},
            {"id": "b", "op": "box", "component": "b", "params": {"size": [20, 20, 20], "translate": [1000, 100, 0]}},
            {"id": "run", "op": "pipe", "label": "Run A to B", "component": "a",
             "params": {"path": path or [[0, 100, 0], [1000, 100, 0]], "radius": 7}},
        ],
        "cooling": {"flow_lph": 120, "tube": {"od_mm": 14, "id_mm": 10}},
    }
    if flow_over:
        p["cooling"].update(flow_over)
    return p


def build(p):
    shapes = Evaluator().step(p)
    return shapes, assembly.components(p, shapes)


def test_pipe_becomes_a_segment_with_velocity_from_flow():
    shapes, comps = build(program())
    segs = flow.segments(program(), comps)
    assert len(segs) == 1
    assert segs[0]["points"][0] == [0.0, 100.0, 0.0]
    assert segs[0]["diameter_mm"] == 14.0
    assert segs[0]["speed_mm_s"] > 0 and segs[0]["calibrated"]
    hyd = flow.hydraulic_report(program())
    assert hyd.flow_lph == 120
    assert abs(hyd.velocity_m_s - 0.4244) < 1e-4
    assert hyd.reynolds > 4000
    assert hyd.tube_drop_pa > 0


def test_flow_path_reverses_a_pipe_drawn_the_other_way():
    p = program()
    p["cooling"]["flow_path"] = ["b", "a"]
    shapes, comps = build(p)
    segs = flow.segments(p, comps)
    assert segs[0]["points"][0] == [1000.0, 100.0, 0.0]
    assert segs[0]["points"][-1] == [0.0, 100.0, 0.0]


def test_explicit_segments_win_and_keep_their_colour():
    p = program()
    p["flow"] = {"medium": "fuel", "segments": [
        {"points": [[0, 0, 0], [100, 0, 0]], "radius_mm": 8, "color": [1, 0.5, 0.1]}]}
    segs = flow.segments(p)
    assert len(segs) == 1 and segs[0]["medium"] == "fuel"
    assert segs[0]["color"] == [1.0, 0.5, 0.1]


def test_no_flow_rate_still_animates_but_is_not_calibrated():
    p = program()
    del p["cooling"]["flow_lph"]
    shapes, comps = build(p)
    segs = flow.segments(p, comps)
    assert segs[0]["speed_mm_s"] == 120.0 and not segs[0]["calibrated"]
    assert flow.hydraulic_report(p).flow_lph is None


def test_markers_follow_the_path_and_point_along_it():
    shapes, comps = build(program())
    marks = flow.markers(program(), comps, spacing_mm=200)
    assert len(marks) >= 5
    assert marks[0]["position"][1] == 100.0
    assert marks[0]["direction"] == [1.0, 0.0, 0.0]
    assert marks[-1]["position"][0] > marks[0]["position"][0]
    assert all(m["segment"] == "run" for m in marks)
