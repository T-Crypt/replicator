# Reference

The tables behind the workshop. This page takes its tables from the kernel and its op table; `python -c "from replicator.llm import client; print(client.op_reference())"` prints the live list.

## BuildProgram

One JSON document is the whole model. Operations run in order; placement applies last. Coordinates are Y-up, right-handed, in the program's units (millimetres by default).

```json
{
  "version": 1, "name": "Mounting bracket", "units": "mm",
  "materials": {"aluminium": {"base_color": [0.8, 0.81, 0.83], "metalness": 1.0, "roughness": 0.45}},
  "ops": [
    {"id": "plate", "op": "box", "label": "Plate", "material": "aluminium", "params": {"size": [80, 5, 40]}},
    {"id": "holes", "op": "hole", "input": "plate", "label": "Bolt holes",
     "params": {"size": "M5", "fit": "normal", "at": [[-30, 0, 0], [30, 0, 0]]}}
  ]
}
```

- `component` groups operations into a part that the object list, checks, mass, explode and Blender collections all use.
- An op consumed by a later op disappears; only leaves are visible.
- Axisymmetric ops (`cylinder`, `tube`, `torus`, `nozzle`, `rotor`, `revolve`) spin around Y. On a body lying along Z, give them `"rotate": [90, 0, 0]`.
- A saved program lives in `<name>.replicator/program.json` with `history/NNNN.json`, one file per version.

## Operations

16 primitives and builders, 7 modifiers, 3 combiners, and one recipe. Modifiers take one input; combiners take two or more.

| Op | Required | What it builds |
|---|---|---|
| `box` | `size` | Rectangular block |
| `cylinder` | `height`, `radius` | Cylinder, optionally tapered with `radius_top` |
| `sphere` | `radius` | Sphere |
| `torus` | `major_radius`, `minor_radius` | Ring |
| `capsule` | `height`, `radius` | Cylinder with round ends |
| `extrude` | `height`, `points` | Profile pulled up, with optional holes, twist and top scale |
| `revolve` | `points` | Profile spun around Y, full or by degrees |
| `loft` | `sections` | Surface through a list of cross-sections |
| `pipe` | `path`, `radius` | Tube along a 3D path |
| `helix` | `pitch`, `radius`, `turns`, `wire_radius` | Coil |
| `gear` | `module`, `teeth`, `thickness` | Involute gear, optional bore and pressure angle |
| `tube` | `height`, `radius`, `wall` | Hollow cylinder |
| `nozzle` | `throat_radius`, `expansion_ratio` | Rao bell: chamber, throat and bell from the formula |
| `rotor` | `hub_radius`, `tip_radius`, `chord` | Bladed rotor, optional twist, pitch and blade count |
| `grille` | `size`, `hole_size` | Perforated panel |
| `wing` | `root_chord`, `span` | NACA-section wing, optional sweep, dihedral and tip chord |
| `transform` | none | Move, rotate and scale one input |
| `array` | `count`, `mode` | Linear, radial or mirrored copies |
| `smooth` | none | Subdivide, keeping sharp edges above an angle |
| `round` | `radius` | Round edges; features thinner than twice the radius vanish |
| `shell` | `thickness` | Hollow a solid with an even wall |
| `deform` | `mode`, `amount` | Bend, twist or taper |
| `hole` | `size`, `at` | ISO 273 clearance, tap drill or heat-set insert, at points or a grid |
| `boolean` | `mode` | Union, difference or intersection of two or more inputs |
| `hull` | none | Convex hull of the inputs |
| `group` | none | Group inputs without combining their geometry |
| `recipe` | `recipe` | Expands into ordinary ops at check time |

The one recipe, `print_in_place_hinge`, takes `length` and optional `leaf_width` (15), `thickness` (3), `clearance` (0.4) and `knuckles` (5).

## Materials

47 presets in six groups. A preset id that names a substance in the density table gets a computed mass; the status bar flags any other mass.

| Group | Preset ids |
|---|---|
| Aerospace | `titanium_ti6al4v`, `titanium_blasted`, `titanium_heat_tint`, `inconel_718`, `inconel_heat`, `aluminium_7075_black`, `aluminium_7075`, `steel_maraging`, `tungsten`, `carbon_cfrp_twill`, `peek`, `kevlar`, `tps_tile`, `steel_cerakote_black`, `steel_cerakote_fde` |
| Metal | `steel`, `brushed_aluminium`, `chrome`, `titanium`, `gunmetal`, `cast_iron`, `copper`, `brass`, `gold`, `anodised_blue`, `anodised_red` |
| Polymer | `abs_white`, `abs_black`, `rubber`, `carbon_fibre`, `ceramic`, `clay` |
| Paint | `paint_orange`, `paint_red`, `paint_yellow`, `paint_green`, `paint_blue`, `paint_white` |
| Glass | `glass_clear`, `glass_smoked`, `glass_frosted`, `polycarbonate_clear`, `acrylic_tinted_blue` |
| Glow | `glow_holo`, `glow_ember`, `glow_plasma`, `glow_reactor` |

A material entry carries `base_color` (linear RGB), `metalness`, `roughness`, and optional `clearcoat`. Glass presets also carry transmission and thickness. GLB export writes the PBR values; clear coat is a live-view and Cycles feature only.

## Import formats

24 extensions, four routes. Archives unpack into a new folder with path, size and count checks. Replicator never executes them.

| Route | Extensions |
|---|---|
| Mesh | `.glb .gltf .obj .ply .stl .3mf .off .dae` |
| CAD | `.step .stp .iges .igs .3dxml .abc` |
| Blender | `.blend .fbx .usd .usda .usdc .usdz` |
| Archive | `.zip .tar .tgz .gz` |

The importer treats STL and 3MF as Z-up. The importer normalises everything to Y-up and millimetres.

## Exports

| Format | Contents |
|---|---|
| STEP | Faceted solids, one per connected lump, cavities as voids |
| STL | One mesh, print orientation |
| 3MF | One object per part |
| GLB, OBJ | Triangle meshes with PBR materials |
| DXF | Drawing views at 1:1, layers OUTLINE, EDGES, SECTION, DIMS, TEXT |
| URDF, MJCF | One link per part, mass and inertia from the solid, links fixed to a base |
| Drawing sheet | A3 SVG and PNG: third-angle views, section, dimensions, callouts, parts list |
| Blender | One collection per component, objects named by label, `replicator_id` and `replicator_component` properties |

## Command-line tools

| Command | Notes |
|---|---|
| `python -m tools.check program.json` | Exit 1 on a blocking issue |
| `python -m tools.printcheck program.json --scale 0.1 [--json]` | Overhang, wall p05 and minimum, smallest feature |
| `python -m tools.print_job program.json [--scale] [--slicer] [--settings] [--filament] [--price-per-kg] [--rate-per-hour] [--dry-run]` | OrcaSlicer on the CPU |
| `python -m tools.review program.json --out sheet.png` | Six labelled views of the real window |
| `python -m tools.sheet program.json` | The A3 sheet |
| `python -m tools.bench run --engine local --task all --seed 13 --trials 3` | Seeded benchmark |
| `python -m tools.bench gate` | Exit 1 on a regression |
| `python -m tools.corpus export programs/` | JSONL corpus; `verify` rebuilds every row |
| `python -m replicator.app program.json --software --shot out.png [--mode] [--step] [--size] [--cue]` | One frame for checks |

## MCP tools

`replicator-mcp` serves these over stdio. The server validates and builds every write before it reaches the file.

| Tool | Purpose |
|---|---|
| `op_reference` | The operation vocabulary from the kernel's table |
| `read_program` | Read a program file |
| `write_program` | Create or replace a program |
| `patch_program` | Apply an RFC 6902 JSON Patch |
| `build_report` | Size, mass, components and every check, whole build or to step *k* |
| `export` | STEP, STL, 3MF, GLB, OBJ, DXF, URDF or MJCF |
| `drawing_sheet` | The A3 sheet as SVG and PNG |
| `specify` | A new program from a sentence |
| `engines` | Which endpoints can write a program |
| `reverse` | A mesh into a program with its evidence ledger |
| `printers` | Known beds and saved profiles |
| `fit_check` | Fit and orientation against a bed |
| `scale_for_printer` | A scaled copy that fits |

`REPLICATOR_MCP_ROOT` confines every tool to one folder. The server keeps the previous file as `<name>.prev.json`; a window with the file open reloads it and keeps one undo step.

## Environment

| Variable | Default | Effect |
|---|---|---|
| `REPLICATOR_LLM_URL` | `http://127.0.0.1:8080/v1` | Local engine endpoint |
| `REPLICATOR_LLM_MODEL` | `local` | Model name |
| `REPLICATOR_LLM_KEY` | unset | Bearer token for the local engine |
| `REPLICATOR_SERVICES` | `~/.config/Replicator/services.json` | Endpoint and printer file |
| `REPLICATOR_CONSTRAINED` | off | Ask for schema-constrained JSON on the blueprint call |
| `REPLICATOR_GPU` | `auto` | `igpu`, `any`, or `auto` |
| `REPLICATOR_MCP_ROOT` | unset | Confine MCP tools to a folder |
| `REPLICATOR_SLICER` | PATH | OrcaSlicer binary for `print_job` |
| `COMFY_URL` | `http://127.0.0.1:8188` | ComfyUI for Image to 3D |

## Fixed limits

| Limit | Value |
|---|---|
| Repair rounds for a program or an edit | 2 after the first answer |
| Archive entries | 5000 |
| Archive unpacked size | 2 GB |
| Primitives, modifiers, combiners, recipes | 16, 7, 3, 1 |
| Checks on every build | 13 |
| Import formats | 24 |
| Material presets | 47 |

## Files on disk

| Path | Holds |
|---|---|
| `~/.config/Replicator/services.json` | Endpoints, keys by variable name, printers (mode 600) |
| `~/.config/Replicator/Replicator.conf` | Theme, accent, density, motion |
| `<name>.replicator/program.json` | The build |
| `<name>.replicator/history/NNNN.json` | One file per version |
| `out/` | Exports, stills, slicer jobs |
