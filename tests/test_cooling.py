import json
from pathlib import Path

import pytest

from replicator.core import assembly, cooling, critique
from replicator.core.evaluate import Evaluator

FIX = Path(__file__).parent.parent / "replicator" / "fixtures"


def loop_program(**cooling_over):
    p = {
        "version": 1,
        "name": "Test loop",
        "units": "mm",
        "materials": {"copper": {}, "brass": {}, "acrylic": {}},
        "components": [
            {"id": "radiator", "label": "360 mm Radiator", "role": "top exhaust"},
            {"id": "pump_res", "label": "Pump and Reservoir", "role": "D5"},
            {"id": "cpu_block", "label": "CPU Water Block", "role": "copper cold plate"},
            {"id": "gpu_block", "label": "GPU Water Block", "role": "full cover"},
        ],
        "ops": [
            {"id": "rad", "op": "box", "component": "radiator", "label": "Radiator core", "material": "copper",
             "params": {"size": [360, 30, 120], "translate": [0, 450, 0]}},
            {"id": "res", "op": "cylinder", "component": "pump_res", "label": "Reservoir", "material": "acrylic",
             "params": {"height": 120, "radius": 30, "translate": [0, 180, 150]}},
            {"id": "cpu", "op": "box", "component": "cpu_block", "label": "CPU block", "material": "copper",
             "params": {"size": [70, 30, 70], "translate": [0, 320, 0]}},
            {"id": "gpu", "op": "box", "component": "gpu_block", "label": "GPU block", "material": "copper",
             "params": {"size": [250, 30, 120], "translate": [0, 270, 0]}},
        ],
        "cooling": {
            "heat_sources_w": {"cpu": 235, "gpu": 470},
            "ambient_c": 22,
            "pump": {"model": "D5", "speed_pct": 100},
            "flow_lph": 120,
            "loop": "serial",
            "radiators": [{"slots": 9, "thickness_mm": 30, "fans": 9, "fan_pressure_mm_h2o": 2.34}],
            "tube": {"od_mm": 16, "id_mm": 12, "hard": True, "material": "acrylic"},
            "fittings": {"thread": "G1/4", "tube_od_mm": 16},
            "coolant": {"type": "premix", "inhibitor": True, "biocide": True, "glycol_pct": 0},
            "ports": {"fill": [0, 460, 0], "drain": [0, 160, 0], "pump_inlet": [30, 120, 150],
                      "reservoir_level": [30, 200, 150]},
            "wetted_metals": ["copper", "brass", "nickel"],
        },
    }
    if cooling_over:
        p["cooling"].update(cooling_over)
    return p


def build(p):
    shapes = Evaluator().step(p)
    return cooling.audit(p, shapes, assembly.components(p, shapes))


def kinds(rep):
    return {i.kind for i in rep.issues}


def test_a_loop_with_a_radiator_reservoir_or_block_is_detected():
    assert cooling.detect(loop_program())
    rocket = {"version": 1, "units": "mm", "ops": [
        {"id": "c", "op": "cylinder", "label": "Coolant Manifold", "params": {"height": 10, "radius": 5}},
        {"id": "p", "op": "box", "label": "Turbopump", "params": {"size": 5}}]}
    assert not cooling.detect(rocket)


def test_a_small_radiator_is_a_warning_not_a_hard_limit():
    p = loop_program(radiators=[{"slots": 3, "thickness_mm": 30, "fans": 3}])
    rep = build(p)
    assert rep.heat_load_w == pytest.approx(728.0)
    assert rep.radiator_capacity_w10 == pytest.approx(360.0)
    assert rep.required_delta_t_c == pytest.approx(20.2, abs=0.1)
    assert any(i.kind == "cooling_radiator" and i.severity == "warn" for i in rep.issues)
    assert "cooling_radiator" in kinds(rep)


def test_three_360_slots_pass_the_thermal_check():
    rep = build(loop_program())
    assert rep.heat_load_w == pytest.approx(728.0)
    assert rep.radiator_capacity_w10 == pytest.approx(1080.0)
    assert rep.required_delta_t_c == pytest.approx(6.7, abs=0.1)
    assert not any(i.kind == "cooling_radiator" for i in rep.issues)


def test_vendor_capacity_is_a_ceiling_not_a_target():
    p = loop_program(radiators=[{"slots": 3, "thickness_mm": 30, "fans": 3, "vendor_capacity_w": 1200}])
    rep = build(p)
    assert rep.radiator_capacity_w10 == pytest.approx(360.0)


def test_thick_core_needs_a_high_pressure_fan():
    p = loop_program(radiators=[{"slots": 9, "thickness_mm": 45, "fans": 9, "fan_pressure_mm_h2o": 1.2}])
    rep = build(p)
    assert any(i.kind == "cooling_fans" for i in rep.issues)


def test_mixed_aluminium_and_copper_is_a_fix():
    p = loop_program(wetted_metals=["aluminium", "copper"])
    rep = build(p)
    assert any(i.kind == "cooling_metal" and i.severity == "fix" for i in rep.issues)


def test_silver_with_nickel_is_a_fix():
    p = loop_program(wetted_metals=["silver", "nickel"])
    rep = build(p)
    assert any(i.kind == "cooling_metal" and i.severity == "fix" for i in rep.issues)


def test_distilled_water_without_inhibitor_is_a_fix():
    p = loop_program(coolant={"type": "distilled", "inhibitor": False, "biocide": False})
    rep = build(p)
    assert any(i.kind == "cooling_coolant" and i.severity == "fix" for i in rep.issues)


def test_flow_below_sixty_is_a_fix():
    p = loop_program(flow_lph=45)
    rep = build(p)
    assert any(i.kind == "cooling_flow" and i.severity == "fix" for i in rep.issues)


def test_parallel_loop_warns_about_the_measured_penalty():
    p = loop_program(loop="parallel")
    rep = build(p)
    assert any(i.kind == "cooling_flow" and "Parallel" in i.message for i in rep.issues)


def test_fitting_and_tube_size_mismatch_is_a_fix():
    p = loop_program()
    p["cooling"]["fittings"]["tube_od_mm"] = 13
    rep = build(p)
    assert any(i.kind == "cooling_fitting" and i.severity == "fix" for i in rep.issues)


def test_pump_inlet_at_reservoir_level_is_a_fix():
    p = loop_program()
    p["cooling"]["ports"]["pump_inlet"] = [30, 200, 150]
    p["cooling"]["ports"]["reservoir_level"] = [30, 200, 150]
    rep = build(p)
    assert any(i.kind == "cooling_air" and i.severity == "fix" for i in rep.issues)


def test_coolant_above_fifty_five_is_a_review_warning():
    p = loop_program(coolant_c=58)
    rep = build(p)
    assert any(i.kind == "cooling_temp" and i.severity == "warn" for i in rep.issues)


def test_coolant_above_sixty_is_a_fix():
    p = loop_program(coolant_c=61)
    rep = build(p)
    assert any(i.kind == "cooling_temp" and i.severity == "fix" for i in rep.issues)


def test_fill_below_the_high_point_warns():
    p = loop_program()
    p["cooling"]["ports"]["fill"] = [0, 300, 0]
    rep = build(p)
    assert any(i.kind == "cooling_air" and "fill" in i.message.lower() for i in rep.issues)


def test_a_missing_spec_on_a_water_loop_warns_but_does_not_block():
    p = loop_program()
    del p["cooling"]
    rep = build(p)
    assert rep.detected
    assert rep.issues and not rep.blocking()


def test_the_rocket_fixture_gets_no_cooling_findings():
    p = json.loads((FIX / "rocket_engine.json").read_text())
    shapes = Evaluator().step(p)
    issues = critique.critique(p, shapes, assembly.components(p, shapes))
    assert not [i for i in issues if i.kind.startswith("cooling_")]


def test_cooling_failure_reaches_the_critic_as_a_fix():
    p = loop_program(wetted_metals=["aluminium", "copper"])
    shapes = Evaluator().step(p)
    issues = critique.critique(p, shapes, assembly.components(p, shapes))
    assert any(i.kind == "cooling_metal" and i.severity == "fix" for i in issues)


def test_radiators_without_a_heat_load_warn():
    p = loop_program()
    del p["cooling"]["heat_sources_w"]
    rep = build(p)
    assert any(i.kind == "cooling_radiator" and "heat_sources_w" in i.message for i in rep.issues)


def test_the_report_is_plain_json():
    rep = build(loop_program())
    text = json.dumps(rep.as_dict())
    assert "cooling_radiator" in text or rep.detected


def test_ddc_41_uses_the_low_power_6_w_curve():
    p = loop_program(pump={"model": "EK DDC 4.1", "speed_pct": 100})
    pumps, key = cooling._pump(p["cooling"])
    assert key == "ddc41"
    assert pumps["head_m"] == pytest.approx(2.6)
    assert pumps["power_w"] == pytest.approx(6.0)
    rep = build(p)
    assert rep.metrics["pump_heat_w"] == pytest.approx(6.0)


def test_aluminium_with_nickel_is_a_fix():
    p = loop_program(wetted_metals=["aluminium", "nickel"])
    rep = build(p)
    assert any(i.kind == "cooling_metal" and i.severity == "fix" for i in rep.issues)


def test_flow_below_120_warns():
    p = loop_program(flow_lph=90)
    rep = build(p)
    assert any(i.kind == "cooling_flow" and i.severity == "warn" for i in rep.issues)


def test_high_test_pressure_warns():
    p = loop_program(pressure_test_bar=1.2)
    rep = build(p)
    assert any(i.kind == "cooling_tube" and "test pressure" in i.message for i in rep.issues)


def test_every_finding_source_key_is_in_the_source_table():
    p = loop_program(radiators=[{"slots": 3, "thickness_mm": 45, "fans": 3, "fan_pressure_mm_h2o": 1.0}],
                     wetted_metals=["aluminium", "copper", "nickel", "silver"], flow_lph=45,
                     loop="parallel", pressure_test_bar=1.2)
    rep = build(p)
    used = {i.source for i in rep.issues if i.source}
    assert used
    assert used <= set(cooling.SOURCES)
