# PC water cooling: sources used by Replicator

All pages were read on 2026-12-07. The audit uses the conservative value, not the highest claim. A value marked
"vendor" is a manufacturer specification. A value marked "measured" is an independent test. Values in the knowledge
card and in `replicator/core/cooling.py` come from this list.

## Hydraulics

| Fact | Value used | Conditions | Source | Type | URL |
|---|---|---|---|---|---|
| D5 head | 3.7 m | 12 V, Watercool HEATKILLER D5 PWM | Watercool manual | vendor | https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf |
| D5 flow and power | 1500 L/h free flow, 3.9 m, 23 W | EK-Loop D5 G3 PWM, 12 V | Titan Rig product page | vendor | https://www.titanrig.com/ekwb-ek-loop-d5-g3-pwm-pump.html |
| D5 family | 3 to 35 W, 8 to 25 V, 150 psi brass / 50 psi plastic, 60 C plastic top | Xylem D5 series | Xylem BR-19A | vendor | https://documentlibrary.xylemappliedwater.com/wp-content/blogs.dir/22/files/2012/07/BR-19A.pdf |
| D5 curve endpoints | 3.7 m shut-off at 0 L/h, 1500 L/h at 0 m | Xylem/Laing D5, 12 V, speed 5 | Xylem Ecocirc D5vario brochure | vendor | https://www.xylem.com/siteassets/brand/lowara/resources/brochure/cat_ecocirc_d5vario_uk_web.pdf |
| DDC 3.2 / 4.2 | 4.34 m, 517 L/h, 20 W | Alphacool DDC 3.2 / 4.2, 12 V | Alphacool datasheet | vendor | https://www.alphacool.com/download/ENG_Alphacool_DDC_32_TP_PWM_datasheet.pdf |
| DDC 4.1 | 2.6 m, 500 L/h, 6 W | EK-Loop DDC 4.1 PWM | Titan Rig product page | vendor | https://www.titanrig.com/ekwb-ek-loop-ddc-41-pwm-motor.html |
| DDC duty point | about 300 L/h at 3.3 m | DDC 3.2, one datasheet table | Alphacool datasheet | vendor, not re-verified | The exact text was not extractable on 2026-12-07. Do not present it as measured. |
| Flow floor | below 60 L/h GPU temperature climbs sharply; CPU gain flattens around 120 to 135 L/h | GPU block 300 W and CPU block 250 W, distilled water | Igor's Lab | measured | https://www.igorslab.de/en/related-of-volume-current-pressure-loss-and-cooling-power-on-example-of-a-gpu-waterblocks-practice-knowledge/3/ |
| Target flow | 120 to 150 L/h | Conservative design band derived from the flow test | Igor's Lab | derived | same |
| Serial vs parallel | parallel about +3 C CPU, +2 C GPU | i7-4690K + GTX Titan, one loop, one sample | Titan Rig | measured, single setup | https://www.titanrig.com/blog/post/pc-guides-serial-vs-parallel-flow |
| Fill and bleed | fill/bleed as high as possible; another top port clears vapour lock | custom loop | Titan Rig | engineering note | https://www.titanrig.com/blog/post/how-to-fill-and-bleed-your-water-loop |
| Drain | open a high fitting so air enters while coolant leaves | custom loop | Titan Rig | engineering note | https://www.titanrig.com/blog/post/five-mistakes-new-water-coolers-make |
| G1/4 thread | 19 TPI, 1.337 mm pitch, 13.157 mm major | ISO 228 parallel thread | Engineers Edge / Engineering Toolbox | standard | https://www.engineersedge.com/hardware/iso-external-pipe-thrds.htm |
| G1/4 thread engagement | at or below 5 mm | Alphacool HPE radiator port | Alphacool HPE datasheet | vendor | https://download.alphacool.com/legacy/datasheet/ENG_14474_Alphacool_NexXxoS_HPE-45_Full_Copper_140mm_Radiator_datasheet.pdf |
| Coolant metals | do not use aluminium with bare or plated copper, brass or nickel; do not use silver with nickel | wetted loop | Koolance | vendor warning | https://koolance.com/quick-disconnect-no-spill-coupling-female-threaded-g1-4-qd3-ftg4 |
| Coolant chemistry | inhibited, biocide premix, or distilled water plus inhibitor; suspended particles can clog the pump | D5 manual | Watercool | vendor | https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf |
| Flow meter low end | about -16 percent at 30 L/h; within 2 percent only from 54 L/h | Aqua Computer High-Flow, Keyence reference | Igor's Lab | measured | https://www.igorslab.de/en/aqua-computer-flow-knife-high-flow-in-laboratory-test-what-can-a-flow-meter-for-40-euro/ |

## Thermal

| Fact | Value used | Conditions | Source | Type | URL |
|---|---|---|---|---|---|
| Radiator measured heat rejection | 160 W at 1.0 gpm with 39 cfm; table points 142.8 W at 30 cfm and 177.1 W at 45 cfm | Original Black Ice, 2004 test | Overclockers | measured | https://www.overclockers.com/black-ice-radiator/ |
| Radiator measured heat rejection | 169.2 W at 30 cfm, 211.4 W at 45 cfm, 232.5 W at 61 cfm, 1.0 gpm | Black Ice Pro, 2004 test | Overclockers | measured | https://www.overclockers.com/black-ice-pro-radiator/ |
| Conservative sizing | 120 W per 120 mm slot at 10 C water-to-air | Replicator margin below the measured points | derived from Overclockers | engineering rule | same |
| Thick-core sizing | 160 W per 120 mm slot at 10 C only with a fan rated at least 2.0 mm H2O | 45 mm class core | derived from Overclockers and Noctua | engineering rule | same |
| Hardware Labs GTS | 350 W per 120 mm slot; 1200 W for 360 | vendor table, no delta-T or fan speed stated | Hardware Labs | vendor, not for the solver | https://hardwarelabs.com/nemesis-120gts/ |
| Hardware Labs GTR | 500 W per 120 mm slot; 54.7 mm thick, 16 FPI | vendor table, no delta-T stated | Hardware Labs | vendor, not for the solver | https://hardwarelabs.com/nemesis-gtr-120/ |
| Radiator round-up | 360 mm radiators at 750, 1300 and 1850 rpm, 10 K water-to-air | many models, charts as images | XtremeRigs | measured, no machine table | https://www.xtremerigs.net/2015/02/11/radiator-round-2015/ |
| Block pressure drop | PSI versus GPM around 1.0 GPM | per block review | TechPowerUp | measured, chart images | https://www.techpowerup.com/review/thermal-grizzly-deltamate-cpu-block-mpii/5.html |
| Radiator limit | 60 C maximum working temperature, 0.8 bar static test | Alphacool HPE-30 / HPE-45 | Alphacool | vendor | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator |
| Block limit | 60 C maximum working temperature, 0.8 bar static test | Alphacool Core 1 | Alphacool | vendor | https://shop.alphacool.com/shop/cpu-wasserkuehlung/intel/13443-alphacool-core-1-black |
| Fan pressure | 2.34 mm H2O at 2000 rpm, 1.65 with LNA | Noctua NF-A12x25 PWM | Noctua | vendor | https://noctua.at/en/nf-a12x25-pwm/specification |
| RTX 5090 power | 575 W TGP | Founders Edition | NVIDIA / Corsair summary | vendor | https://www.corsair.com/us/en/explorer/gamer/gaming-pcs/rtx-5090-vs-4090-whats-the-difference/ |
| RTX 4090 power | 450 W TBP, measured 460 to 470 W in FurMark | Founders Edition, Powenetics | Tom's Hardware | measured | https://www.tomshardware.com/reviews/nvidia-geforce-rtx-4090-review/8 |
| Ryzen 9 9950X power | 170 W TDP / 230 W PPT, measured 235 W in Prime95 with PBO | socket AM5 | Tom's Hardware | measured | https://www.tomshardware.com/pc-components/cpus/amd-ryzen-9-9950x-cpu-review/4 |

## What the sources do not support

- A measured watts-per-120-mm table at 800, 1200 and 1800 rpm across 5, 10 and 15 C. XtremeRigs published charts,
  not a machine-readable table. Replicator scales from one measured point and says so.
- Absolute pressure drop in bar or psi for a CPU block, GPU block, radiator or fitting. TechPowerUp publishes chart
  images around 1.0 GPM. Replicator computes tube friction only and asks for `pressure_drops_pa` before it includes a
  component loss.
- A manufacturer minimum bend radius for PETG, acrylic or borosilicate. Replicator warns below 38 mm and does not
  reject it.
- PETG or acrylic softening points. The 60 C limit is the radiator and block limit, not a tube datasheet.
- Push versus pull versus push/pull gains, thermal paste thickness, mounting pressure or screw torque.
- A clog rate for opaque or pastel coolant.
- A parallel-loop starvation threshold or a flow split. The cited test measured temperatures only.
- A top-exhaust radiator heating other components by a stated amount.
- A hard 15 K water-to-air limit or a hard 55 C coolant limit. The audit uses 10 K and 50 C as design targets, 15 K
  and 55 C as review lines, and the cited 60 C component limit and 0.8 bar static test as hard limits.
- A universal radiator watt rating. A vendor rating without delta-T, fan speed and flow is not a thermal capacity.

## Product data used for proportions

- Titan Rig: EK D5 G3, EK DDC 4.1, Alphacool VPP Apex, Alphacool HPE-30/45, Watercool HEATKILLER EPDM 10/13 tube,
  EK-Quantum Torque HDC-12 fitting, Watercool MO-RA IV 200/600 fill volume.
- EK product pages blocked the fetcher; EK values above come from Titan Rig or LM TEK listings.
- Real CAD sources and their licences are in `docs/CAD-SOURCES.md`.
