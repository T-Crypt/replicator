

def test_glass_presets_are_see_through_and_coated_presets_carry_the_coat():
    from replicator.core import materials
    rows = {r["id"]: r for r in materials.rows()}
    glass = [r for r in rows.values() if r["group"] == "Glass"]
    assert {"glass_clear", "glass_smoked", "glass_frosted"} <= {r["id"] for r in glass}
    assert all(r["opacity"] < 1.0 for r in glass)
    assert rows["paint_red"]["clearcoat"] == 1.0 and rows["carbon_cfrp_twill"]["clearcoat"] == 1.0
    assert rows["steel"]["clearcoat"] == 0.0 and rows["steel"]["opacity"] == 1.0


def test_clear_plastic_presets_get_their_own_density():
    from replicator.core import physics
    assert physics.density("polycarbonate_clear")[1] == 1200      # not CFRP's 1600 from the "carbon" in its name
    assert physics.density("acrylic_tinted_blue")[1] == 1180
    assert physics.density("glass_smoked")[1] == 2500
