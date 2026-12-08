> Audit note, 2026-12-07: the conservative values used by `replicator/core/cooling.py` are in
> `docs/COOLING-SOURCES.md`. This file keeps the raw quotes and also lists claims the audit does not use.

# PC custom-loop hydraulics: sourced values

All URLs were fetched and checked on 2026-12-07. "Type" is vendor-spec, independent-test, standard, or engineering-textbook. Quotes are exact; units are as printed.

## 1. D5 pump

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| D5 electrical input (Xylem family) | "3-35 Watts" basic/vario; "3-55 Watts" strong | 8-24 V DC, model table | Xylem D5 Series BR-19A, p.1 table | https://documentlibrary.xylemappliedwater.com/wp-content/blogs.dir/22/files/2012/07/BR-19A.pdf | vendor-spec |
| D5 voltage | "8 - 25 Volt" | basic/vario/strong | Xylem BR-19A, Technical Data | same | vendor-spec |
| D5 current | "0.25 – 1.46 A" basic/vario; "0.13 - 2.1 A" strong | 8-25 V | Xylem BR-19A, Technical Data | same | vendor-spec |
| D5 max system pressure | "150 PSI - 1.0 MPa (10 bar)" brass; "50 PSI - 0.35 MPa (3.5 bar)" plastic | static | Xylem BR-19A, Technical Data | same | vendor-spec |
| D5 max media temperature | 95 °C brass; 60 °C plastic | non-freezing | Xylem BR-19A, Technical Data | same | vendor-spec |
| D5 with glycol | "when using more than 20 % glycol, check pump performance" | water/glycol | Xylem BR-19A, note under table | same | vendor-spec |
| EK D5 G3 power | "Power consumption: 23W" | 12 V DC | EK-Loop D5 G3 PWM, Technical specifications | https://www.titanrig.com/ekwb-ek-loop-d5-g3-pwm-pump.html | vendor-spec |
| EK D5 G3 max head | "Maximum head pressure: 3.9m" | 12 V, EK top | same | same | vendor-spec |
| EK D5 G3 max flow | "Maximum flow: 1500L/h" | free delivery, 12 V | same | same | vendor-spec |
| EK D5 G3 speed control | "PWM duty cycle: ~ 20-100%"; "Runs at 100% duty cycle when no PWM feedback signal is present" | 4-pin PWM | same, Operational regime | same | vendor-spec |
| EK D5 G3 max liquid temp | "60°C" | — | same | same | vendor-spec |
| Watercool D5 power | "Power consumption: max. 30W" | 8-24 V DC | HEATKILLER D5 PWM, Specifications | https://shop.watercool.de/HEATKILLER-D5-PWM_1 | vendor-spec |
| Watercool D5 head | "Pressure head at 12 V: 3,7 m" | 12 V | same | same | vendor-spec |
| Watercool D5 flow | "Max. flow rate: 1500 l/h" | free delivery, 12 V | same | same | vendor-spec |
| Watercool D5 speed range | "800-4800 rpm" | PWM | HEATKILLER D5 PWM manual, Technical Data | https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf | vendor-spec |
| D5 mounting | "All mounting orientations are permitted except for the rotor facing downward." | — | same manual, section 2 | same | vendor-spec |
| D5 dry run | "The pump must not be operated without coolant." | — | same manual, p.2 | same | vendor-spec |

Sources disagree on head: 3.9 m (EK, 12 V) vs 3.7 m (Watercool, 12 V) vs Xylem curves reaching about 14 ft (4.3 m) at 24 V. Cause: different pump tops, supply voltage and curve point. Use 3.7 m at 12 V as the conservative design value.

## 2. DDC pump

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| DDC-1 / DDC-1 plus power | "DDC-1: max. 10 Watt DDC-1 plus: max. 18 Watt" | 12 V DC | Xylem DDC brochure, Technical Data p.3 | https://www.xylem.com/siteassets/brand/lowara/resources/brochure/ddc-ed-en.pdf | vendor-spec |
| DDC voltage | "8 to 13,2 Volt" (start needs 9 V) | — | same | same | vendor-spec |
| DDC max pressure / temp | "150 kPa (1,5 bar)"; "60° C" | — | same | same | vendor-spec |
| DDC service life | "well over 50,000 hours at 12 Volt" | — | same, Design | same | vendor-spec |
| Alphacool DDC 3.2 TP PWM power | "Max power consumption 20 W" | 12 V, with top | Alphacool DDC 3.2 TP PWM datasheet | https://www.alphacool.com/download/ENG_Alphacool_DDC_32_TP_PWM_datasheet.pdf | vendor-spec |
| DDC 3.2 speed | "1000 - 4500 U/min" | PWM | same | same | vendor-spec |
| DDC 3.2 max head | "Max. head of pump 4,34 m" | 12 V | same | same | vendor-spec |
| DDC 3.2 duty point | "2,75W (300l/hx 3,3m)" | max QxH | same | same | vendor-spec |
| DDC 3.2 max pressure | "Max. pump pressure 1,5 bar" | — | same | same | vendor-spec |
| Alphacool DDC 4.2 PWM power | "Max power consumption" 20 W | 12 V | Laing DDC-pump 12V DDC 4.2 PWM, Technical data | https://shop.alphacool.com/en/shop/pumpen/ddc/pum-laing-ddc-pump-12v-ddc-4.2-pwm | vendor-spec |
| DDC 4.2 speed | "1000-4500 rpm" | PWM | same | same | vendor-spec |
| DDC 4.2 max head | "Max. head of pump" 4.34 m | 12 V | same | same | vendor-spec |
| DDC 4.2 max flow | "Max. flow" 517 L/h | free delivery | same | same | vendor-spec |
| DDC 4.2 max pressure | "Max. pump pressure" 0.4 bar | — | same | same | vendor-spec |
| EK DDC 4.1 (low-power variant) | "Power consumption: 6W"; "Maximum head pressure: up to 2.6m"; "Maximum flow rate: up to 500L/h" | 12 V, 4-pin PWM | EK-Loop DDC 4.1 PWM Motor | https://www.titanrig.com/ekwb-ek-loop-ddc-41-pwm-motor.html | vendor-spec |

The 4.2 name is not one pump. Alphacool's 20 W DDC 4.2 gives 4.34 m and 517 L/h; EK's 4.1 is a 6 W, 2.6 m, 500 L/h unit. Check the exact model, not the family name.

## 3. Loop flow

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| GPU temperature vs flow | "curve of the temperature increase is below approx. 1 l/m (60 l/h) goes up significantly" | Alphacool Eisblock ES Acetal, 300 W, distilled water, 19.5-20.5 °C | Igor's Lab, "Cooling performance and volume flow" | https://www.igorslab.de/en/related-of-volume-current-pressure-loss-and-cooling-power-on-example-of-a-gpu-waterblocks-practice-knowledge/3/ | independent-test |
| Low-flow warning (GPU) | "everything under 1.5 l/m (60 l/h) performs a bit borderline" | same test; note 1.5 l/m is 90 l/h, the source prints 60 | same | same | independent-test |
| CPU temperature vs flow | "Everything from approx. 2.25 l/m (135 l/h) upwards then remains the same" | Alphacool XPX Pro Aurora, 250 W | same | same | independent-test |
| CPU low-flow note | "From cal 1 l/m (60 l/h) the temperature curve rises a little further" | same | same | same | independent-test |
| Unit conversion | 1 US GPM = 227.1 L/h | arithmetic | — | — | standard |

Interpretation: 60 L/h is the floor before GPU temperature climbs sharply; 135 L/h is where both tested blocks stop improving. A design target of 90-150 L/h sits between the two measured knees.

## 4. Pressure drop / restriction

Absolute Δp curves in bar or psi were not found on a live primary page. The measured values below are flow loss, not pressure.

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| GPU block flow loss | "at 0.5 l/m (30 l/h) it is still 0.03 l/m at 1.5 l/m (90 l/h) already 0.12 l/m and at 3 l/m (180 l/h) then 0.15 l/m" | Alphacool Eisblock ES Acetal, series with bypass reference | Igor's Lab, "Reduction of volume flow through the coolers" | https://www.igorslab.de/en/related-of-volume-current-pressure-loss-and-cooling-power-on-example-of-a-gpu-waterblocks-practice-knowledge/2/ | independent-test |
| GPU loss stops growing | "from approx. 1.5 l/m (90 l/h) hardly rises significantly" | same | same | same | independent-test |
| CPU block flow loss | "between 0.16 l/m (9.6 l/h) and 0.13 l/m (7.8 l/h) for the smallest volume flow" | Alphacool XPX Pro Aurora, jet plate | same | same | independent-test |
| Test rig | pump "up to 200 l/h"; Keyence FD-Q10C clamp meter; "Clean distilled water" | — | Igor's Lab, test system | same | independent-test |
| Fittings, bends | "Further pressure losses due to turbulence, bends, connections, angles, etc. I want to neglect" | same hose length and QDCs in both paths | same | same | independent-test |
| Radiator | no verified measured Δp found | — | — | — | gap |

The CPU sentence is internally inconsistent (0.16 l/min cannot be a loss at 9.6 l/h). Treat the CPU number as unusable; use the GPU curve, which is coherent.

## 5. Reservoir, pump and air

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Pump must stay wet | "The pump must not be operated without coolant." | all D5/DDC | HEATKILLER D5 PWM manual, p.2 | https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf | vendor-spec |
| Reservoir feeds pump | reservoir "ensure the water-lubricated DDC pump always has sufficient coolant not to run dry" | EK Velocity2 DDC combo | EK product text on Titan Rig | https://www.titanrig.com/ekwb-ek-quantum-velocity-2-ddc-42-pwm-pump-and-reservoir-1700-cpu-water-block-combo-d-rgb-nickel-plexi.html | vendor-spec |
| Fill point | "a manual exhaust fitting ... preferably as high as possible in the loop" | filling/bleeding | Titan Rig, How To Fill And Bleed | https://www.titanrig.com/blog/post/how-to-fill-and-bleed-your-water-loop | engineering-textbook |
| Air exit | "Opening another port on the top of the reservoir will solve the vapor lock problem" | fill | same | same | engineering-textbook |
| Drain | open "a fitting or stop plug high in the loop" so air enters while coolant leaves | draining | Titan Rig, Five Mistakes | https://www.titanrig.com/blog/post/five-mistakes-new-water-coolers-make | engineering-textbook |
| Pump orientation | all positions allowed except rotor down | D5 only | HEATKILLER D5 manual, section 2 | https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf | vendor-spec |

No fetched manual states "reservoir must be above the pump". That rule follows from flooded suction: a centrifugal pump that lifts water can draw air. Mark it engineering-textbook, not vendor-spec.

## 6. Parallel vs serial

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Serial result | "CPU max temp – 51.5C"; "GPU max temp – 36.5C" | i7-4690K + GTX Titan, EK D5 PWM, distilled water, 1 h AIDA64 | Titan Rig, Serial vs Parallel | https://www.titanrig.com/blog/post/pc-guides-serial-vs-parallel-flow | independent-test |
| Parallel result | "CPU max temp – 54.5C"; "GPU max temp – 38.5C" | same loop, parallel CPU/GPU | same | same | independent-test |
| Penalty | "3-degree increase in max CPU temp and a 2-degree difference in max GPU temp" | same | same | same | independent-test |
| Driving force | "the amount of restriction caused by the CPU block will affect the flow across the VGA block, though its effect will be minimal" | parallel | same | same | engineering-textbook |
| Bypass test | CPU block replaced by air cooler + bypass: "Max GPU temp was 39C – .5 degrees higher" | parallel GPU only | same | same | independent-test |

Parallel is acceptable for looks when the measured penalty of about 2-3 °C matters less than routing. It is not acceptable where the GPU block is the only restriction and the parallel leg can bypass it; no source gives a starvation threshold.

## 7. Tube and fitting standards

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| G1/4 thread size | 19 TPI, pitch "1.337" mm, major "13.157" mm, minor "11.445" mm | ISO 228 parallel pipe thread | Wikipedia, British Standard Pipe, table row 1/4 | https://en.wikipedia.org/wiki/British_Standard_Pipe | standard |
| G1/4 thread type | "G 1/4 BSPP (parallel) thread" | fitting collar, face seal | Koolance QD3 product page | https://koolance.com/quick-disconnect-no-spill-coupling-female-threaded-g-1-4-qd3-ftg4 | vendor-spec |
| O-ring size | "15.98mm outer diameter, 1.78mm thickness" | EPDM, G1/4 BSPP collar | Koolance O-ring | https://koolance.com/o-ring-15-98-x-1-78mm-epdm-5-pack | vendor-spec |
| Hard tube example | "10mm ID / 12mm OD" (1 mm wall) | extruded acrylic | EK-Loop Acrylic Hard Tube 12 mm | https://www.titanrig.com/ekwb-ek-loop-acrylic-hard-tube-12mm-od-500mm-clear-2-pack.html | vendor-spec |
| Soft tube example | "10/13mm (3/8" ID, 1/2" OD)" (1.5 mm wall) | EK-Loop Soft Tube | EK-Loop Soft Tube 10/13 | https://www.titanrig.com/ekwb-ek-loop-soft-tube-1013mm-38-id-12-od-3-meter-clear.html | vendor-spec |
| Bending jig radius | Barrow jig "maxes out at an inch and a half" (38 mm) | rigid tube | Titan Rig hardline guide | https://www.titanrig.com/blog/post/pc-guides-hardline-tubing-bending-cutting-and-installation | vendor-spec |

No fetched manufacturer publishes a minimum bend radius for PETG, acrylic, borosilicate or soft tube. Do not compute one from the jig limit.

## 8. Coolant chemistry

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Premix corrosion test | "BS5117 / ASTM D1384 corrosion-tested for copper, brass, aluminium and stainless steel" | EK-CryoFuel Clear premix | LM TEK product page | https://www.lmtek.com/components/coolant-accessories/ek-cryofuel-clear-premix-1000ml | vendor-spec |
| Premix additives | "Inhibitors and biocides included – no additives required" | same | same | same | vendor-spec |
| No glycol | "Does not contain ethylene glycol or a bittering agent" | EK-CryoFuel premix | Titan Rig product page | https://www.titanrig.com/ekwb-ek-cryofuel-premix-pc-coolant-1000ml.html | vendor-spec |
| Distilled water advice | "demineralized or deionized water (distilled water) with a suitable corrosion inhibitor" | Watercool recommendation | HEATKILLER D5 manual, p.2 | https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf | vendor-spec |
| Particles | additives "can clog the pump or have an abrasive effect on the bearings" | suspended solids | same | same | vendor-spec |
| Glycol limit | check performance above 20 % glycol | D5 | Xylem BR-19A | https://documentlibrary.xylemappliedwater.com/wp-content/blogs.dir/22/files/2012/07/BR-19A.pdf | vendor-spec |
| Mixed metals | "do not use aluminium with bare (unplated) copper or bare (unplated) brass in the same system" | loop materials | Koolance QD3 page, Liquid Coolants | https://koolance.com/quick-disconnect-no-spill-coupling-female-threaded-g-1-4-qd3-ftg4 | vendor-spec |
| Silver and nickel | "Do not use silver with nickel in the same system." | same | same | same | vendor-spec |
| Galvanic mechanism | one metal corrodes "when it is in electrical contact with another, different metal, and both are in the presence of an electrolyte" | general | Wikipedia, Galvanic corrosion | https://en.wikipedia.org/wiki/Galvanic_corrosion | engineering-textbook |
| Anodic index rule | "not more than 0.25 V difference" for normal environments | storage guideline | same, Anodic index | same | engineering-textbook |

The 0.25 V rule is for stored metals, not a hot loop. Do not present it as a loop limit.

## 9. Pump heat and loop temperature

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| D5 input power | 23 W (EK), 30 W max (Watercool), 3-35 W (Xylem) | 12 V, max speed | tables above | see section 1 | vendor-spec |
| DDC input power | 18 W (Xylem 1 plus), 20 W (Alphacool 3.2/4.2) | 12 V | tables above | see section 2 | vendor-spec |
| Heat to water | essentially all input power not delivered as hydraulic power | steady state, closed loop | energy balance | — | engineering-textbook |
| Hydraulic power example | at 100 L/h and 3 m: 0.8 W | water, ρ=1000 kg/m³ | computation ρgQH | — | engineering-textbook |
| Coolant ΔT at 300 W | 4.3 K at 60 L/h; 2.9 K at 90 L/h; 1.7 K at 150 L/h | cp 4.18 kJ/kg·K | computation | — | engineering-textbook |
| Coolant ΔT at 250 W | 3.6 K at 60 L/h; 2.4 K at 90 L/h | same | computation | — | engineering-textbook |

A D5 at full speed adds about 20 W to the loop (23 W in, under 1 W hydraulic in a normal loop). At half speed the input falls, but no source measured the split; scale by input power and say "assumed", not measured.

## 10. Quick-disconnects and flow meters

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| QD3 spill | "approximately 0.2ml freed" | disconnection | Koolance QD3-FTG4 | https://koolance.com/quick-disconnect-no-spill-coupling-female-threaded-g-1-4-qd3-ftg4 | vendor-spec |
| QD3 spill vs pressure | "will rise with internal pressure higher than 0.5kgf/cm2 (7psi)" | — | same | same | vendor-spec |
| QD3 tube range | "10 to 13mm (3/8 to 1/2 inch) ID tubing" | QD3 series | same | same | vendor-spec |
| Flow meter tolerance | datasheet "±2%"; indication starts at "40 l/h" | Aqua Computer High-Flow | Igor's Lab, flow meter test | https://www.igorslab.de/en/aqua-computer-flow-knife-high-flow-in-laboratory-test-what-can-a-flow-meter-for-40-euro/2/ | independent-test |
| Meter error at 30 l/h | "about. 16% too little" | below rated range | same | same | independent-test |
| Meter error at 150 l/h | "approx. 2.8% above the reference value" | above 138 l/h | same | same | independent-test |

A flow meter reading below 40-54 L/h is not trustworthy for a pass/fail check. QDC flow loss has no published number in the fetched pages.

## Safe rules for a checker

Each rule is conservative against the sources above and keeps a margin.

1. **Flow floor.** Reject a serial CPU+GPU design below 60 L/h (1.0 L/min). Warn below 90 L/h. Target 90-150 L/h. Margin: the measured GPU knee is 60 L/h and the no-gain knee is 135 L/h.
2. **Pump head margin.** Require pump head at design flow to be at least 1.5x the estimated loop loss. No measured loss table exists, so estimate from block curves; never use free-delivery flow as the design flow.
3. **Pump wetness.** Require reservoir liquid level above the pump inlet and a fill/bleed port at the highest point. Reject any layout where the pump inlet is the high point.
4. **Drain.** Require a drain at the lowest point and a vent that admits air at the top during draining.
5. **Pump heat.** Add 20 W for a D5 and 15 W for a DDC to the loop heat load when sizing radiators.
6. **Coolant temperature.** Cap bulk coolant at 60 °C (pump and soft-part limit). Warn above 50 °C.
7. **Materials.** Reject aluminium wetted parts with bare copper or bare brass. Reject silver coils with nickel-plated blocks. Require an inhibited, biocide-containing premix or distilled water plus inhibitor.
8. **Glycol.** Allow up to 20 % glycol without a pump derate; above 20 %, require the vendor curve check.
9. **Fittings.** Accept only G1/4 BSPP with a face O-ring (15.98 x 1.78 mm EPDM typical). Do not model thread sealant as the seal.
10. **Tube wall.** Require at least 1.0 mm wall for 12 mm hard tube and 1.5 mm for 10/13 soft tube. Margin: the cited products are exactly at these values.
11. **Bend radius.** Do not enforce a numeric minimum; require a bend that does not kink, and flag radii below 38 mm (the largest common jig) for review.
12. **Parallel.** Allow parallel CPU/GPU only with total flow at least 135 L/h and similar block restriction; warn that measured penalty is about +2 to +3 °C.
13. **Flow meters.** Trust a reading only at or above 54 L/h; below that, treat it as indicative (measured -16 % at 30 L/h).

## Do not assert

- That a D5 puts exactly 23 W into the water; 23 W is input power, and the hydraulic split was not measured.
- That a DDC 3.2 has 5.2 m head and 1000 L/h. EK's blog says so in search results, but the page returned an antibot error and was dropped.
- Typical pressure drop in bar or psi for a CPU block, GPU block, radiator or fittings. Only flow-loss percentages were measured, on one rig.
- A minimum bend radius for PETG, acrylic, borosilicate or soft tube. No fetched manufacturer states one.
- That silver coils are safe with nickel; Koolance says the opposite.
- Any cause or rate for nickel plating flaking. No primary source was found.
- A parallel-loop starvation threshold, or a flow split percentage. The cited test measured temperatures only.
- That opaque or pastel coolant clogs a loop at a stated rate; the manual only warns that suspended particles can clog the pump.
- That radiator pressure drop is about 0.01 bar; that number came from a forum, not a test.
- That the 0.25 V anodic-index rule applies to a hot PC loop; it is a storage guideline.
- That QDCs cost a stated flow; Koolance publishes spill volume and tube size, not restriction.
- That a 20 % glycol mix changes loop temperature by a stated amount; only the pump-performance caution is sourced.

## Gaps

- EK's own product and blog pages (`ekwb.com`) block the fetcher with an antibot retry limit. EK values here come from Titan Rig and LM TEK listings.
- TechPowerUp review pages also block the fetcher, so their flow-restriction charts were not used.
- Xtremerigs is offline; its Heatkiller IV pressure-drop test returned an empty page.
- No live primary source gave absolute block or radiator Δp in kPa/psi, or a hard-tube minimum bend radius.
