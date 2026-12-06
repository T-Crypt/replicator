# Replicator guide

The README covers installing and the main ideas. This guide is the reference: how a build is made, every
operation, the models, agents, printing, the command-line tools and the program format.

## How a build is made

1. **Specify.** You type what you want, for example *"a two-bedroom house with a gable roof"*. Code picks up to
   two knowledge cards by keyword (houses, electronics boards, desktop PCs, drones, aircraft, rocket engines,
   turbofans, piston engines, landing gear, walking linkages, fasteners, bearings, FDM rules and more) and adds
   them to the prompt, so the model works from real proportions. With research on, it can also look things up;
   only search words leave the machine.
2. **Blueprint.** The model plans the object: its parts, their sizes in millimetres, the materials and how the
   parts fit together. It plans before any geometry exists, so it never invents coordinates on the fly.
3. **BuildProgram.** A second pass turns the blueprint into an ordered list of operations, each tagged with the
   component it builds. The program is JSON, validated against a schema generated from the kernel's own op
   table. When validation or the kernel fails, the errors go back to the model for up to two repair rounds.
4. **Kernel.** manifold3d evaluates the program into watertight solids. Each op's result is cached by a hash of
   its inputs, so a rebuild after an edit redoes only what changed. A full build takes 10 to 60 ms.
5. **Workshop.** The steps play on the floor. Build step *k* shows ops 0 to *k*. An op that a later op consumes
   disappears at that step, so every step shows the object as it stood at that moment.

Edits work the same way. Type *"make the reverser doors wider"* and the model answers with a JSON Patch against
the program. A patch that fails validation is dropped, and every accepted patch is a version you can step back
to.

## Checks and measurements

Thirteen checks run on every build: floating parts, parts loose in a cavity, clipping, array copies, thin walls,
rings spun about the wrong axis, radial arrays off their body, parts that should line up, rules from the
knowledge cards, size against the blueprint, planned parts that are missing, whether the object stands, and
roofs on buildings. A failing check goes back to the model as an edit.

Mass, centre of gravity and principal inertia come from the exact solid and a density table. The status bar
flags an assumed density; it never hides one.

## Operations

27 operations:

| Kind | Operations |
|---|---|
| Primitives | `box`, `cylinder`, `sphere`, `torus`, `capsule`, `extrude`, `revolve` |
| Builders | `loft`, `pipe`, `helix`, `gear` (involute teeth) |
| Engineering | `tube`, `nozzle` (Rao bell from a throat radius and expansion ratio), `rotor`, `grille`, `wing` (NACA sections) |
| Modifiers | `transform`, `array`, `smooth`, `round`, `shell`, `deform`, `hole` (ISO 273 clearance, tap drill or heat-set insert) |
| Combiners | `boolean`, `hull`, `group` |
| Imported | `mesh` |

A `recipe` op expands into ordinary ops when the program is checked. The first recipe,
`print_in_place_hinge`, builds two leaves and a pin exactly the chosen clearance apart.
`python -c "from replicator.llm import client; print(client.op_reference())"` prints every parameter.

## Modes and viewport

| Key | Mode | What it is for |
|---|---|---|
| `1` | Build | Watch the build, pick any step, change its parameters or placement, rebuild. |
| `2` | Dissect | An exploded view: every part slides out along its own axis, with callouts that follow it. |
| `3` | Reverse | Import a model (`Ctrl+I`) and take it apart into pieces, repeated patterns, contacts and a likely assembly order. Each finding sits in an evidence ledger marked *observed*, *inferred* or *unknown*. |
| `4` | Showcase | A product stage with soft shadows, ambient occlusion, depth of field and a turntable. *Render* writes a Cycles still on the CPU. |
| `5` | Present | Plays the checked explanation chapter by chapter, isolating and framing each component, read aloud when voice is on. |

- `X` cuts a section plane through the build on X, Y or Z. `[` and `]` move it, `Shift+X` keeps the other side.
  The cut faces show flat, in the part's colour mixed with the accent.
- `F1` to `F4` switch between perspective and three orthographic views. `H` frames everything, `F` the selection,
  `W` shows the move gizmo, `D` measures between two points.
- Drag to orbit, Shift+drag to pan, Ctrl+drag, right-drag, wheel or pinch to zoom. No middle button is needed.
- `Ctrl+K` opens Commander, a search over every action.

## Models

Specifying, editing by sentence, naming parts and explaining need an OpenAI-compatible chat endpoint. Nothing
else does. The built-in `local` engine reads three environment variables:

| Variable | Default | Example |
|---|---|---|
| `REPLICATOR_LLM_URL` | `http://127.0.0.1:8080/v1` (llama.cpp server) | `http://127.0.0.1:11434/v1` (Ollama) |
| `REPLICATOR_LLM_MODEL` | `local` | `qwen3:32b` |
| `REPLICATOR_LLM_KEY` | unset | a bearer token, if your server needs one |

A 27B to 32B model is a good start; the benchmark measures how well yours does. More engines go in
`services.json` (`~/.config/Replicator/` on Linux, or `$REPLICATOR_SERVICES`). An API key stays in the
environment variable the entry names, never in the file:

```json
{"default_engine": "lab",
 "endpoints": [{"name": "lab", "url": "http://192.168.1.40:8000/v1", "model": "cad-ft-7b"},
               {"name": "hosted", "url": "https://api.example.com/v1", "model": "big", "key_env": "EXAMPLE_KEY"}]}
```

`"constrained": true` on an endpoint, or `REPLICATOR_CONSTRAINED=1`, asks the server for schema-constrained JSON
on the blueprint call. It is off by default: the published evidence found plain JSON more accurate, so measure it
with the benchmark before you keep it on.

The window draws with Qt Quick 3D. On a machine with an Intel iGPU and an NVIDIA card it draws on the iGPU, so the
card's memory stays free for a local model. `REPLICATOR_GPU=any` turns that off, `REPLICATOR_GPU=igpu` forces it,
and `--software` draws on the CPU.

## Agents (MCP)

`replicator-mcp` (or `python -m replicator.mcp_server`) serves the workshop to any MCP client over stdio. Every
write is validated and built before it replaces the program file, and the previous version is kept as
`<name>.prev.json`. A window with the same file open reloads it, and the agent's edit lands on the timeline as one
undo step.

| Tool | What it does |
|---|---|
| `op_reference` | The op vocabulary, generated from the kernel's own table |
| `read_program`, `write_program`, `patch_program` | Read, create, or change by RFC 6902 JSON Patch |
| `build_report` | Size, mass, components and every check, for the whole build or ops 0 to *k* |
| `export` | STEP, STL, 3MF, GLB, OBJ, DXF, URDF or MJCF |
| `drawing_sheet` | The A3 sheet as SVG and PNG |
| `specify`, `engines` | A new program from a sentence, and which engines can write it |
| `reverse` | Take an existing model apart into a program with its evidence ledger |
| `printers`, `fit_check`, `scale_for_printer` | Printer beds, fit and orientation, and a scaled copy that fits |

Set `REPLICATOR_MCP_ROOT` to keep an agent inside one folder; every tool then refuses a path outside it.

## Printing

- Printer profiles: Bambu Lab beds from published sizes, or any custom bed, saved in `services.json`. With no
  active printer, no export is gated.
- STL and 3MF export to the active printer is refused when the build does not fit. The message names each axis,
  the millimetres over and the scale that would fit. Nothing is clipped.
- Fit check, orient to fit, scale to fit, and replica presets (1:1, 1:N, fit to bed, a target height).
- `python -m tools.printcheck program.json --scale 0.1` measures overhang area, wall thickness (5th percentile and
  minimum, from rays) and the smallest feature for each part, each part on its own bed, against FDM limits from a
  cited source.
- `python -m tools.print_job program.json` exports a 3MF, slices it headless with OrcaSlicer on the CPU, and
  reports time, grams and cost from the slicer's estimates. `--dry-run` prints the command.

## Exports

- STEP for CAD: faceted solids, one per connected lump, cavities kept as voids. OpenCASCADE reads every example
  back as valid solids with the same volume.
- GLB with materials, OBJ, STL, 3MF (one object per part).
- DXF: the drawing's views at full size on separate layers for outlines, creases, section cuts and dimensions.
- URDF and MJCF: one link per part, with mass, centre and inertia from the exact solid. Joints are not program data
  yet, so every link is fixed to a base.
- A3 drawing sheets: third-angle views, a section (a floor plan for buildings), dimensions, callouts and a parts
  list with masses.

## Image to 3D and Blender

*File > Image to 3D* turns a picture, or a multi-view character sheet, into a mesh through a ComfyUI you run with
the Hunyuan3D 2.x models (`COMFY_URL`, default `http://127.0.0.1:8188`). Replicator cleans the mesh, scales it to
millimetres and opens it in Reverse.

*Render > Open in Blender* sends the build to Blender through a vendored copy of the mcp-for-blender add-on (pinned,
update check off, telemetry off, listening on `localhost:9876` only): one collection per component, objects named
by label. *Pull back from Blender* brings the edited scene into Reverse.

## Command-line tools

```sh
python -m tools.check program.json              # validate, build, mass, checks; exit 1 on a blocking issue
python -m tools.printcheck program.json         # printability per part
python -m tools.print_job program.json          # slice with OrcaSlicer: time, grams, cost
python -m tools.review program.json             # six labelled views of the real window in one image
python -m tools.sheet program.json              # the A3 drawing sheet
python -m tools.bench run --engine local --task all --seed 13 --trials 3
python -m tools.bench gate                      # exit 1 when a model or prompt change scores worse
python -m tools.corpus export programs/         # JSONL rows for training or evaluation; `verify` rebuilds each
python -m replicator.app program.json --software --shot out/x.png [--mode dissect]   # one frame
```

`--shot` needs a display, because Qt's `offscreen` platform cannot run Qt Quick 3D. `tools/shot.sh` takes one
frame of the real window inside a headless gamescope, for callouts and other overlays. Frames use an empty
`services.json`, so they never show your endpoints or paths.

## Benchmark

`bench/` scores an engine on what it builds. Six seeded tasks (flange, circuit board, house, desk lamp, bracket,
print-in-place hinge) change their numbers with the seed. Each result is scored by measuring the built solid and
by the checks, and the report gives the share of runs that produce no valid build. See
[bench/README.md](../bench/README.md).

## The BuildProgram

Every view edits one JSON document. Ops run in order; placement (`translate`, `rotate`, `scale`) applies last.
Coordinates are Y-up and right-handed, in the program's `units`.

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

A saved program lives in a `<name>.replicator/` folder: `program.json` plus `history/NNNN.json`, one file per
version, so an edit can be undone across sessions.

## Project layout

```
replicator/
  core/           schema, kernel and ops, checks, mass, materials, fasteners, recipes, printability, slicing,
                  import, reverse, drawing sheets, STEP, mesh and simulator export, printers, Blender and Cycles
  llm/            specify, repair, edit, explain and naming prompts; engines
  knowledge/      engineering cards picked into the prompts by keyword
  research/       optional web research (Wikipedia, your SearXNG)
  image3d/        picture or character sheet to mesh through ComfyUI
  qt/  qml/  shaders/   the bridge, the workspace and its shaders
  fixtures/       example programs, shipped with the package
  mcp_server.py   the workshop as MCP tools
bench/  tools/    benchmark tasks and the command-line tools
```

## What Replicator never does

- It never calls a model you did not name. Research is off until you turn it on, and sends only search words.
- It never loads a model in its own process. Cycles and the slicer run on the CPU with CUDA hidden.
- It never runs anything from an imported file. Archives unpack into a new folder with path, size and count checks.
- It never replaces your program behind your back. An edit that fails validation is dropped.

Replicator is not a structural or fluid simulator, and its checks are geometric. It never states that a design is
safe.
