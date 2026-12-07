# PC water-cooling and engineering CAD sources

Checked 2026-12-07 with `firecrawl {call: "web_scrape"}`. A row marked "blocked" means the page exists in the search index but the site's anti-bot layer stopped the scrape; the row says what was and was not seen. No direct file URL is written unless it was fetched.

Key finding: among the cooling vendors checked, only Alphacool and Noctua publish official 3D CAD without a login. Watercool, Hardware Labs, Bitspower and Koolance publish dimensioned PDF drawings or catalogues, not STEP. EKWB has no public CAD portal. The redistributable sources are NASA, Wikimedia Commons and three licensed GitHub projects.

## 1. Cooling vendors

| Vendor / site | Part families | Formats | URL | Login or request | Licence / terms | Check |
|---|---|---|---|---|---|---|
| Alphacool 3D Center | GPU and CPU blocks, fittings, pumps, reservoirs, radiators; product-indexed viewer | STP (button text "Download Model (.STP)"), STL | https://3dcenter.alphacool.com/ ; block example https://3dcenter.alphacool.com/view.php?product=10270 ; radiator example https://3dcenter.alphacool.com/view.php?product=14199 ; STL example https://3dcenter.alphacool.com/stl/14351_0.stl | No | No model licence shown. The "Lizenzen/Licenses" text covers the viewer software (MIT/Apache), not the CAD. Treat as reference; ask before redistribution. | HTTP 200; STP button and STL file seen |
| Alphacool Download Center | Datasheets and manuals, no 3D CAD | PDF | https://download.alphacool.com/ | No | Vendor documents; normal copyright | HTTP 200 |
| Watercool | HEATKILLER blocks, MO-RA radiators, HTFX and other parts | 2D PDF drawings only. No STEP found in the public CAD folder. | https://watercool.de/assembly-instructions/ ; example https://shop.watercool.de/mediafiles/CAD/MO_RA3_420.PDF | No | Page says it provides "CAD drawings from our knowledgebase". These are dimensioned drawings, not solid models. No redistribution licence stated. | HTTP 200; drawing text and dimensions read |
| Hardware Labs | Nemesis GTS/GTR/GTX and SR2 radiators | 2D PDF mounting drawings. No STEP found. | https://hardwarelabs.com/nemesis-gtr-120/ ; example https://hardwarelabs.com/wp-content/uploads/2024/11/N120GTS_MountingDiagram.pdf | No | Drawing for reference; no redistribution licence stated. | HTTP 200; PDF dimensions read |
| EKWB | Quantum blocks, radiators, fittings, pumps, reservoirs | No official CAD found. Product pages carry specifications and manuals. Community models are on GrabCAD. | https://www.ekwb.com/ ; product example https://www.ekwb.com/shop/ek-quantum-vector-rtx-re-d-rgb-nickel-plexi | None for official CAD | No official CAD licence, because no official CAD was found. | Blocked by Cloudflare on every `ekwb.com` URL. Product page is live in the search index; content not scraped. Searches for an EK download centre returned manuals and community GrabCAD pages, not vendor CAD. |
| Noctua | Fans and CPU coolers | STEP 3D CAD per product (official page says "3D CAD models"; release coverage reports STEP); 2D datasheets | https://noctua.at/en/3d-cad-models ; downloads https://noctua.at/en/support/downloads | No | "provided solely for reference, visualisation, and integration purposes" and may not be used for manufacture or reproduction. "certain features – such as fan impeller geometries – have been slightly modified". | HTTP 200; disclaimer read. Later re-checks hit the anti-bot limit. |
| Arctic, be quiet!, Corsair | Fans and CPU coolers | No official 3D CAD found. Manuals and datasheets only; community models on GrabCAD. | https://www.arctic.de/en/ ; https://www.bequiet.com/en-us/a/tools/downloads ; https://www.corsair.com/ | n/a | Community uploader licence per model; not vendor CAD. | Arctic and be quiet pages HTTP 200; no CAD link. Corsair downloads URL returned 404, so only the home page is claimed. |
| Bitspower | Fittings, blocks, reservoirs | No 3D CAD. Fitting catalogue PDF with dimensions; installation guides. | https://bitspower.com/ ; catalogue https://shop.bitspower.com/image/Catalog(fitting)20200706.pdf | No | Catalogue and guides are reference documents; no CAD licence. | HTTP 200; catalogue text read |
| Optimus | CPU/GPU blocks, reservoirs | No CAD or dimension drawing found on product pages | https://optimuspc.com/ | n/a | n/a | HTTP 200; no CAD, STEP or download link in page text |
| Koolance | Quick disconnects, blocks, CDUs, chillers | No 3D CAD found. Product pages give specification tables. | https://www.koolance.com/ ; example https://www.koolance.com/qd3-msg4-bk-quick-disconnect-no-spill-coupling-male-threaded-g-1-4-black | No | Specification tables are reference only; no CAD licence. | HTTP 200; no CAD link in page text |
| Barrow | Fittings, radiators, pump/reservoir combos | No official CAD found. Community models on GrabCAD and 3D Warehouse. | No official CAD page found | n/a | Community uploader licence per model; not vendor CAD. | No official page to check |
| Titan Rig | Retailer for EKWB, Alphacool, Bitspower and others | No CAD or drawing links on the product page checked. Specification text only. | https://www.titanrig.com/ ; example https://www.titanrig.com/ekwb-ek-loop-d5-g3-pwm-pump.html | n/a | Retailer terms; it is not a CAD publisher. | HTTP 200; zero CAD/STEP/PDF links in that page HTML |

## 2. General engineering libraries

| Site | Families | Formats | URL | Login or request | Licence / terms | Check |
|---|---|---|---|---|---|---|
| McMaster-Carr | Fasteners, fittings, tubing, fans, hardware; over 700,000 parts | STEP, SLDPRT, Parasolid X_T, 2D drawings | https://www.mcmaster.com/cad-models/ | No | Proprietary site terms; no open licence. Treat the CAD as design-use reference and do not redistribute it as a library. | HTTP 200; quote: "STEP, SLDPRT, and Parasolid (.X_T) files" |
| GrabCAD | Community models, including EKWB, Bitspower, Barrow and Noctua parts | STEP, IGES, SolidWorks and other native formats | https://grabcad.com/library/tag/watercooling | Free account | Uploader licence per model. Not vendor-endorsed. | Blocked by anti-bot. Page is live in the search index; quote: "Join the GrabCAD Community today to gain access and download!" |
| NASA 3D Resources | Spacecraft, rockets, engines, telescopes; some printable | GLB (257 in the mirror), STL (342), 3DS, FBX, Blend. No STEP. | https://science.nasa.gov/3d-resources/ ; mirror https://github.com/nasa/NASA-3D-Resources | No | "These assets are free and without copyright." NASA media guidelines: content "generally are not subject to copyright in the United States"; NASA insignia and logotype are excluded. | HTTP 200; GitHub tree counted by extension |
| TraceParts | Supplier catalogues: fittings, fans, mechanical hardware | STEP, IGES, STL, DWG, native CAD | https://www.traceparts.com/en | Free registration | Quote: "engineers and designers first need to register on TraceParts.com before they can enjoy completely free access". Supplier terms apply. | HTTP 200; FAQ quote read |
| PARTcommunity | Supplier catalogues: mechanical and fluid components | STEP, IGES, native CAD | https://www.partcommunity.com/3d-cad-models/ | Registration; business email requested | Registration article: "Please only use a BUSINESS e-mail". Supplier terms apply. | HTTP 200; registration article read |
| Printables | Hobby water blocks, cases, brackets | STL, 3MF, sometimes STEP | https://www.printables.com/ | Account | No single licence: each uploader picks a Creative Commons licence or none. Many are non-commercial. | Blocked by anti-bot; licence is per model |
| Thingiverse | Hobby water blocks, mounts, cases | STL | https://www.thingiverse.com/ | Account (varies by flow) | No single licence: per-model Creative Commons, or no licence stated. Many restrict commercial use. | Blocked by anti-bot; licence is per model |
| Wikimedia Commons | Spacecraft and object models, including STL | STL | https://commons.wikimedia.org/wiki/Category:3D_models ; example https://commons.wikimedia.org/wiki/File:Cassini_3D_Model.stl | No | Per-file licence. The Cassini file is public domain. Check each file before reuse. | HTTP 200; public-domain label read |

## 3. Open-source CAD on GitHub

Only repositories with a licence are listed. Four other candidates had no licence file and are excluded: `Dolfost/pccase`, `MartinStudiosDev/External-PC-Radiator-Solution`, `DCentralTech/BM1397-Hashboard`, `3DPrintingMods/KIC_Steppers_Motors`.

| Repository | Content | Formats | URL | Licence | Check |
|---|---|---|---|---|---|
| cobanov/mini-pc-case | 9.7 L mATX case, parametric FreeCAD build, printable parts | STEP and STL per part (`stl/` folder) | https://github.com/cobanov/mini-pc-case | MIT | HTTP 200; licence API says MIT |
| Varghese-Alen/sheet-metal-pc-case | Sheet-metal PC case, assembly and flat parts, BOM | STEP (`engineering/CAD/`) | https://github.com/Varghese-Alen/sheet-metal-pc-case | CERN-OHL-P-2.0 | HTTP 200; licence API |
| FrameworkComputer/Framework-Laptop-13 | Laptop enclosure and module CAD, useful for case and connector reference | STP | https://github.com/FrameworkComputer/Framework-Laptop-13 | CC-BY-4.0 | HTTP 200; licence API |

## 4. Ready to import now

Direct public STEP/STL/GLB, no login.

| Source | Format | What to import | Note |
|---|---|---|---|
| Alphacool 3D Center | STP, STL | Blocks, fittings, pumps, reservoirs, radiators | Best vendor source. No model licence shown. |
| Noctua | STEP | Fans and coolers | Impeller is modified. No printing or performance simulation. |
| McMaster-Carr | STEP, SLDPRT, X_T | Fasteners, fittings, tubing, fans | Reference models, not manufacturer production CAD. |
| NASA 3D Resources | GLB, STL, 3DS | Rocket and spacecraft parts | Public domain, attribution requested. |
| Wikimedia Commons | STL | Spacecraft and object models | Per-file licence; check each file. |
| cobanov/mini-pc-case | STEP, STL | PC case parts | MIT. Redistributable. |
| Varghese-Alen/sheet-metal-pc-case | STEP | Sheet-metal case | CERN-OHL-P-2.0. Redistributable. |
| FrameworkComputer/Framework-Laptop-13 | STP | Laptop enclosure reference | CC-BY-4.0, attribution required. |

No source checked offered DXF. Only NASA offered GLB in this pass. For 2D cooling data, the vendors publish PDF drawings, not DXF.

## 5. Needs an account or request

| Source | Why | Route |
|---|---|---|
| GrabCAD | Free account required to download | Register, then download the model page |
| TraceParts | Free registration required | Register on traceparts.com |
| PARTcommunity | Registration, business email requested | Register on the portal |
| Printables | Account required for download | Sign in |
| Thingiverse | Account required in most flows | Sign in |

EKWB, Bitspower, Optimus, Koolance and Barrow have no public CAD to request through an account. A support request may get a drawing, but none was confirmed.

## 6. Do not claim

- EKWB official CAD. None public. GrabCAD models are community measurements.
- Watercool STEP. Only 2D PDF drawings were found.
- Hardware Labs STEP. Only 2D PDF mounting drawings were found.
- Bitspower CAD. Only a dimensioned fitting catalogue and guides.
- Koolance CAD. Only specifications and some diagram PDFs.
- Optimus CAD. No CAD or drawing link found.
- Titan Rig CAD. It is a retailer; its pages had zero CAD links.
- Barrow official CAD. Community models only.
- Noctua CAD as production or printable geometry. The impeller is deliberately modified, and the disclaimer forbids manufacture and 3D printing.
- GrabCAD or Printables models as vendor CAD. They are community or hobby models with per-model licences.
- McMaster models as manufacturer production CAD. They are McMaster-built reference models.

## 7. Recommended order for Replicator

1. Alphacool 3D Center. Direct STP with no login and the widest cooling family coverage. Proves the vendor-CAD path end to end.
2. McMaster-Carr. STEP and an API, no login, covers the generic hardware lane that every build needs.
3. Noctua. Official STEP fans, no login, and a clear written limit that Replicator must display.
4. NASA 3D Resources. GLB and STL, public domain, covers the rocket and space lane with a clean licence.
5. GitHub open hardware, starting with `cobanov/mini-pc-case` (MIT) and `Varghese-Alen/sheet-metal-pc-case` (CERN-OHL-P-2.0). Real STEP files with licences that allow redistribution.

Why this order: each step adds a format Replicator already imports (STEP, STL, GLB), needs no account, and has a known licence. Cooling vendors with PDF-only data come after the direct sources, because they need a drawing-to-solid step that Replicator does not have.

## 8. Main licensing blocker

No cooling vendor grants redistribution of its CAD. Alphacool shows no model licence, Watercool and Hardware Labs publish reference drawings, and Noctua forbids manufacture and printing. Only NASA, Wikimedia Commons and the three licensed GitHub repositories can be committed to the repository or shipped with the app. Vendor files can be used locally for design and reference, but Replicator must not bundle them or describe them as open data.
