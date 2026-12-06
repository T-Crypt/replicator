---
title: Design rules for FDM 3D printing
keywords: fdm, printability, print in place, design for printing, overhang, supports, bridging, wall thickness, print in place, pla, petg, filament
---
Limits a printed part must respect (FDM, 0.4 mm nozzle):
- Walls: every printer handles 0.8 mm and thicker. Thinner walls fail or print as a single weak line.
- Overhangs: up to 45 degrees from vertical prints without support (each layer then rests on half of the one below). Steeper faces need support or a new orientation.
- Bridges: under 5 mm span prints clean; longer bridges sag or need support.
- Vertical pins under 5 mm diameter print as perimeters only and snap off easily; make pins at least 5 mm or print them lying down.
- Vertical holes print undersized: add about 0.2 mm, or print small and drill.
- The first layer flares (elephant's foot): put a 45 degree chamfer on edges that touch the bed when fit matters.
- Moving parts printed in place need a gap between them, about 0.3 to 0.5 mm on a tuned printer (state it as assumed and test-print it).

Orientation: lay the largest flat face on the bed, keep overhangs under 45 degrees, and put layer lines across the load, not along it (parts split between layers).

Replicator measures these: `tools.printcheck` reports overhang area, thin walls and small features per part against these limits.

Sources: Protolabs Network (hubs.com) FDM design guide and key design considerations; allowance from forgent3d.com (fetched 2026-12-05).
