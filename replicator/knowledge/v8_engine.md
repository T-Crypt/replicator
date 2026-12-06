---
title: Piston engine (V8 and inline)
keywords: v8, cross plane, flat plane crank, v6, v12, piston engine, car engine, engine block, crankshaft, cylinder head, inline four, straight six, internal combustion, motorcycle engine, four-stroke, boxer engine
---
Orientation: crankshaft along Z (front +Z), Y up. Each bank is a row of cylinders tilted from vertical; a 90 degree V8 tilts each bank 45 degrees, so give a bank's `cylinder` and `tube` ops "rotate": [0, 0, 45] or [0, 0, -45] after placing them on the bank axis.

Reference numbers (a 5.7 l small-block V8, the shape most people picture):
- Bore 101.6 mm, stroke 89 mm (crank throw 44.5 mm), connecting rod 145 mm centre to centre, compression ratio about 10.
- Bank angle 90 degrees. Two rods share each crank pin, so the left bank sits about 11 mm forward of the right one.
- Cylinder pitch along the crank about 112 mm; four crank pins at about +168, +56, -56, -168 mm from the block centre.
- Deck height (crank axis to the top of the block) about 226 mm. The piston pin at top dead centre is throw + rod = 189.5 mm up the bank axis.
- Cross-plane crank: pins at 45, 135, -45 and 225 degrees. Firing order 1-8-4-3-6-5-7-2, one cylinder every 90 degrees of crank. Odd cylinders on the left bank, 1 at the front.
- Valves: about 10.5 mm lift; each valve opens for about 240 degrees of the 720 degree cycle.

Parts, inside out: crankshaft with counterweights opposite each pin, rods, pistons (crown, ring lands, skirt), cylinder liners, block with a V valley (the intake manifold sits in it), two cylinder heads with valve covers on top, oil pan under the crank, timing cover and harmonic balancer at the front, flywheel or flexplate at the back, exhaust manifolds on the outside of each head.

Proportions: a whole small-block V8 is about 700 mm long, 650 mm wide and 700 mm tall with its manifolds. Pistons and liners are hidden inside the block: make the block a hollow `shell` or `tube` set so a section cut shows them. An inline four is the same bank upright, about 90 mm pitch.

Materials: cast iron or aluminium block and heads, forged steel crank and rods, aluminium pistons, black painted or chrome valve covers.
