# PC water cooling: real CAD sources and what may ship

Checked 2026-12-07. This list separates a real downloadable model from a PDF drawing and from a vendor wattage
table. Replicator can use a vendor file locally for reference. It must not ship a vendor file inside the executable
or the repository unless the licence allows redistribution.

| Source | Login | Formats | Licence | Bundle in Replicator? | Notes |
|---|---|---|---|---|---|
| [Alphacool 3D Center](https://3dcenter.alphacool.com/) | No | STEP, STL | Vendor copyright, no public redistribution licence | No, user download only | Real blocks, radiators, fittings, pumps and reservoirs. Check critical dimensions against the retail drawing; one forum report shows a Core 1 STEP height mismatch. |
| [McMaster-Carr](https://www.mcmaster.com/) | No for a single file | STEP, SLDPRT, X_T, IGES, SAT, DWG | Proprietary terms forbid passing models to third parties | No | Fasteners, O-rings, barbs and fittings. Generate standard hardware parametrically instead. |
| [Noctua 3D CAD](https://www.noctua.at/en/3d-cad-models) | No | STEP | Vendor terms, no redistribution; no CFD or printing | No, user download only | Mounting holes and outer envelope are useful. The impeller is deliberately simplified. |
| [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources) | No | GLB, STL, OBJ, BLEND | US Government public domain, check per-folder notices | Yes, with attribution | Meshes, not B-Rep. Useful for sample fixtures. Do not imply NASA endorsement. |
| [cobanov/mini-pc-case](https://github.com/cobanov/mini-pc-case) | No | STL, configurator source | MIT | Yes, keep the MIT notice | A real open mini-PC case project. |
| [Varghese-Alen/sheet-metal-pc-case](https://github.com/Varghese-Alen/sheet-metal-pc-case) | No | STEP | CERN-OHL-P-2.0 claimed, not verified live on 2026-12-07 | Hold until the licence file is checked | Clone and inspect the commit before bundling. |
| [Framework-Laptop-13](https://github.com/FrameworkComputer/Framework-Laptop-13) | No | STEP, STL, PDF schematics | CC-BY-4.0 | Yes, with attribution, remove trademark logos | The PDF schematics are not CAD. Only the STEP and STL directories count as models. |
| GrabCAD | Account required | STEP, IGES, SLDPRT, STL, F3D | Per-upload terms, often non-commercial | No | Quality varies. Many models are reverse-engineered vendor shapes. |
| Printables, Thingiverse | No for direct files | STL, 3MF, sometimes STEP | Per-model licence | Only CC0, CC-BY, MIT, BSD or Apache-2.0, never NC, ND or copyleft into a proprietary bundle | Check that the uploader made the geometry and did not re-upload a vendor file. |
| EKWB, Watercool, Hardware Labs, Bitspower, Koolance, Titan Rig, Optimus | No public CAD portal found | PDF drawings or catalogues | All rights reserved | No | A PDF drawing is not a CAD model. Do not call a catalogue dimension CAD. |

## What Replicator may claim

- It may say that a part was built from cited dimensions and a named source.
- It may say that a vendor STEP file was downloaded by the user and imported locally.
- It must not say that a generated part is a vendor CAD model, or that a vendor file is included, unless the licence
  above allows it.
- The bundled sample files use open or generated geometry only.

## Practical import order

1. Open the vendor STEP or STL the user downloaded.
2. Import it with the normal route and measure the critical dimensions.
3. Use the measured geometry as a reference for the generated part.
4. Keep the vendor file in the user's project folder, outside the install directory and outside the repository.
