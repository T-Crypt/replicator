---
title: Custom PC water-cooling loop
keywords: water cooling, custom loop, liquid cooling, aio, radiator, pump, reservoir, water block, cpu block, gpu block, coolant, hardline, hard line, soft tube, distro plate, g1/4, fittings, titanrig, ekwb
---
Orientation: the case stands on y = 0, glass panel facing -X, front at +Z. A custom loop is a closed serial circuit:
pump outlet -> GPU block -> CPU block -> radiator(s) -> reservoir -> pump inlet. Loop order does not change the
steady-state temperature; the reservoir must feed the pump inlet so it never runs dry.

Parts and real sizes (mm):
- Radiator: a 120 mm slot is 120 wide and 120 long; a 360 is 397 long, a 240 is 277. Core 30 thick (thin) or 45
  (thick), plus 25 for each fan. Two end tanks about 20 long, G1/4 ports on the tanks, 16 to 18 FPI. Mount the fill
  or bleed port at the highest point.
- Pump/reservoir: D5 is about 90 diameter and 100 long with a 60 to 80 mm tube reservoir above it; DDC is smaller and
  louder. Pump inlet at the bottom of the reservoir.
- CPU block: 70 x 70 x 25, copper cold plate, acrylic or acetal top, two G1/4 ports. GPU full-cover block: covers the
  whole card, 250 to 340 long, ports on the end, backplate on top.
- Fittings: G1/4 BSPP parallel thread (13.157 major, 1.337 pitch, 19 TPI), face O-ring 15.98 x 1.78. Keep thread
  engagement at or below 5 mm on the cited Alphacool HPE radiator port. Hard tube 12/10 or 14/10 (OD/ID), soft tube
  10/13 or 13/16. One compression fitting at each tube end.
- Fans: 120 x 120 x 25, one per 120 mm slot. A thick core needs a fan rated at least 2.0 mm H2O (Noctua NF-A12x25:
  2.34 mm H2O at 2000 rpm, 1.65 with the LNA).

Flow and heat (cited; see docs/COOLING-SOURCES.md):
- D5: 1500 L/h free flow, 3.7 m shut-off head at 12 V, 23 to 30 W. DDC 3.2/4.2: 4.34 m, about 517 L/h, 20 W.
  EK DDC 4.1 is a low-power variant: 2.6 m head, 500 L/h, 6 W.
- Target 120 to 150 L/h (1 GPM = 227 L/h). Below 60 L/h GPU temperature climbs sharply; the measured CPU gain
  flattens around 120 to 135 L/h.
- Size radiators from measured package power, not TDP. One 120 mm slot rejects about 160 W at 10 C water-to-air in
  the cited test; use 120 W per slot for a quiet, conservative design. A 360 thin radiator is about 360 W.
- Add pump heat (about 23 W for a D5, 6 W for an EK DDC 4.1) to the loop load. Use sustained package power, not
  nominal TDP: RTX 5090 575 W, RTX 4090 450 W (460 to 470 W measured in FurMark), Ryzen 9 9950X 230 W stock PPT
  and 235 to 250 W with PBO. A 450 W GPU plus a 230 W CPU needs two 360s at the quiet target, not one.
- Water-to-air delta: 10 C quiet, 5 to 7 C performance. Keep coolant below 50 C; 60 C is the component limit.
  The cited copper radiator and block static test limit is 0.8 bar.
- Serial CPU/GPU is the default. Parallel costs about +3 C CPU and +2 C GPU in the cited test. That test measured
  temperatures only; it did not measure a flow split or a starvation threshold, so do not invent one.

Safety and materials:
- Never run the pump dry. Fill and bleed at the highest point, drain at the lowest.
- Do not mix aluminium wetted parts with bare or plated copper, brass or nickel, and do not use silver with nickel.
  Use an inhibited, biocide-containing premix, or distilled water plus inhibitor. Glycol above 20% needs a pump
  derate check.
- Tube wall at least 1.0 mm for 12 mm hard tube, 1.5 mm for 10/13 soft. Do not bend below about 38 mm radius
  without checking for a kink.

Sources: EK-Loop D5 G3 and DDC 4.1 / Titan Rig, Watercool HEATKILLER D5 manual, Xylem D5 and DDC datasheets,
Alphacool DDC and HPE radiator pages, Igor's Lab flow and flow-meter tests, Overclockers and XtremeRigs radiator
tests, TechPowerUp block restriction tests, Hardware Labs GTS/GTR, Tom's Hardware RTX 4090/5090 and Ryzen 9950X
reviews, Titan Rig fill/bleed and serial/parallel guides, Koolance coolant compatibility, Noctua NF-A12x25, ISO 228.
Full URLs, conditions and the CAD source licence list: docs/COOLING-SOURCES.md and docs/CAD-SOURCES.md.
