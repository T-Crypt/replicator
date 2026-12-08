import zipfile

from replicator.core import slicer

SLICE_INFO = """<?xml version="1.0" encoding="UTF-8"?>
<config>
  <plate>
    <metadata key="index" value="1"/>
    <metadata key="prediction" value="7200"/>
    <metadata key="weight" value="42.5"/>
    <filament id="1" type="PLA" color="#FFFFFF" used_m="14.2" used_g="42.5"/>
  </plate>
  <plate>
    <metadata key="index" value="2"/>
    <metadata key="prediction" value="1800"/>
    <metadata key="weight" value="10"/>
  </plate>
</config>"""


def sliced(tmp_path, xml=SLICE_INFO):
    p = tmp_path / "job.sliced.3mf"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("3D/3dmodel.model", "<model/>")
        if xml is not None:
            z.writestr("Metadata/slice_info.config", xml)
    return p


def test_plates_time_and_grams_come_from_slice_info(tmp_path):
    plates = slicer.read_slice_info(sliced(tmp_path))
    assert [(p.index, p.seconds, p.grams) for p in plates] == [(1, 7200.0, 42.5), (2, 1800.0, 10.0)]
    assert plates[0].filaments == [{"id": "1", "type": "PLA", "used_m": 14.2, "used_g": 42.5}]
    res = slicer.SliceResult(plates, "x")
    assert res.seconds == 9000 and res.grams == 52.5


def test_a_plate_without_a_result_stays_unknown_not_zero(tmp_path):
    xml = SLICE_INFO.replace('<metadata key="weight" value="10"/>', "")
    res = slicer.SliceResult(slicer.read_slice_info(sliced(tmp_path, xml)), "x")
    assert res.plates[1].grams is None and res.grams is None
    assert slicer.cost(res.grams, 20.0) is None
    assert slicer.read_slice_info(sliced(tmp_path / "..", None)) == []


def test_cost_is_material_plus_machine_time():
    assert slicer.cost(52.5, 20.0) == 1.05
    assert slicer.cost(52.5, 20.0, seconds=9000, rate_per_hour=2.0) == 6.05


def test_the_command_follows_the_orca_wiki_example(tmp_path):
    cmd = slicer.command("orca-slicer", tmp_path / "m.3mf", tmp_path / "o.3mf",
                         settings=[tmp_path / "process.json", tmp_path / "printer.json"], filaments=[tmp_path / "pla.json"])
    assert cmd[:3] == ["orca-slicer", "--load-settings",
                       f"{tmp_path / 'process.json'};{tmp_path / 'printer.json'}"]
    assert cmd[3:5] == ["--load-filaments", f"{tmp_path / 'pla.json'}"]
    assert cmd[5:] == ["--arrange", "1", "--slice", "0", "--export-3mf", f"{tmp_path / 'o.3mf'}",
                       "--", f"{tmp_path / 'm.3mf'}"]
