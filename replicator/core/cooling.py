"""PC water-loop audit: cited, conservative checks for custom liquid-cooling builds.

The model writes the geometry; this module checks the hydraulic and thermal plan against values taken from vendor
manuals and independent tests. Every number carries a source key in `SOURCES`; the CLI prints them. The audit is
additive: a program with no water-loop parts and no `cooling` object produces no findings, so other builds are
unchanged.

A `cooling` object goes at the top level of the BuildProgram (or under `blueprint.cooling`):

    "cooling": {
      "heat_sources_w": {"cpu": 235, "gpu": 470},
      "ambient_c": 22,
      "target_delta_t_c": 10,
      "pump": {"model": "D5", "speed_pct": 100},
      "flow_lph": 120,
      "loop": "serial",
      "radiators": [{"slots": 3, "thickness_mm": 30, "fans": 3, "fan_pressure_mm_h2o": 2.34}],
      "tube": {"od_mm": 16, "id_mm": 12, "hard": true, "material": "acrylic"},
      "fittings": {"thread": "G1/4", "tube_od_mm": 16},
      "coolant": {"type": "premix", "inhibitor": true, "biocide": true, "glycol_pct": 0},
      "ports": {"fill": [0, 480, 0], "drain": [0, 20, 0], "pump_inlet": [30, 120, 150],
                "reservoir_level": [30, 220, 150]},
      "wetted_metals": ["copper", "brass", "nickel"]
    }

Only the fields needed for a check are read. Missing values produce a warning, never a made-up number.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from . import flow as flowlib

WATER_CP_J_KG_K = 4180.0
WATER_DENSITY_KG_M3 = 1000.0
RADIATOR_W_PER_SLOT_10K = 120.0      # conservative floor for a 120 mm slot at 10 K water-to-air
RADIATOR_W_PER_SLOT_10K_THICK = 160.0  # 45 mm class, only with a high-pressure fan
FLOW_MIN_LPH = 60.0                  # GPU temperature climbs sharply below this (Igor's Lab)
FLOW_TARGET_LPH = 120.0              # measured CPU gain flattens around 120-135 L/h; 120 is the safer target
COOLANT_WARN_C = 50.0                # quiet target from the cited sources
COOLANT_REVIEW_C = 55.0              # 5 K margin below the hard limit; a review line, not a measured limit
COOLANT_MAX_C = 60.0                 # Alphacool radiator and block working limit
MAX_TEST_PRESSURE_BAR = 0.8          # Alphacool copper radiator and Core 1 block static test limit
DELTA_WARN_C = 10.0                  # quiet design target from the measured radiator point
DELTA_REVIEW_C = 15.0                # design review line; no cited hard limit
BEND_REVIEW_MM = 38.0                # largest common bending jig; review, do not reject
G14_THREADS = ("g1/4", "g 1/4", "g1/4 bspp", "bspp", "iso 228")
PUMP_DEFAULTS = {
    "d5": {"head_m": 3.7, "max_flow_lph": 1500.0, "power_w": 23.0, "source": "xylem_d5"},
    "ddc": {"head_m": 4.34, "max_flow_lph": 517.0, "power_w": 20.0, "source": "alphacool_ddc"},
    # EK's current DDC 4.1 is a low-power 6 W variant; do not give it the 20 W DDC head curve.
    "ddc41": {"head_m": 2.6, "max_flow_lph": 500.0, "power_w": 6.0, "source": "ek_ddc41"},
}
LOOP_WORDS = ("radiator", "reservoir", "water block", "cpu block", "gpu block", "distro plate", "coolant loop",
              "hard line", "hardline", "soft tube", "water cooling", "liquid cooling")
PC_WORDS = ("pc", "computer", "case", "chassis", "motherboard", "gaming", "atx", "itx", "gpu", "cpu")
WETTED_WORDS = ("radiator", "coolant", "water block", "cold plate", "channel", "reservoir", "fitting", "tube",
                "hard line", "hardline", "soft tube", "distro", "pump")
DRY_WORDS = ("backplate", "pcb", "fan", "frame", "bracket", "top", "cap", "shroud", "case", "panel", "glass",
             "motherboard", "memory", "psu")


@dataclass(frozen=True)
class Source:
    key: str
    title: str
    publisher: str
    url: str
    kind: str
    accessed: str = "2026-12-07"

    def line(self) -> str:
        return f"[{self.key}] {self.publisher}: {self.title}. {self.url} ({self.kind}, accessed {self.accessed})"


SOURCES: dict[str, Source] = {s.key: s for s in (
    Source("xylem_d5", "D5 Series BR-19A datasheet", "Xylem", "https://documentlibrary.xylemappliedwater.com/wp-content/blogs.dir/22/files/2012/07/BR-19A.pdf", "vendor-spec"),
    Source("ek_d5", "EK-Loop D5 G3 PWM pump specifications", "Titan Rig", "https://www.titanrig.com/ekwb-ek-loop-d5-g3-pwm-pump.html", "vendor-spec"),
    Source("watercool_d5", "HEATKILLER D5 PWM manual", "Watercool", "https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf", "vendor-spec"),
    Source("alphacool_ddc", "Alphacool DDC 3.2 TP PWM datasheet", "Alphacool", "https://www.alphacool.com/download/ENG_Alphacool_DDC_32_TP_PWM_datasheet.pdf", "vendor-spec"),
    Source("ek_ddc41", "EK-Loop DDC 4.1 PWM motor specifications", "Titan Rig", "https://www.titanrig.com/ekwb-ek-loop-ddc-41-pwm-motor.html", "vendor-spec"),
    Source("igor_flow", "Volume flow, pressure loss and cooling performance of a GPU waterblock", "Igor's Lab", "https://www.igorslab.de/en/related-of-volume-current-pressure-loss-and-cooling-power-on-example-of-a-gpu-waterblocks-practice-knowledge/3/", "independent-test"),
    Source("titan_serial", "Serial vs parallel flow", "Titan Rig", "https://www.titanrig.com/blog/post/pc-guides-serial-vs-parallel-flow", "independent-test"),
    Source("titan_fill", "How to fill and bleed your water loop", "Titan Rig", "https://www.titanrig.com/blog/post/how-to-fill-and-bleed-your-water-loop", "engineering-textbook"),
    Source("titan_mistakes", "Five mistakes new water coolers make", "Titan Rig", "https://www.titanrig.com/blog/post/five-mistakes-new-water-coolers-make", "engineering-textbook"),
    Source("overclockers_rad", "Radiator heat dissipation testing", "Overclockers", "https://www.overclockers.com/radiator-heat-dissipation-testing/", "independent-test"),
    Source("xtremerigs_rad", "360 mm radiator round-up", "XtremeRigs", "https://www.xtremerigs.net/2015/02/11/radiator-round-2015/", "independent-test"),
    Source("techpowerup_blocks", "CPU and GPU block flow restriction tests", "TechPowerUp", "https://www.techpowerup.com/review/thermal-grizzly-deltamate-cpu-block-mpii/5.html", "independent-test"),
    Source("engineersedge", "ISO 228 external pipe thread dimensions", "Engineers Edge", "https://www.engineersedge.com/hardware/iso-external-pipe-thrds.htm", "standard"),
    Source("engineeringtoolbox", "ISO 228 pipe thread table", "Engineering Toolbox", "https://www.engineeringtoolbox.com/iso-228-pipe-threads-d_2037.html", "standard"),
    Source("aqua_flow", "Aqua Computer High-Flow meter laboratory test", "Igor's Lab", "https://www.igorslab.de/en/aqua-computer-flow-knife-high-flow-in-laboratory-test-what-can-a-flow-meter-for-40-euro/", "independent-test"),
    Source("hardwarelabs_gts", "Nemesis 120GTS specifications", "Hardware Labs", "https://hardwarelabs.com/nemesis-120gts/", "vendor-spec"),
    Source("hardwarelabs_gtr", "Nemesis GTR 120 specifications", "Hardware Labs", "https://hardwarelabs.com/nemesis-gtr-120/", "vendor-spec"),
    Source("alphacool_temp", "NexXxoS HPE-30 120 mm technical data", "Alphacool", "https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator", "vendor-spec"),
    Source("alphacool_core", "Core 1 CPU block technical data", "Alphacool", "https://shop.alphacool.com/shop/cpu-wasserkuehlung/intel/13443-alphacool-core-1-black", "vendor-spec"),
    Source("noctua_a12", "NF-A12x25 PWM specifications", "Noctua", "https://noctua.at/en/nf-a12x25-pwm/specification", "vendor-spec"),
    Source("koolance_metal", "QD3 G1/4 product page, liquid coolants", "Koolance", "https://koolance.com/quick-disconnect-no-spill-coupling-female-threaded-g-1-4-qd3-ftg4", "vendor-spec"),
    Source("bsp", "British Standard Pipe thread table", "Wikipedia", "https://en.wikipedia.org/wiki/British_Standard_Pipe", "standard"),
    Source("tom_gpu", "GeForce RTX 4090 review, power", "Tom's Hardware", "https://www.tomshardware.com/reviews/nvidia-geforce-rtx-4090-review/8", "independent-test"),
    Source("tom_cpu", "Ryzen 9 9950X review, power", "Tom's Hardware", "https://www.tomshardware.com/pc-components/cpus/amd-ryzen-9-9950x-cpu-review/4", "independent-test"),
    Source("watercool_manual", "HEATKILLER D5 PWM manual, coolant", "Watercool", "https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf", "vendor-spec"),
    Source("titan_tube", "EK-Loop acrylic hard tube 12 mm OD", "Titan Rig", "https://www.titanrig.com/ekwb-ek-loop-acrylic-hard-tube-12mm-od-500mm-clear-2-pack.html", "vendor-spec"),
    Source("titan_fitting", "EK-Quantum Torque HDC-12 compression fitting", "Titan Rig", "https://www.titanrig.com/ekwb-ek-quantum-torque-hdc-12-compression-fitting-for-ekwb-rigid-tubing-12mm-od.html", "vendor-spec"),
    Source("titan_bend", "Hardline tubing: bending, cutting and installation", "Titan Rig", "https://www.titanrig.com/blog/post/pc-guides-hardline-tubing-bending-cutting-and-installation", "engineering-textbook"),
)}


@dataclass
class Finding:
    kind: str
    severity: str                 # "fix" or "warn"
    subject: str
    message: str
    source: str = ""

    def as_dict(self) -> dict:
        return {"kind": self.kind, "severity": self.severity, "subject": self.subject,
                "message": self.message, "source": self.source}


@dataclass
class Report:
    detected: bool = False
    spec: dict = field(default_factory=dict)
    heat_load_w: float | None = None
    radiator_capacity_w10: float | None = None
    required_delta_t_c: float | None = None
    predicted_coolant_c: float | None = None
    issues: list[Finding] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {"detected": self.detected, "heat_load_w": self.heat_load_w,
                "radiator_capacity_w10": self.radiator_capacity_w10,
                "required_delta_t_c": self.required_delta_t_c,
                "predicted_coolant_c": self.predicted_coolant_c,
                "issues": [i.as_dict() for i in self.issues], "notes": self.notes, "metrics": self.metrics}

    def blocking(self) -> list[Finding]:
        return [i for i in self.issues if i.severity == "fix"]


def _num(v) -> float | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return float(v)


def _sum_power(v) -> float | None:
    if isinstance(v, dict):
        vals = [_num(x) for x in v.values()]
    elif isinstance(v, list):
        vals = [_num(x.get("power_w") if isinstance(x, dict) else x) for x in v]
    else:
        return _num(v)
    known = [x for x in vals if x is not None and x >= 0]
    return round(sum(known), 1) if known else None


def _words(program: dict) -> str:
    bits = []
    for c in program.get("components") or []:
        if isinstance(c, dict):
            bits += [str(c.get("id", "")), str(c.get("label", "")), str(c.get("role", ""))]
    for o in program.get("ops") or []:
        if isinstance(o, dict):
            bits += [str(o.get("id", "")), str(o.get("label", "")), str(o.get("material", ""))]
    return " ".join(bits).lower()


def detect(program: dict) -> bool:
    """A PC water loop has a radiator, reservoir, water block or distro plate, not just the word coolant."""
    text = _words(program)
    return any(w in text for w in LOOP_WORDS)


def _spec(program: dict) -> dict:
    c = program.get("cooling")
    if isinstance(c, dict):
        return c
    b = program.get("blueprint")
    if isinstance(b, dict) and isinstance(b.get("cooling"), dict):
        return b["cooling"]
    return {}


def _pump(spec: dict) -> tuple[dict | None, str]:
    p = spec.get("pump")
    if isinstance(p, str):
        p = {"model": p}
    if not isinstance(p, dict):
        return None, ""
    name = str(p.get("model") or p.get("type") or "").lower()
    key = "d5" if "d5" in name else "ddc41" if "4.1" in name else "ddc" if "ddc" in name else ""
    base = dict(PUMP_DEFAULTS[key]) if key else {}
    merged = {**base, **{k: v for k, v in p.items() if v is not None}}
    merged["_key"] = key
    return merged, key


def _radiators(spec: dict) -> list[dict]:
    raw = spec.get("radiators")
    if isinstance(raw, dict):
        raw = [raw]
    if not isinstance(raw, list):
        return []
    out = []
    for r in raw:
        if not isinstance(r, dict):
            continue
        slots = _num(r.get("slots") or r.get("fans") or r.get("count"))
        if slots is None:
            size = r.get("size_mm")
            if isinstance(size, list) and size and _num(size[0]):
                slots = max(1.0, round(float(size[0]) / 120.0))
        if slots is None:
            slots = 1.0
        out.append({**r, "slots": max(1.0, round(slots))})
    return out


def _capacity_w10(radiators: list[dict]) -> float | None:
    if not radiators:
        return None
    total = 0.0
    for r in radiators:
        slots = float(r["slots"])
        thick = _num(r.get("thickness_mm")) or 0.0
        pressure = _num(r.get("fan_pressure_mm_h2o"))
        per_slot = (RADIATOR_W_PER_SLOT_10K_THICK
                    if thick >= 45 and pressure is not None and pressure >= 2.0
                    else RADIATOR_W_PER_SLOT_10K)
        cap = slots * per_slot
        vendor = _num(r.get("vendor_capacity_w"))
        if vendor and vendor > 0:
            cap = min(cap, 0.6 * vendor)
        total += cap
    return round(total, 1)


def _component_bounds(program: dict, shapes, comps) -> list[tuple[str, float, float]]:
    if comps:
        return [(c.id, float(c.lo[1]), float(c.hi[1])) for c in comps
                if any(w in (c.label + " " + c.role).lower() for w in LOOP_WORDS + ("pump", "coolant", "block"))]
    return []


def _materials(program: dict) -> list[str]:
    """Materials that contact coolant: the radiator, blocks, fittings and tube. A case panel or GPU backplate is
    not wetted, so an aluminium case does not make a copper loop a galvanic cell."""
    mats = []
    for o in program.get("ops") or []:
        if not isinstance(o, dict) or not o.get("material"):
            continue
        text = " ".join(str(o.get(k, "")) for k in ("id", "label", "component")).lower()
        if any(d in text for d in DRY_WORDS) and not any(w in text for w in ("water block", "cold plate", "coolant")):
            continue
        if any(w in text for w in WETTED_WORDS):
            mats.append(str(o["material"]).lower())
    if not mats:
        for k, v in (program.get("materials") or {}).items():
            if isinstance(v, dict) and any(x in str(k).lower() for x in ("copper", "brass", "alumin", "nickel", "silver", "chrome")):
                mats.append(str(k).lower())
    return mats


def _metal_groups(spec: dict, program: dict) -> set[str]:
    raw = spec.get("wetted_metals")
    if isinstance(raw, list) and raw:
        keys = [str(x).lower() for x in raw]
    else:
        keys = _materials(program)
    out: set[str] = set()
    for k in keys:
        if "alumin" in k:
            out.add("aluminium")
        if "silver" in k:
            out.add("silver")
        if "nickel" in k:
            out.add("nickel")
        if "copper" in k or "brass" in k or "bronze" in k:
            if "nickel" in k or "plated" in k or "chrome" in k:
                out.add("nickel")
            else:
                out.add("copper")
    return out


def _coolant(spec: dict) -> dict:
    c = spec.get("coolant")
    if isinstance(c, str):
        return {"type": c}
    return c if isinstance(c, dict) else {}


def audit(program: dict, shapes=None, comps=None) -> Report:
    spec = _spec(program)
    detected = detect(program)
    rep = Report(detected=detected or bool(spec), spec=spec)
    if not detected and not spec:
        return rep

    # Heat load: measured component power plus pump heat. Never infer from TDP.
    pumps, pump_key = _pump(spec)
    heat = _sum_power(spec.get("heat_sources_w"))
    if heat is None:
        heat = _sum_power(spec.get("heat_load_w"))
    add = _num(spec.get("other_w")) or 0.0
    pump_heat = 0.0
    if pumps:
        pump_heat = _num(pumps.get("heat_w")) or _num(pumps.get("power_w")) or PUMP_DEFAULTS.get(pump_key, {}).get("power_w", 0.0)
        speed = _num(pumps.get("speed_pct"))
        if speed is not None:
            pump_heat *= max(0.0, min(100.0, speed)) / 100.0
    total_heat = round(heat + add + pump_heat, 1) if heat is not None else None
    rep.heat_load_w = total_heat
    rep.metrics.update({"pump_heat_w": round(pump_heat, 1)})

    radiators = _radiators(spec)
    cap = _capacity_w10(radiators)
    rep.radiator_capacity_w10 = cap
    delta_target = _num(spec.get("target_delta_t_c"))
    ambient = _num(spec.get("ambient_c"))
    coolant_c = _num(spec.get("coolant_c"))

    required = None
    if total_heat is not None and cap:
        required = round(10.0 * total_heat / cap, 1)
        rep.required_delta_t_c = required
    if ambient is not None and required is not None:
        rep.predicted_coolant_c = round(ambient + required, 1)

    # Radiator sizing.
    if total_heat is not None:
        if not radiators:
            rep.issues.append(Finding("cooling_radiator", "fix", "",
                                      f"The loop has a {total_heat:g} W heat load but no radiator in the cooling spec. "
                                      "Add the radiator's slot count.", "overclockers_rad"))
        elif required is not None and required > DELTA_REVIEW_C:
            need = int(-(-total_heat // RADIATOR_W_PER_SLOT_10K))
            rep.issues.append(Finding("cooling_radiator", "warn", "",
                                      f"{total_heat:g} W through {cap:g} W of radiator (at 10 K) needs a "
                                      f"{required:g} K water-to-air rise, above the {DELTA_REVIEW_C:g} K review line. "
                                      f"Add area: {need} 120 mm slots at 120 W each is the conservative floor. "
                                      "No source sets a hard limit here; check the predicted coolant temperature.",
                                      "overclockers_rad"))
        elif required is not None and required > DELTA_WARN_C:
            rep.issues.append(Finding("cooling_radiator", "warn", "",
                                      f"{total_heat:g} W through {cap:g} W of radiator needs about a "
                                      f"{required:g} K water-to-air rise. Quiet builds target {DELTA_WARN_C:g} K; "
                                      "add a slot or use faster fans.", "overclockers_rad"))
    for r in radiators:
        slots = int(r["slots"])
        fans = _num(r.get("fans"))
        if fans is not None and fans < slots:
            rep.issues.append(Finding("cooling_fans", "warn", "",
                                      f"A {slots}-slot radiator lists {int(fans)} fans. One fan per 120 mm slot is "
                                      "the minimum for the rated capacity.", "overclockers_rad"))
        thick = _num(r.get("thickness_mm")) or 0.0
        pressure = _num(r.get("fan_pressure_mm_h2o"))
        if thick >= 45 and pressure is not None and pressure < 2.0:
            rep.issues.append(Finding("cooling_fans", "warn", "",
                                      f"A {thick:g} mm radiator with a {pressure:g} mm H2O fan will not reach the "
                                      "thick-core capacity. Use a fan rated at least 2.0 mm H2O or a thinner core.",
                                      "noctua_a12"))
    if total_heat is None and radiators:
        rep.issues.append(Finding("cooling_radiator", "warn", "",
                                  "Radiators are present but heat_sources_w is missing, so thermal sizing cannot be "
                                  "checked. Add the sustained CPU and GPU package power.", "overclockers_rad"))
    elif not radiators and total_heat is None:
        rep.issues.append(Finding("cooling_radiator", "warn", "",
                                  "No radiator and no heat load in the cooling spec, so the thermal plan cannot be "
                                  "checked.", "overclockers_rad"))

    # Coolant temperature.
    if coolant_c is not None:
        if coolant_c > COOLANT_MAX_C:
            rep.issues.append(Finding("cooling_temp", "fix", "",
                                      f"Coolant at {coolant_c:g} C exceeds the {COOLANT_MAX_C:g} C working limit of "
                                      "common radiators and blocks.", "alphacool_temp"))
        elif coolant_c > COOLANT_REVIEW_C:
            rep.issues.append(Finding("cooling_temp", "warn", "",
                                      f"Coolant at {coolant_c:g} C is above the {COOLANT_REVIEW_C:g} C review line, "
                                      f"5 K below the {COOLANT_MAX_C:g} C hard limit.", "alphacool_temp"))
        elif coolant_c > COOLANT_WARN_C:
            rep.issues.append(Finding("cooling_temp", "warn", "",
                                      f"Coolant at {coolant_c:g} C is above the {COOLANT_WARN_C:g} C quiet target; "
                                      "keep 10 K below the 60 C limit.", "alphacool_temp"))
    if rep.predicted_coolant_c is not None:
        if rep.predicted_coolant_c > COOLANT_MAX_C:
            rep.issues.append(Finding("cooling_temp", "fix", "",
                                      f"At {ambient:g} C ambient the predicted coolant is {rep.predicted_coolant_c:g} C, "
                                      f"above the {COOLANT_MAX_C:g} C hard limit.", "alphacool_temp"))
        elif rep.predicted_coolant_c > COOLANT_WARN_C:
            rep.issues.append(Finding("cooling_temp", "warn", "",
                                      f"At {ambient:g} C ambient the predicted coolant is {rep.predicted_coolant_c:g} C; "
                                      f"keep it below {COOLANT_WARN_C:g} C for margin.", "alphacool_temp"))
    if delta_target is not None and delta_target > DELTA_REVIEW_C:
        rep.issues.append(Finding("cooling_temp", "warn", "",
                                  f"A target of {delta_target:g} K water-to-air is above the {DELTA_REVIEW_C:g} K "
                                  "review line; add radiator area or lower the heat load.", "overclockers_rad"))

    # Pump and flow.
    if not pumps:
        rep.issues.append(Finding("cooling_pump", "warn", "",
                                  "No pump model in the cooling spec, so head and flow cannot be checked. A D5 or "
                                  "DDC with a reservoir feeding its inlet is the usual choice.", "xylem_d5"))
    else:
        head = _num(pumps.get("head_m")) or PUMP_DEFAULTS.get(pump_key, {}).get("head_m")
        drop = _num(pumps.get("estimated_drop_m")) or _num(spec.get("estimated_drop_m"))
        if head and drop:
            if drop > head:
                rep.issues.append(Finding("cooling_pump", "fix", "",
                                          f"The estimated loop drop ({drop:g} m) exceeds the pump's shut-off head "
                                          f"({head:g} m). Flow stops.", "watercool_d5"))
            elif drop > 0.5 * head:
                rep.issues.append(Finding("cooling_pump", "warn", "",
                                          f"The estimated loop drop ({drop:g} m) is over half the pump's head "
                                          f"({head:g} m). Leave margin for a dirty block or a cold start.", "watercool_d5"))
        lift = _num(pumps.get("lift_m"))
        if head and lift and lift > 0.8 * head:
            rep.issues.append(Finding("cooling_pump", "warn", "",
                                      f"The pump must lift {lift:g} m against a {head:g} m shut-off head; a "
                                      "centrifugal pump loses most of its flow near that limit.", "xylem_d5"))

    flow = _num(spec.get("flow_lph"))
    if flow is None and _num(spec.get("flow_gpm")) is not None:
        flow = round(float(spec["flow_gpm"]) * 227.1, 1)
    if flow is not None:
        if flow < FLOW_MIN_LPH:
            rep.issues.append(Finding("cooling_flow", "fix", "",
                                      f"{flow:g} L/h is below the {FLOW_MIN_LPH:g} L/h floor; GPU temperature climbs "
                                      "sharply below it. Raise pump speed or reduce restriction.", "igor_flow"))
        elif flow < FLOW_TARGET_LPH:
            rep.issues.append(Finding("cooling_flow", "warn", "",
                                      f"{flow:g} L/h is below the {FLOW_TARGET_LPH:g} L/h target. The measured CPU "
                                      "gain flattens around 120-135 L/h; 120 L/h is the safer design point.",
                                      "igor_flow"))
        rep.metrics["flow_lph"] = flow
    else:
        rep.issues.append(Finding("cooling_flow", "warn", "",
                                  "Flow is not specified. Measure it or use the pump curve; the target is 120-150 L/h "
                                  "and 60 L/h is the floor.", "igor_flow"))
    if spec.get("loop") == "parallel":
        rep.issues.append(Finding("cooling_flow", "warn", "",
                                  "Parallel CPU/GPU runs measured about 3 K hotter on the CPU and 2 K hotter on the "
                                  "GPU than serial. Use it for looks, not for lower temperatures.", "titan_serial"))
    if _num(spec.get("flow_meter_lph")) is not None and float(spec["flow_meter_lph"]) < 54:
        rep.issues.append(Finding("cooling_flow", "warn", "",
                                  "At 30 L/h the cited meter read about 16 percent low; below 54 L/h treat the "
                                  "reading as indicative, not a calibration point.", "igor_flow"))
    if flow is not None and flow > 150:
        rep.notes.append(f"{flow:g} L/h is above 150 L/h; the cited CPU tests show little gain above about 135 L/h.")

    # Reservoir, ports and air.
    ports = spec.get("ports") if isinstance(spec.get("ports"), dict) else {}
    fill, drain = ports.get("fill"), ports.get("drain")
    bounds = _component_bounds(program, shapes, comps)
    if bounds and isinstance(fill, list) and len(fill) == 3 and _num(fill[1]) is not None:
        top = max(hi for _, _, hi in bounds)
        if float(fill[1]) < top - 20:
            rep.issues.append(Finding("cooling_air", "warn", "",
                                      f"The fill port at y {float(fill[1]):.0f} is below the highest wetted part at "
                                      f"y {top:.0f}. Air will trap above it; move the fill to the high point.",
                                      "titan_fill"))
    if bounds and isinstance(drain, list) and len(drain) == 3 and _num(drain[1]) is not None:
        low = min(lo for _, lo, _ in bounds)
        if float(drain[1]) > low + 20:
            rep.issues.append(Finding("cooling_air", "warn", "",
                                      f"The drain port at y {float(drain[1]):.0f} is above the lowest wetted part at "
                                      f"y {low:.0f}; coolant will sit in the sump.", "titan_mistakes"))
    inlet, level = ports.get("pump_inlet"), ports.get("reservoir_level")
    if isinstance(inlet, list) and isinstance(level, list) and len(inlet) == 3 and len(level) == 3:
        if _num(inlet[1]) is not None and _num(level[1]) is not None and float(inlet[1]) > float(level[1]) - 10:
            rep.issues.append(Finding("cooling_air", "fix", "",
                                      "The pump inlet is at or above the reservoir level. A centrifugal pump that "
                                      "lifts from the reservoir can draw air; keep the reservoir feeding the inlet.",
                                      "watercool_d5"))
    if not ports:
        rep.issues.append(Finding("cooling_air", "warn", "",
                                  "No fill, drain, pump-inlet or reservoir-level coordinates in the cooling spec. "
                                  "The highest point needs the fill/bleed and the lowest needs the drain.",
                                  "titan_fill"))

    # Coolant chemistry.
    coolant = _coolant(spec)
    ctype = str(coolant.get("type") or "").lower()
    inhibitor = coolant.get("inhibitor")
    biocide = coolant.get("biocide")
    glycol = _num(coolant.get("glycol_pct")) or 0.0
    if not coolant:
        rep.issues.append(Finding("cooling_coolant", "warn", "",
                                  "No coolant in the cooling spec. Use an inhibited, biocide-containing premix, or "
                                  "distilled water plus inhibitor.", "watercool_manual"))
    else:
        if ctype in ("distilled", "deionized", "water", "tap") and inhibitor is not True:
            rep.issues.append(Finding("cooling_coolant", "fix", "",
                                      "Distilled or tap water without a corrosion inhibitor will corrode mixed metals. "
                                      "Use an inhibited premix or add the vendor's inhibitor.", "watercool_manual"))
        if ctype == "premix" and (inhibitor is False or biocide is False):
            rep.issues.append(Finding("cooling_coolant", "warn", "",
                                      "The coolant says premix but marks its inhibitor or biocide as absent; check the "
                                      "bottle's label.", "watercool_manual"))
        if ctype not in ("premix", "distilled", "deionized", "water", "glycol") and not ctype:
            rep.issues.append(Finding("cooling_coolant", "warn", "",
                                      "Coolant type is not specified. Name the product or say premix.",
                                      "watercool_manual"))
        if glycol > 20:
            rep.issues.append(Finding("cooling_coolant", "warn", "",
                                      f"{glycol:g}% glycol is above the 20% point where Xylem asks for a pump "
                                      "performance check.", "xylem_d5"))
        if coolant.get("opaque") or coolant.get("pastel"):
            rep.issues.append(Finding("cooling_coolant", "warn", "",
                                      "Opaque or pastel coolant carries suspended particles. The cited manual warns "
                                      "they can clog the pump; it gives no clog rate.", "watercool_manual"))

    # Metals.
    metals = _metal_groups(spec, program)
    if "aluminium" in metals and "copper" in metals:
        rep.issues.append(Finding("cooling_metal", "fix", "",
                                  "Aluminium and bare copper or brass in one loop form a galvanic cell. Use an "
                                  "all-copper/brass loop or a corrosion-inhibited premix rated for both.",
                                  "koolance_metal"))
    if "aluminium" in metals and "nickel" in metals:
        rep.issues.append(Finding("cooling_metal", "fix", "",
                                  "Aluminium against nickel-plated copper or brass is still a galvanic pair. Use an "
                                  "all-copper/brass/nickel loop or a premix explicitly rated for aluminium.",
                                  "koolance_metal"))
    if "silver" in metals and "nickel" in metals:
        rep.issues.append(Finding("cooling_metal", "fix", "",
                                  "Silver and nickel in the same loop are not compatible; do not use a silver coil "
                                  "with nickel-plated blocks.", "koolance_metal"))
    if not metals:
        rep.issues.append(Finding("cooling_metal", "warn", "",
                                  "Wetted metals are not named, so compatibility cannot be checked. List the radiator, "
                                  "block, fitting and pump-top materials.", "koolance_metal"))

    # Tube and fittings.
    tube = spec.get("tube") if isinstance(spec.get("tube"), dict) else {}
    od, id_ = _num(tube.get("od_mm")), _num(tube.get("id_mm"))
    if od and id_:
        wall = (od - id_) / 2.0
        hard = bool(tube.get("hard", True))
        need = 1.0 if hard else 1.5
        if wall <= 0:
            rep.issues.append(Finding("cooling_tube", "fix", "",
                                      f"Tube OD {od:g} mm is not larger than ID {id_:g} mm.", "ek_d5"))
        elif wall < need - 1e-9:
            rep.issues.append(Finding("cooling_tube", "warn", "",
                                      f"A {od:g}/{id_:g} mm tube has a {wall:g} mm wall; the cited "
                                      f"{'hard' if hard else 'soft'} tube is {need:g} mm. Thin walls kink and "
                                      "collapse more easily.", "titan_tube"))
    fittings = spec.get("fittings") if isinstance(spec.get("fittings"), dict) else {}
    thread = str(fittings.get("thread") or "").strip().lower()
    if thread and thread not in G14_THREADS:
        rep.issues.append(Finding("cooling_fitting", "warn", "",
                                  f"Fitting thread {thread!r} is not G1/4 BSPP, the PC water-cooling standard.",
                                  "bsp"))
    fit_od = _num(fittings.get("tube_od_mm"))
    if od and fit_od and abs(od - fit_od) > 0.1:
        rep.issues.append(Finding("cooling_fitting", "fix", "",
                                  f"The fitting is sized for {fit_od:g} mm OD tube but the loop uses {od:g} mm. "
                                  "The compression collar will not seal.", "titan_fitting"))
    pressure_test = _num(spec.get("pressure_test_bar"))
    if pressure_test is not None and pressure_test > MAX_TEST_PRESSURE_BAR:
        rep.issues.append(Finding("cooling_tube", "warn", "",
                                  f"A {pressure_test:g} bar test pressure is above the {MAX_TEST_PRESSURE_BAR:g} bar "
                                  "static limit of the cited Alphacool copper radiator and Core 1 block.",
                                  "alphacool_temp"))
    engagement = _num(fittings.get("thread_engagement_mm"))
    if engagement is not None and engagement > 5.0:
        rep.issues.append(Finding("cooling_fitting", "warn", "",
                                  f"{engagement:g} mm of G1/4 thread engagement is above the 5 mm depth of the cited "
                                  "Alphacool HPE port; a long fitting can reach the tube.", "alphacool_temp"))
    bend = _num(tube.get("bend_radius_mm"))
    if bend is not None and bend < BEND_REVIEW_MM:
        rep.issues.append(Finding("cooling_tube", "warn", "",
                                  f"A {bend:g} mm bend radius is below the {BEND_REVIEW_MM:g} mm largest common "
                                  "bending jig. Check for kinks; no manufacturer minimum was found to enforce.",
                                  "titan_bend"))

    # Loop volume is reported, not judged: it changes warm-up time, not steady state.
    volume = _num(spec.get("loop_volume_l"))
    if volume and total_heat:
        rate = total_heat / (volume * WATER_CP_J_KG_K)
        rep.metrics["warm_up_k_per_min"] = round(rate * 60.0, 2)
        rep.notes.append(f"{volume:g} L loop warms at about {rate * 60.0:.1f} K/min at {total_heat:g} W with no "
                         "radiator loss; loop volume does not change the steady-state temperature.")

    # 1D hydraulics from the actual pipe runs. Tube friction is measured; component losses are only added when the
    # program supplies them, so this never hides a made-up block or radiator loss.
    hyd = flowlib.hydraulic_report(program, spec)
    if hyd.legs:
        rep.metrics["velocity_m_s"] = round(hyd.velocity_m_s or 0.0, 3)
        rep.metrics["reynolds"] = round(hyd.reynolds or 0.0)
        rep.metrics["tube_dp_pa"] = round(hyd.tube_drop_pa, 1)
        if hyd.required_head_m is not None:
            rep.metrics["head_required_m"] = round(hyd.required_head_m, 4)
        if hyd.pump_head_m and hyd.required_head_m is not None:
            if hyd.required_head_m > hyd.pump_head_m:
                rep.issues.append(Finding("cooling_pump", "fix", "",
                                          f"The measured tube friction alone needs {hyd.required_head_m:g} m of head; "
                                          f"the pump's shut-off head is {hyd.pump_head_m:g} m. Flow would stop before "
                                          "the blocks add their loss.", "watercool_d5"))
            elif hyd.required_head_m > 0.5 * hyd.pump_head_m:
                rep.issues.append(Finding("cooling_pump", "warn", "",
                                          f"Tube friction needs {hyd.required_head_m:g} m of the pump's "
                                          f"{hyd.pump_head_m:g} m head before block and radiator losses. Use a "
                                          "larger tube or a stronger pump.", "watercool_d5"))
        rep.notes.extend(n for n in hyd.notes if n not in rep.notes)

    return rep


def format_report(rep: Report, path: str = "") -> str:
    """Plain-text report for the CLI and the console."""
    lines = []
    head = f"{path}: " if path else ""
    if not rep.detected:
        lines.append(head + "no PC water loop detected")
        return "\n".join(lines)
    lines.append(head + "PC water loop audit")
    if rep.heat_load_w is not None:
        lines.append(f"  heat load       {rep.heat_load_w:g} W (components + pump)")
    if rep.radiator_capacity_w10 is not None:
        lines.append(f"  radiator        {rep.radiator_capacity_w10:g} W at 10 K water-to-air (conservative)")
    if rep.required_delta_t_c is not None:
        lines.append(f"  required rise   {rep.required_delta_t_c:g} K water-to-air")
    if rep.predicted_coolant_c is not None:
        lines.append(f"  predicted       {rep.predicted_coolant_c:g} C coolant at the stated ambient")
    for key, value in rep.metrics.items():
        if key not in ("flow_lph",):
            lines.append(f"  {key:15} {value}")
    if rep.metrics.get("flow_lph") is not None:
        lines.append(f"  flow            {rep.metrics['flow_lph']:g} L/h")
    if rep.issues:
        lines.append("  findings:")
        for i in rep.issues:
            lines.append(f"    {i.severity.upper():4} {i.kind}: {i.message}")
    else:
        lines.append("  findings: none")
    for n in rep.notes:
        lines.append(f"  note: {n}")
    used = sorted({i.source for i in rep.issues if i.source})
    if used:
        lines.append("  sources:")
        for key in used:
            s = SOURCES.get(key)
            lines.append("    " + (s.line() if s else key))
    return "\n".join(lines)
