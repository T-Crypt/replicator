> Audit note, 2026-12-07: the conservative values used by `replicator/core/cooling.py` are in
> `docs/COOLING-SOURCES.md`. This file keeps the raw quotes and also lists claims the audit does not use.

# PC custom-loop water cooling: cited thermal data

Compiled 2026-12-07 for Replicator knowledge cards and deterministic checks.
Every value was read from the page on 2026-12-07 unless marked otherwise.
Type: vendor-spec, independent-test, standard, engineering-textbook, computed.
German quotes keep the original wording, with a translation in brackets.

Scope note: no public dataset gives measured watts per 120 mm section for all of
120x25, 120x30 and 120x45 at 800/1200/1800 RPM and 5/10/15 C delta-T. The tables
below give the measured points that exist and label the rest as computed or
unavailable. Do not present the missing grid as measured.

## 1. Radiator heat dissipation

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Black Ice 120 mm radiator, measured heat rejection | 180 W at 0.65 gpm; 160 W at 1.0 gpm | 10 C water-to-air delta, 120 mm Panaflo rated 68 cfm, 39 cfm through core at 0.05 in.H2O, distilled water + 8% Water Wetter | Overclockers, "Radiator Heat Dissipation Testing" (2004), text: "615 Btus (180 Watts) with a coolant flow rate of 0.65 gpm, or 550 Btus (160 Watts) at the vendor's recommended 1 gpm" | https://www.overclockers.com/radiator-heat-dissipation-testing/ | independent-test |
| Same test, flow effect | Higher coolant flow reduced heat rejection by 10 to 20% | All radiators tested, 10 C delta | Overclockers (2004): "The decrease due to higher coolant flow was between 10 and 20% for the various radiators." | https://www.overclockers.com/radiator-heat-dissipation-testing/ | independent-test |
| Delta-T test condition | Inlet held 10 C above ambient | Steady state, ambient drift +/-1 C | Overclockers (2004): "Coolant radiator inlet temperature continuously adjusted to maintain 10 C differential (+ or - 0.01 C max) with ambient air" | https://www.overclockers.com/radiator-heat-dissipation-testing/ | independent-test |
| Hardware Labs 120GTS recommended capacity | 350 W per 120 mm slot | Vendor "Recommended Capacity"; no delta-T, fan speed or coolant stated on the page | Hardware Labs, 120GTS table cell "350W" | https://hardwarelabs.com/nemesis-120gts/ | vendor-spec |
| Hardware Labs 240GTS / 360GTS recommended capacity | 750 W / 1200 W | Same table, no delta-T or fan speed stated | Hardware Labs table cells "750W", "1200W" | https://hardwarelabs.com/nemesis-120gts/ | vendor-spec |
| Hardware Labs 120GTR recommended capacity | 500 W per 120 mm slot | 54.7 mm thick, 16 FPI, "Noise optimized for 1000 RPM fans"; no delta-T stated | Hardware Labs table cell "500W" | https://hardwarelabs.com/nemesis-gtr-120/ | vendor-spec |
| Alphacool HPE-30 360 vs ST30 360, 350 W CPU | 4.5 K lower temperature, up to 6 K at higher fan speed and ambient | 3x120 mm Rise Aurora fans, Eisbaer block, Intel i9-10900X at 350 W waste heat | Alphacool: "Leistungssteigerung von 4,5K ... bis zu 6K ... i9 10900x CPU mit 350W Abwärme" [4.5 K gain, up to 6 K, 350 W waste heat] | https://shop.alphacool.com/shop/radiatoren/360mm/14377-alphacool-nexxxos-hpe-30-full-copper-360mm-radiator | vendor-spec |
| Measured W at 5 K and 15 K | Not measured | Can only be scaled from the 10 K point; heat rejection is approximately proportional to water-to-air delta-T | Derived from the 2004 test and basic heat-exchanger behaviour | https://www.overclockers.com/radiator-heat-dissipation-testing/ | computed |
| Measured W at 800/1200/1800 RPM | Not published in the sources found | The 2004 test controls airflow in cfm, not fan RPM; Igor's AiO test gives RPM but no radiator watts | See section 2 for fan data | https://www.igorslab.de/en/alphacool-ice-bear-aurora-hpe-360-lt-in-test/3/ | gap |

Computed scaling from the measured 160 W at 10 K for one 120x25 class core:
5 K = 80 W, 10 K = 160 W, 15 K = 240 W. This is a linear estimate, not a test.
The vendor 350 W per 120GTS cannot be a 10 K rating: it is about 2.2x the measured
10 K value for an older 120 mm core. Treat vendor "capacity" as a sizing ceiling,
not as watts at a stated delta-T.

## 2. Radiator sizing, thickness, FPI, fans

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Thin 120 mm radiator | 151.5 x 124 x 30 mm (+/-3%), 18 FPI, 14 coolant channels, 420 g | Alphacool NexXxoS HPE-30, 1x120 mm | Alphacool technical data: "Radiator L x B x H 151,5 x 124 x 30 mm", "Finnenabstand 18 FPI", "Anzahl Kühlkanäle 14", "Gewicht 420 g" | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | vendor-spec |
| Thick 120 mm radiator | 151.5 x 124 x 45 mm (+/-3%), 16 FPI, 28 channels, 595 g | Alphacool NexXxoS HPE-45, 1x120 mm | Alphacool technical data: "151,5 x 124 x 45 mm", "Finnenabstand 16 FPI", "Anzahl Kühlkanäle 28", "Gewicht 595 g" | https://shop.alphacool.com/shop/radiatoren/120mm/14472-alphacool-nexxxos-hpe-45-full-copper-120mm-radiator | vendor-spec |
| Thin 120 mm radiator, Hardware Labs | 158 x 133 x 29.6 mm, 16 FPI, 25 micron copper fins | 120GTS, "optimized for sub-800 rpm ultra-stealth fans" | Hardware Labs feature list | https://hardwarelabs.com/nemesis-120gts/ | vendor-spec |
| Thick 120 mm radiator, Hardware Labs | 158 x 133 x 54.7 mm, 16 FPI, 25 micron copper fins | 120GTR, "Noise optimized for 1000 RPM fans" | Hardware Labs feature list | https://hardwarelabs.com/nemesis-gtr-120/ | vendor-spec |
| Thicker does not imply higher FPI | 30 mm = 18 FPI; 45 mm = 16 FPI; 29.6 mm = 16 FPI; 54.7 mm = 16 FPI | Four vendor datasheets above | Alphacool and Hardware Labs | see rows above | vendor-spec |
| Thick radiators need more pressure | "Thicker radiators have higher system resistance, hence more aggressive fans are needed" | General statement from a radiator test author | Overclockers, "PC Radiator Selection" | https://www.overclockers.com/pc-radiator-selection/ | engineering-textbook |
| Fan static pressure, 120x25 reference | 2.34 mm H2O max, 102.1 m3/h (60.09 CFM), 2000 rpm, 22.6 dB(A), 1.2 W typical | Noctua NF-A12x25 PWM, free-air maxima | Noctua specification table | https://noctua.at/en/nf-a12x25-pwm/specification | vendor-spec |
| Fan static pressure with Low-Noise Adaptor | 1.65 mm H2O, 1700 rpm, 18.8 dB(A), 84.5 m3/h | Same fan, LNA fitted | Noctua specification table | https://noctua.at/en/nf-a12x25-pwm/specification | vendor-spec |
| Datasheet pressure is a zero-flow maximum | "maximalen Druck bei keinerlei Volumenstrom" [maximum pressure at no volume flow] | Fan datasheets; real radiator point lies between free air and blocked | ComputerBase fan test | https://www.computerbase.de/artikel/kuehlung/radiatorluefter-vergleich-140-luefter-radiator.72888/ | engineering-textbook |
| Push configuration | Two identical fans pushing through a 280 mm radiator | Measured water-to-room delta and sound level | ComputerBase: "Je zwei baugleiche Ventilatoren werden drückend (Push-Konfiguration) ... befestigt" [two identical fans are mounted in push configuration] | https://www.computerbase.de/artikel/kuehlung/radiatorluefter-vergleich-140-luefter-radiator.72888/ | independent-test |
| Quiet vs performance sizing | Quiet: thin core, 16 to 18 FPI, sub-800 rpm fans. Performance: thicker core or more slots, 1000 rpm and above | Vendor fan-speed targets; no single quiet/performance watt table found | Hardware Labs GTS/GTR pages; Alphacool HPE pages | see rows above | vendor-spec |
| Push vs pull vs push/pull, numeric gain | Not found in the accessible sources | No measured A/B/C test retrieved | Search of ComputerBase, Igor's Lab, Overclockers, Tom's Hardware | n/a | gap |

Sizing rule used by the vendor table: one 120 mm slot is rated 350 W (29.6 mm GTS)
and 500 W (54.7 mm GTR). These numbers have no delta-T. For a checker, use a
measured or derated value instead, see "safe rules".

## 3. CPU and GPU heat loads

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| NVIDIA RTX 5090 rated power | 575 W TGP | Founders Edition, total graphics power | Tom's Hardware: "Despite the 575W TGP (Total Graphics Power ...)" | https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review/8 | independent-test |
| RTX 5090 measured power | 572 W average | Cyberpunk 2077, 4K, RT Ultra | Tom's Hardware: "average power use at 4K with RT-ultra settings was 572W" | https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review/8 | independent-test |
| RTX 5090 measured power, second title | 560 W | A Quiet Place: The Road Ahead | Tom's Hardware: "chugging along at 560W of power draw on the RTX 5090 FE" | https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review/8 | independent-test |
| NVIDIA RTX 4090 rated power | 450 W TBP | Founders Edition | Tom's Hardware: "both cards have a 450W TBP" | https://www.tomshardware.com/reviews/nvidia-geforce-rtx-4090-review/8 | independent-test |
| RTX 4090 measured power | Just under 440 W in Metro Exodus; 460 to 470 W in FurMark | 4K Extreme Metro Exodus, 1440p FurMark, Powenetics inline | Tom's Hardware: "average just under 440W in Metro Exodus, and 460W-470W in FurMark" | https://www.tomshardware.com/reviews/nvidia-geforce-rtx-4090-review/8 | independent-test |
| AMD Ryzen 9 9950X rated power | 170 W TDP / 230 W PPT | Socket AM5 | Tom's Hardware: "the same 170/230W TDP rating" | https://www.tomshardware.com/pc-components/cpus/amd-ryzen-9-9950x-cpu-review/4 | independent-test |
| Ryzen 9 9950X measured package power | 194 W HandBrake x265; 200 W Prime95; 210 W Blender (PBO); 235 W Prime95 with AVX disabled (PBO) | Stock limits unless marked PBO | Tom's Hardware: "we recorded a peak of 194W in HandBrake x265 and 200W in the synthetic Prime95 ... 210W in the Blender Classroom render and 235W in Prime95 with AVX instructions disabled" | https://www.tomshardware.com/pc-components/cpus/amd-ryzen-9-9950x-cpu-review/4 | independent-test |
| Intel Core Ultra 9 285K power limits | PL1/PL2 250 W/250 W in the warrantied Performance profile; 250 W/295 W in the Extreme profile | ASUS ROG Maximus Z890 Hero, Intel Default Settings | Tom's Hardware: "the warrantied 'Performance' profile that sets PL1/PL2 to 250W/250W" | https://www.tomshardware.com/pc-components/cpus/intel-core-ultra-9-285k-cpu-review/4 | vendor-spec |
| Loop design must use measured power | RTX 4090 FurMark 460 to 470 W exceeds its 450 W TBP; 9950X PBO reaches 235 W against a 170 W TDP | Measured values above | Tom's Hardware | see rows above | engineering-textbook |

Do not size a loop from TDP alone. The measured values above exceed the nameplate
by up to 10% (RTX 4090 FurMark) and by 38% (9950X PBO Prime95). Add pump heat
(section 9) and any other blocks on the loop.

## 4. Water temperature targets and limits

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Maximum working temperature, radiator | 60 C | Alphacool HPE-30 and HPE-45 | Alphacool: "Maximale Arbeitstemperatur 60 °C" [maximum working temperature 60 C] | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | vendor-spec |
| Maximum working temperature, CPU block | 60 C | Alphacool Core 1 | Alphacool: "Maximale Arbeitstemperatur 60°C" | https://shop.alphacool.com/shop/cpu-wasserkuehlung/intel/13443-alphacool-core-1-black | vendor-spec |
| Radiator pressure test, Alphacool | 0.8 bar | HPE series | Alphacool: "Druck getestet 0,8 bar" [pressure tested 0.8 bar] | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | vendor-spec |
| Radiator pressure test, Watercool MO-RA IV | 5 bar | MO-RA IV 200 and 600, solid brass terminal | Watercool: "Pressure tested: 5 bar" | https://shop.watercool.de/MO-RA-IV-200-Black_1 | vendor-spec |
| Quiet delta-T | 10 C water-to-air | The measured 120 mm data in section 1 is at this delta | Overclockers test condition | https://www.overclockers.com/radiator-heat-dissipation-testing/ | independent-test |
| Performance delta-T | 5 to 7 C water-to-air | Common build target; no single vendor table found | Derived from linear heat rejection with delta-T | n/a | engineering-textbook |
| Ambient effect | Heat rejection falls as ambient rises for a fixed coolant temperature | Radiator heat flow is proportional to (coolant minus air) temperature difference | Engineering heat-exchanger relation; the 2004 test holds a fixed 10 C differential | https://www.overclockers.com/radiator-heat-dissipation-testing/ | engineering-textbook |
| PETG and acrylic softening points | Not found in a manufacturer document | No vendor temperature was retrieved for the tubing itself | Search of Alphacool PETG and PMMA product pages found material and length only | https://shop.alphacool.com/shop/hardtubes/petg-rohre/18512-alphacool-eisrohr-13/10mm-petg-hardtube-80cm-4er-set | gap |

The only hard limit found is 60 C, stated by Alphacool for its radiators and its
CPU block. Use 50 C continuous as the loop limit to keep 10 C margin.

## 5. Airflow, case pressure, dust

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| In-case radiator did not raise case temperature much | At most 1 C | About 100 W peltier load, radiator venting into the case, 2000-era parts | Overclockers: "I have not seen any marked elevation in case temps with the radiator venting into the case (at most 1 C)" | https://www.overclockers.com/radiator-shootout/ | independent-test |
| Top exhaust through a radiator heats other parts | No measured modern case test retrieved | Tom's Hardware and Gamers Nexus case tests were not usable (anti-bot or missing numbers) | n/a | n/a | gap |
| Positive vs negative pressure, dust rate | No measured rate retrieved | Vendor and forum advice only | n/a | n/a | gap |
| Fan pressure vs airflow | A radiator fan must produce more pressure than a free-standing case fan | "ein Radiatorlüfter einen höheren Druck erzeugen sollte als quasi freistehende Gehäuselüfter" | ComputerBase | https://www.computerbase.de/artikel/kuehlung/radiatorluefter-vergleich-140-luefter-radiator.72888/ | engineering-textbook |

Safe design without a measured dust test: put filtered intakes on the front and
bottom, use more intake than exhaust (positive pressure), and exhaust the top
radiator. This is standard practice, not a measured result in the sources above.

## 6. Radiator mounting

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Port count and layout | 4x G1/4 IN/OUT plus 1x G1/4 fill/drain port | HPE-30 and HPE-45, 120 mm | Alphacool: "Anschlüsse 4x G 1/4 IN/OUT & 1x Fill-/Drainport G 1/4" | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | vendor-spec |
| Fill/bleed port location | On the side opposite the main chambers | 2 ports per chamber; fill/bleed on the far side | Alphacool: "Auf der gegenüberliegenden Seite befindet sich ein Fill- oder Entlüftungsport" [on the opposite side is a fill or bleed port] | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | vendor-spec |
| Maximum port thread engagement | 5 mm | G1/4 ports | Alphacool: "max. 5 mm Gewindelänge" [max. 5 mm thread length] | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | vendor-spec |
| Screw protection | Plates under every fan and mount hole stop screws going too deep | HPE series | Alphacool: "Unter allen Montagebohrungen wurden dafür Schutzplatten platziert" [protection plates placed under all mounting holes] | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | vendor-spec |
| Fan thread and mounting | M3 fan threads; fans on one side or both sides | 120 mm, 25 mm fans | Alphacool: "Gewindegröße Lüftermontage M3", "1x einseitig / 2x beidseitig" | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | vendor-spec |
| Bleed at the high point | Put the fill/bleed port at the highest point of the radiator | Air rises; the port is the only air exit | Derived from the port function quoted above | https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator | engineering-textbook |
| Thickness clearance | Radiator 30 or 45 mm, fan 25 mm, plus port and cable space | Radiator plus one 25 mm fan is 55 or 70 mm; add clearance for G1/4 fittings and fan cables | Alphacool dimensions; Noctua 120x25 fan | see section 2 | computed |
| Fan hub clearance | Not found as a numeric vendor value | Check the case and fan frame drawing | n/a | n/a | gap |

## 7. Thermal paste and block mounting pressure

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Paste thickness, pressure or torque | No authoritative value retrieved | Alphacool manual has no pressure or torque figure in its text | Core 1 manual PDF | https://download.alphacool.com/manual/13443_Alphacool_Core_1_Black_Manual.pdf | gap |

Put all paste thickness, mounting pressure and screw torque claims in "do not assert".

## 8. Water blocks

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| CPU block jet plate | 3D jet plate; 0.4 mm fins, 0.4 mm fin spacing; 2x G1/4; 72 x 72 x 26.5 mm; 540 g | Alphacool Core 1, AM4/AM5, LGA 1700/1851 | Alphacool: "völlig neu entwickelten 3D-Jetplate", "Finnen Dicke 0,4mm", "Finnen Abstand 0,4mm" | https://shop.alphacool.com/shop/cpu-wasserkuehlung/intel/13443-alphacool-core-1-black | vendor-spec |
| CPU block inlet vs outlet direction | Not stated in the text of the Core 1 manual | Manual diagrams may show it; text does not | Core 1 manual PDF | https://download.alphacool.com/manual/13443_Alphacool_Core_1_Black_Manual.pdf | gap |
| Full-cover GPU block | Cools the RTX 4090 FE GPU and GDDR6X memory with dedicated pads; modular base plate; dual-layer inflow | Watercool HEATKILLER V PRO for RTX 4090 FE | Watercool: "heat conduction pads for the GDDR6X RAM", "modular high-performance base plate", "dual-layer inflow" | https://watercool.de/en/heatkiller-v-pro-cooler-for-nvidias-rtx-4090-founders-edition/ | vendor-spec |
| Full-cover vs universal | A full-cover block cools die plus memory (and normally VRM); a universal block cools only the die and needs separate sinks | General block construction; VRM not confirmed by the quote above | Engineering description of block types | n/a | engineering-textbook |
| VRM cooling, measured effect | No measured value retrieved | No VRM temperature test found | n/a | n/a | gap |

## 9. Coolant volume, pump heat, warm-up

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| MO-RA IV 200 fill volume | 0.81 L | 2x200 mm, 300 x 452 x 75 mm, 6.6 kg | Watercool: "Filling capacity: approx. 0,81 l", "External dimensions (L x W x H): 300 x 452 x 75mm" | https://shop.watercool.de/MO-RA-IV-200-Black_1 | vendor-spec |
| MO-RA IV 600 fill volume | 3 L | 9x200 mm, 700 x 662 x 75 mm, 15.9 kg | Watercool: "Filling capacity: approx. 3 l", "700 x 662 x 75mm", "approx. 15,9 kg" | https://shop.watercool.de/MO-RA-IV-600-Black_1 | vendor-spec |
| Pump maximum head | 3.7 m / 370 mbar | D5 NEXT, Laing D5 motor | Aqua Computer: "Maximum pump head: 3,7 m / 370 mbar" | https://shop.aquacomputer.de/Water-Cooling/Pumps-Accessories/Pumps/D5-NEXT-pump::3785.html | vendor-spec |
| Pump maximum input power | 65 W including fan and RGBpx outputs | D5 NEXT | Aqua Computer: "Maximum power consumption: 65 W" | https://shop.aquacomputer.de/Water-Cooling/Pumps-Accessories/Pumps/D5-NEXT-pump::3785.html | vendor-spec |
| Pump type sold by TitanRig | D5, PWM | Alphacool VPP Apex | TitanRig attributes: "Pump Type D5", "PWM Yes" | https://www.titanrig.com/alphacool-vpp-apex-pump.html | vendor-spec |
| Water specific heat | 4.18 kJ/(kg.K) | Liquid water near 25 C | Standard thermophysical value | n/a | standard |
| Warm-up rate, 1 L loop at 500 W | About 0.12 K/s, about 7.2 K/min | No radiator loss, no block mass; 500 W / (1 kg x 4180 J/kg.K) | Computed from the standard specific heat | n/a | computed |
| Warm-up rate, 3 L loop at 500 W | About 0.04 K/s, about 2.4 K/min | Same assumptions | Computed | n/a | computed |

Loop volume changes warm-up time, not steady-state temperature. At steady state
the radiator rejects the same watts whatever the loop holds. A large external
radiator such as the MO-RA IV 600 adds 3 L and slows warm-up by about 3x versus
a 1 L loop, but it does not lower the final water temperature by itself.

## 10. TitanRig product data

| Fact | Value | Conditions | Source | URL | Type |
|---|---|---|---|---|---|
| Alphacool HPE-30 120, retailer data | 30 mm, 18 FPI, 5x G1/4 ports, 120 mm single fan | TitanRig attribute table | TitanRig: "Radiator Thickness 30mm", "Fins Per Inch (FPI) 18", "Number of G 1/4\" Ports 5" | https://www.titanrig.com/alphacool-nexxxos-hpe-30-full-copper-120mm-radiator-black.html | vendor-spec |
| Alphacool HPE-45 120, retailer data | 45 mm, 16 FPI, 5x G1/4 ports | TitanRig attribute table | TitanRig: "Radiator Thickness 45mm", "Fins Per Inch (FPI) 16" | https://www.titanrig.com/alphacool-nexxxos-hpe-45-full-copper-120mm-radiator-black.html | vendor-spec |
| Watercool HEATKILLER EPDM tubing | 10 mm ID, 13 mm OD, 3 m length, EPDM | Soft tubing | TitanRig: "10mm ID - 13mm OD (3/8\" ID - 1/2\" OD)", "Length 3 Meters", "EPDM" | https://www.titanrig.com/watercool-heatkiller-epdm-tubing-1310-id38-3-meters.html | vendor-spec |
| EK-Quantum Torque HDC-12 fitting | For 12 mm OD rigid tubing | Compression fitting | TitanRig: "Tubing Size 12mm OD", product name "HDC-12 ... 12mm OD" | https://www.titanrig.com/ekwb-ek-quantum-torque-hdc-12-compression-fitting-for-ekwb-rigid-tubing-12mm-od.html | vendor-spec |
| Alphacool VPP Apex pump | D5 type, PWM | Pump only, no top | TitanRig attributes | https://www.titanrig.com/alphacool-vpp-apex-pump.html | vendor-spec |
| Watercool MO-RA IV 200 radiator, retailer data | 2x200 mm, series MO-RA IV | TitanRig attributes | TitanRig: "Radiator Size 400 (200mm x 2)", "Product Series MO-RA IV" | https://www.titanrig.com/watercool-mo-ra-iv-200-radiator-2x200mm.html | vendor-spec |

## Safe rules a checker can enforce

Each rule has a margin over the cited value. Values are for one 120 mm slot unless stated.

1. Heat load: sum measured package/board power, not TDP. Add 65 W for a D5 pump at
   full power. Require the radiator load to be at most 0.6x the vendor "capacity"
   (for example 210 W per 120GTS against 350 W), or at most 120 W per 120x30 slot
   at a 10 C delta. This keeps a margin over both the 160 W measured point and the
   350 W vendor ceiling.
2. Delta-T: target 10 C water-to-air for quiet, 5 to 7 C for performance. Reject a
   design above 15 C. Scale capacity linearly with delta-T and state that it is a
   computed estimate.
3. Coolant limit: warn above 50 C, error above 55 C. Hard component limit is 60 C
   (Alphacool radiator and CPU block). Keep 10 C margin below 60 C.
4. Fan: for a 45 mm or high-FPI core, require a fan rated at least 2.0 mm H2O
   (Noctua NF-A12x25 gives 2.34 mm H2O at 2000 rpm and 1.65 mm H2O with LNA).
   Below 2.0 mm H2O, cap the claimed capacity at the thin-core value.
5. Pressure: one D5 gives 3.7 m maximum head. Require the estimated loop pressure
   drop at target flow to be at most 1.8 m (about 50% of shut-off head).
6. Mounting: fill/bleed port at the highest point. Screw engagement into G1/4
   ports at most 5 mm. Fan screws M3, with the radiator's protection plates.
7. Fit: radiator thickness plus 25 mm fan plus 10 mm clearance. Tube OD must equal
   fitting size (13 mm OD EPDM with a 13 mm fitting; 12 mm rigid with HDC-12).
8. Volume: use the fill volume from the datasheet (0.81 L for MO-RA IV 200, 3 L
   for MO-RA IV 600) and report warm-up time at 4.18 kJ/(kg.K), never as a
   steady-state temperature change.

## Do not assert

- Measured watts for 120x25, 120x30 and 120x45 at 800/1200/1800 RPM and 5/10/15 C.
  No single source gives this grid. Only one 10 C measured point (160 to 180 W for
  an old 120 mm Black Ice) and vendor capacity numbers without delta-T were found.
- That a vendor "capacity" (350 W GTS, 500 W GTR) is watts at 10 C or at any stated
  fan speed. The pages do not state a delta-T or RPM.
- That higher coolant flow always raises heat rejection. The 2004 test measured a
  10 to 20% decrease at higher flow.
- PETG or acrylic softening temperatures. No manufacturer value was retrieved.
  Only the 60 C component limit is sourced.
- Push vs pull vs push/pull numeric differences. No measured comparison was found.
- Thermal paste thickness, mounting pressure or screw torque. No authoritative
  value was retrieved.
- That a top-exhaust radiator raises other component temperatures by a stated
  amount. Only one old observation of at most 1 C at about 100 W was found.
- Positive vs negative case pressure dust rates. No measured rate was found.
- VRM temperature improvement from a full-cover GPU block. The Watercool page
  confirms GPU and GDDR6X cooling, not VRM.
- CPU block inlet/outlet direction for the Alphacool Core 1. The manual text does
  not state it.
- Fan hub clearance in millimetres. No vendor value was found.
- A "typical" loop volume. Only two radiator fill volumes were sourced.
