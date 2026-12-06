---
title: Metric screws, clearance holes, tapped holes and heat-set inserts
keywords: screw, screws, bolt, bolts, fastener, fasteners, clearance hole, tapped hole, tap drill, heat set insert, threaded insert, standoff, screw boss, m2, m3, m4, m5, m6, m8
---
Use the `hole` op: give `size` (M2 to M12) and `fit`; the op computes the diameter from these tables. Do not type a hole diameter yourself.

ISO 273 clearance holes, mm (fine = close, medium = normal, coarse = loose):
M2 2.2 / 2.4 / 2.6. M2.5 2.7 / 2.9 / 3.1. M3 3.2 / 3.4 / 3.6. M4 4.3 / 4.5 / 4.8. M5 5.3 / 5.5 / 5.8. M6 6.4 / 6.6 / 7.0. M8 8.4 / 9.0 / 10.0. M10 10.5 / 11.0 / 12.0. M12 13.0 / 13.5 / 14.5.
Pick medium unless the screws also locate the part (fine) or several holes must line up with something fixed (coarse).

Tap drills for coarse threads, mm: M3x0.5 2.5, M4x0.7 3.3, M5x0.8 4.2, M6x1.0 5.0, M8x1.25 6.8, M10x1.5 8.5, M12x1.75 10.2. An M6 tap drill (5.0) is not an M6 clearance hole (6.6): do not mix them up.

3D printed holes come out small. Add about 0.2 mm to a printed clearance hole (a starting value, not a standard: calibrate the printer), or use the coarse series.

Heat-set inserts (CNC Kitchen standard length; use the table of the insert actually bought): hole diameter, insert length, minimum wall:
M2 3.2, 3.0, 1.3. M3 4.0, 5.7, 1.6. M4 5.7, 8.1, 2.1. M5 6.5, 9.5, 2.6. M6 8.1, 12.7, 3.3.
Blind depth is at least the insert length plus 1 mm. A boss is the insert's knurl diameter plus about 1.2 mm a side (M3: 7 mm outside).

Sources: ISO 273 and tap drills from isocnc.com clearance-hole and thread-size charts; inserts and the printed allowance from forgent3d.com's clearance-hole chart (fetched 2026-12-05).
