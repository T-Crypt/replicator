# Usage

Install it, open an example, then work. Most of Replicator runs without a language model: the examples, imports, measurements, exports and printing all work on their own. A model is needed only to specify a new object, edit one by sentence, name parts or explain them.

## Install and first run

```sh
pipx install "replicator-workshop[app,mcp]"
replicator
```

The `app` extra brings the Qt Quick 3D window; `mcp` brings the agent server. Python 3.11 or later. Tested on Linux with Wayland and X11.

On Windows, download the 0.4.0 preview zip from Releases. Unzip the folder and run `Replicator.exe`. It needs no Python. Code signing is pending, so SmartScreen warns on first launch. A mainline installer is still to come.

To update:

```sh
pipx upgrade replicator-workshop
```

The start screen lists nine examples, including a Raspberry Pi 5 at real scale and a two-bedroom house. Open one and the workshop fills: the object list on the right, the timeline along the bottom, the specify box at the bottom centre.

## The workspace

- **Viewport.** Drag to orbit, Shift+drag to pan, Ctrl+drag, right-drag or the wheel to zoom. A one-button mouse or a trackpad can do everything.
- **Object Manager (right).** Components, visibility, the material shelf, and a console that prints measurements and job progress.
- **Timeline (bottom).** One step per operation. Build step *k* shows the build as it stood after operation *k*.
- **Specify box (bottom centre).** Describe a new build, or an edit to the open one. `Ctrl+E` scopes an edit to the selected part.

## Modes and keys

| Key | Does |
|---|---|
| `1` | Build mode: watch, scrub and edit the build |
| `2` | Dissect mode: exploded view with callouts |
| `3` | Reverse mode: take an imported model apart |
| `4` | Showcase mode: product stage, turntable, Cycles stills |
| `5` | Present mode: play the checked explanation |
| `F11` | Focus mode: the viewport alone |
| `Ctrl+K` | Commander: search every action |

| Key | Does |
|---|---|
| `Space` | Play or pause the build |
| `Shift+Space` | Disassemble (play backward) |
| `Left` / `Right` | Previous / next build step |
| `H` / `F` | Frame everything / frame the selection |
| `F1` to `F4` | Perspective, top, right, front views |
| `W` / `D` | Move gizmo / measure two points |
| `X` | Section cut: off, X, Y, Z |
| `Shift+X` | Keep the other side of the cut |
| `[` / `]` | Move the cut plane |
| `C` | Colour by component |
| `B` | Blueprint look on or off |
| `G` / `R` | Floor grid / reference images |

| Key | Does |
|---|---|
| `Ctrl+Z` / `Ctrl+Shift+Z` | Undo / redo, one step per program version |
| `Ctrl+O` / `Ctrl+I` | Open a program / import a model to reverse |
| `Ctrl+Shift+I` | Image to 3D through ComfyUI |
| `Ctrl+H` | Hide the selected part |
| `Ctrl+E` | Rework the selected part with a sentence |
| `Ctrl+D` / `Delete` | Duplicate / delete the selected part |
| `Ctrl+R` | Render a Cycles still on the CPU |
| `Ctrl+Shift+B` | A3 blueprint sheet with dimensions and a parts list |
| `M` / `` ` `` | Material shelf / console |
| `Ctrl+J` / `Ctrl+T` | Manager dock / timeline |

## Specifying and editing

Type what you want and press Replicate. The model writes a blueprint (parts, sizes, materials), then a BuildProgram (ordered operations). Validation and the kernel run before anything reaches the screen. Errors go back to the model for up to two repair rounds.

To change one part, select it and press `Ctrl+E`, then describe the change. Replicator scopes the edit to that component's operations: it refuses a change outside the scope and sends it back to the model as an error. Every accepted change is a new version, so undo crosses sessions.

Edits in the specify box arrive as JSON Patches. If the program changed while the model worked, Replicator drops the result instead of merging it over your work.

## Materials

The shelf has 47 presets in six groups:

| Group | Examples |
|---|---|
| Aerospace | Ti-6Al-4V, bead-blasted and heat-tinted titanium, Inconel 718, 7075-T6, maraging steel, tungsten, CFRP twill, PEEK, Kevlar, thermal tiles, Cerakote |
| Metal | Steel, brushed aluminium, chrome, titanium, gunmetal, cast iron, copper, brass, gold, anodised blue and red |
| Polymer | ABS white and black, rubber, carbon fibre, ceramic, clay |
| Paint | Six paint colours |
| Glass | Clear, smoked, frosted, polycarbonate, tinted acrylic |
| Glow | Holo, ember, plasma, reactor |

A preset whose id contains a substance the density table knows gets a computed mass. The status bar flags anything else with `*`; it never hides an assumption.

## Printing

1. Add your printer to `services.json` under `printers` and name it in `active_printer`. The status bar shows the active printer. Replicator does not gate exports when no printer is active.
2. Replicator refuses the STL and 3MF export when the build does not fit. The message names the axis, the millimetres over and the scale that would fit. It never clips a build silently.
3. Agents can call `fit_check` for fit and orientation, and `scale_for_printer` for a scaled copy that fits. A 1:50 replica is a normal case; the tools work in millimetres.

From a checkout, measure printability and slice:

```sh
python -m tools.printcheck program.json --scale 0.1
python -m tools.print_job program.json --scale 0.1 --price-per-kg 22
python -m tools.print_job program.json --dry-run   # print the slicer command only
```

`printcheck` reports overhang area, wall thickness (5th percentile and minimum, from rays) and the smallest feature for each part, each part on its own bed, against FDM limits from a cited source. It takes about 7 seconds on a PC build.

`print_job` exports a 3MF, slices it with OrcaSlicer on the CPU, and reads time, filament grams and cost from the slicer. It never contacts a printer.

## Exports

| Format | Use |
|---|---|
| STEP | CAD. Faceted solids, one per connected lump, cavities kept as voids; OpenCASCADE reads every example back as valid solids |
| STL, 3MF | Printing. 3MF carries one object per part |
| GLB, OBJ | Rendering and the web |
| DXF | The drawing's views at full size, on layers for outlines, creases, sections and dimensions |
| URDF, MJCF | MuJoCo and ROS. Mass, centre and inertia from the exact solid; joints are not program data yet |
| Drawing sheet | A3, third-angle views, a section or floor plan, dimensions, callouts and a parts list |
| Blender | *Render > Open in Blender* sends one collection per component |

## Command line

These tools live in a checkout of the repository.

| Command | Does |
|---|---|
| `python -m tools.check program.json` | Validate, build, measure, run every check; exit 1 on a blocking issue |
| `python -m tools.printcheck program.json` | Printability per part |
| `python -m tools.print_job program.json` | Slice with OrcaSlicer: time, grams, cost |
| `python -m tools.review program.json` | Six labelled views of the real window in one sheet |
| `python -m tools.sheet program.json` | The A3 drawing sheet |
| `python -m tools.bench run --engine local --task all --seed 13 --trials 3` | Score a model on six tasks |
| `python -m tools.bench gate` | Exit 1 when a model or prompt change scores worse |
| `python -m tools.corpus export programs/` | JSONL rows for training or evaluation; `verify` rebuilds each |
| `python -m replicator.app program.json --software --shot out.png` | One frame, for checks |

## Agents

```sh
replicator-mcp
```

The server speaks MCP over stdio. Tools: `op_reference`, `read_program`, `write_program`, `patch_program`, `build_report`, `export`, `drawing_sheet`, `specify`, `engines`, `reverse`, `printers`, `fit_check`, `scale_for_printer`.

The server validates and builds every write before it replaces the program file, and keeps the previous version as `<name>.prev.json`. A window with the same file open reloads it, and the edit becomes one undo step. Set `REPLICATOR_MCP_ROOT` to keep an agent inside one folder; every tool then refuses a path outside it.

## Models

The built-in `local` engine reads three environment variables:

| Variable | Default | Example |
|---|---|---|
| `REPLICATOR_LLM_URL` | `http://127.0.0.1:8080/v1` (llama.cpp server) | `http://127.0.0.1:11434/v1` (Ollama) |
| `REPLICATOR_LLM_MODEL` | `local` | `qwen3:32b` |
| `REPLICATOR_LLM_KEY` | unset | a bearer token, if your server needs one |

More engines go in `services.json` (`~/.config/Replicator/`, or `$REPLICATOR_SERVICES`). A key stays in the environment variable the entry names, never in the file:

```json
{"default_engine": "lab",
 "endpoints": [{"name": "lab", "url": "http://192.168.1.40:8000/v1", "model": "cad-ft-7b"},
               {"name": "hosted", "url": "https://api.example.com/v1", "model": "big", "key_env": "EXAMPLE_KEY"}]}
```

`"constrained": true` on an endpoint, or `REPLICATOR_CONSTRAINED=1`, asks the server for schema-constrained JSON on the blueprint call. It is off by default. Measure it with the benchmark before keeping it on.

## Graphics and limits

The window draws on the Intel iGPU when an NVIDIA card is present, so the card's memory stays free for a local model. `REPLICATOR_GPU=any` turns that off; `REPLICATOR_GPU=igpu` forces it; `--software` draws on the CPU with Mesa llvmpipe.

Rebuilds take 10 to 60 ms because the kernel caches each operation by a hash of its inputs. Cycles stills and slicing run on the CPU with CUDA hidden.

Known limits: no fluid or structural simulation; STEP is tested on one SolidWorks part, not yet on large assemblies; `round` erodes then regrows, so features thinner than twice its radius vanish and the kernel says so; joints are not program data, so the exporter fixes every simulator link to a base.
