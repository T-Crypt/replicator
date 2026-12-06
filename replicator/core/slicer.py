"""Slicing through OrcaSlicer's command line: print time, filament and cost for a build (W1, FR-PR slicing).

No GUI and no printer contact: the build is exported as 3MF (one object per part), OrcaSlicer slices it headless
and writes a sliced 3MF, and its `Metadata/slice_info.config` gives each plate's `prediction` (seconds) and
`weight` (grams) plus per-filament `used_m` and `used_g`. Those are the slicer's estimates, not measurements of a
finished print, and a plate with no saved result stays unknown rather than becoming zero.

Sources, fetched 2026-12-05: orcaslicer.com/wiki/cli/cli_mode and /cli/cli_actions (flags, the example command),
vorgrid.com "Bambu and Orca 3MF internals" (slice_info.config fields). The slicer runs on the CPU with
CUDA_VISIBLE_DEVICES empty (AGENTS.md invariant 6).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

__all__ = ["BINARIES", "Plate", "SliceResult", "find", "command", "read_slice_info", "slice_3mf", "cost"]

BINARIES = ("orca-slicer", "OrcaSlicer", "orcaslicer")


@dataclass
class Plate:
    index: int
    seconds: float | None
    grams: float | None
    filaments: list[dict] = field(default_factory=list)   # {"id", "type", "used_m", "used_g"}


@dataclass
class SliceResult:
    plates: list[Plate]
    output: str

    @property
    def seconds(self) -> float | None:
        known = [p.seconds for p in self.plates if p.seconds is not None]
        return sum(known) if known and len(known) == len(self.plates) else None

    @property
    def grams(self) -> float | None:
        known = [p.grams for p in self.plates if p.grams is not None]
        return sum(known) if known and len(known) == len(self.plates) else None

    def as_dict(self) -> dict:
        return {"plates": [asdict(p) for p in self.plates], "seconds": self.seconds, "grams": self.grams,
                "output": self.output}


def find(explicit: str | None = None) -> str | None:
    """The OrcaSlicer executable: an explicit path, $REPLICATOR_SLICER, or the first of BINARIES on PATH."""
    for cand in (explicit, os.environ.get("REPLICATOR_SLICER"), *BINARIES):
        if cand and (Path(cand).is_file() or shutil.which(cand)):
            return shutil.which(cand) or cand
    return None


def command(binary: str, model: Path, output: Path, settings: list[Path] = (), filaments: list[Path] = (),
            plate: int = 0) -> list[str]:
    """The headless slice command, as the Orca wiki example: load, arrange, slice every plate, export a 3MF."""
    cmd = [binary]
    if settings:
        cmd += ["--load-settings", ";".join(str(p) for p in settings)]
    if filaments:
        cmd += ["--load-filaments", ";".join(str(p) for p in filaments)]
    cmd += ["--arrange", "1", "--slice", str(int(plate)), "--export-3mf", str(output), "--", str(model)]
    return cmd


def _num(v: str | None) -> float | None:
    try:
        return float(v) if v not in (None, "") else None
    except ValueError:
        return None


def read_slice_info(sliced_3mf: Path) -> list[Plate]:
    """Plates from a sliced 3MF's Metadata/slice_info.config. Missing values stay None."""
    with zipfile.ZipFile(sliced_3mf) as z:
        try:
            xml = z.read("Metadata/slice_info.config")
        except KeyError:
            return []
    root = ET.fromstring(xml)
    plates = []
    for i, pl in enumerate(root.iter("plate"), 1):
        meta = {m.get("key"): m.get("value") for m in pl.findall("metadata")}
        fil = [{"id": f.get("id"), "type": f.get("type"), "used_m": _num(f.get("used_m")),
                "used_g": _num(f.get("used_g"))} for f in pl.findall("filament")]
        idx = int(_num(meta.get("index")) or i)
        plates.append(Plate(idx, _num(meta.get("prediction")), _num(meta.get("weight")), fil))
    return plates


def slice_3mf(model: Path, output: Path, binary: str, settings: list[Path] = (), filaments: list[Path] = (),
              timeout: float = 600) -> SliceResult:
    env = {**os.environ, "CUDA_VISIBLE_DEVICES": ""}
    run = subprocess.run(command(binary, model, output, settings, filaments), capture_output=True, text=True,
                         timeout=timeout, env=env)
    if run.returncode or not output.is_file():
        tail = (run.stderr or run.stdout or "")[-1200:]
        raise RuntimeError(f"OrcaSlicer failed (exit {run.returncode}):\n{tail}")
    return SliceResult(read_slice_info(output), str(output))


def cost(grams: float | None, price_per_kg: float, seconds: float | None = None,
         rate_per_hour: float = 0.0) -> float | None:
    """Material cost plus an optional machine rate. None when the slicer gave no weight."""
    if grams is None:
        return None
    total = grams / 1000.0 * price_per_kg
    if seconds is not None and rate_per_hour:
        total += seconds / 3600.0 * rate_per_hour
    return round(total, 2)
