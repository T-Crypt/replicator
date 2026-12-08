<p align="center"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/banner.svg" alt="Replicator: a turbofan engine floats in an exploded view over a night workshop floor while a scan plane turns its cyan blueprint wireframe into solid coloured parts." width="100%"></p>

<p align="center">
  <a href="https://github.com/T-Crypt/replicator/actions/workflows/test.yml"><img src="https://github.com/T-Crypt/replicator/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <a href="https://pypi.org/project/replicator-workshop/"><img src="https://img.shields.io/pypi/v/replicator-workshop?labelColor=0a1017&color=7ad4f2" alt="PyPI version"></a>
  <a href="https://pypi.org/project/replicator-workshop/"><img src="https://img.shields.io/pypi/pyversions/replicator-workshop?labelColor=0a1017&color=7ad4f2" alt="Python versions"></a>
  <a href="https://pypi.org/project/replicator-workshop/"><img src="https://img.shields.io/pypi/dm/replicator-workshop?labelColor=0a1017&color=7ee8ac" alt="Downloads per month"></a>
  <a href="https://github.com/T-Crypt/replicator/releases"><img src="https://img.shields.io/github/v/release/T-Crypt/replicator?labelColor=0a1017&color=e8b56f" alt="Latest release"></a>
  <a href="https://github.com/T-Crypt/replicator/blob/main/LICENSE"><img src="https://img.shields.io/github/license/T-Crypt/replicator?labelColor=0a1017&color=c4a1ff" alt="MIT licence"></a>
</p>

<h3 align="center">Describe a machine in a sentence. Build it as an exact solid, check it, take it apart, print it.</h3>

<p align="center">
  <a href="https://t-crypt.github.io/replicator/">Website</a> ·
  <a href="#install">Install</a> ·
  <a href="#what-it-does">What it does</a> ·
  <a href="#modes">Modes</a> ·
  <a href="https://github.com/T-Crypt/replicator/blob/main/docs/GUIDE.md">Guide</a> ·
  <a href="https://github.com/T-Crypt/replicator/blob/main/docs/ROADMAP.md">Roadmap</a> ·
  <a href="https://github.com/T-Crypt/replicator/blob/main/CONTRIBUTING.md">Contributing</a>
</p>

<p align="center"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/range.jpg" alt="Six builds in Replicator: a liquid-cooled PC, a Raspberry Pi 5 at real scale and a gas-generator rocket engine on the Showcase stage; a turbofan cut open lengthwise with the section faces in cyan; a two-bedroom house; and the PC exploded in Dissect mode with labelled callouts." width="100%"></p>

Replicator is a 3D workshop for engineers. A language model you choose plans the object and writes a
**BuildProgram**: an ordered list of solid-modelling operations in JSON. The manifold3d kernel builds it step
by step, and fourteen measured checks test the result. Every part has a size, a material and a mass, so you can
cut it open, draw it, export it to CAD or a simulator, and send it to a printer.

Most of it needs no model at all. Open one of the nine examples, import any of 24 file formats and take the model
apart, or write a program by hand.

## Install

```sh
pipx install "replicator-workshop[app,mcp]"
replicator
```

Python 3.11 or later, tested on Linux (Wayland and X11). The start screen lists nine examples. To specify new
objects, point Replicator at any OpenAI-compatible endpoint (llama.cpp, Ollama, vLLM or a hosted API); see
[Models](https://github.com/T-Crypt/replicator/blob/main/docs/GUIDE.md#models).

A Windows 0.4.0 preview zip is on [Releases](https://github.com/T-Crypt/replicator/releases/tag/v0.4.0-windows-preview).
It runs without Python. Code signing is pending, so SmartScreen warns on first launch.

<p align="center"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/build-timeline.gif" alt="A liquid-cooled PC builds one step at a time along the timeline, slides apart in Dissect mode with callouts, gets cut open by a moving section plane, then turns on the Showcase stage." width="900"></p>

## What it does

| You want to | Replicator gives you |
|---|---|
| Engineer a machine | 27 operations, including a Rao bell nozzle, involute gears, NACA wings and ISO 273 screw holes; a print-in-place hinge recipe; mass, centre of gravity and inertia from the exact solid |
| See inside it | An exploded Dissect view with callouts, a section plane on any axis (`X`), an X-ray view |
| Design a building | Walls, openings and a roof from one sentence, with a floor plan and elevations on an A3 drawing sheet |
| Design a PC water loop | A cited audit of pump head, flow, radiator area, coolant limit, tube and fitting sizes, plus flow arrows on the pipe runs (View > Flow indicators, L) |
| Understand an existing object | Import STEP, GLB, STL, FBX and 20 more formats, and take it apart in Reverse with an evidence ledger |
| Print it | Gate STL and 3MF exports on your printer bed; fit, orientation and scale through the MCP tools; printability per part; time and cost through OrcaSlicer |
| Hand it on | STEP, DXF at full size, STL, 3MF, GLB, OBJ, URDF and MJCF for MuJoCo or ROS, a Blender round trip, Cycles stills |
| Drive it from an agent | An MCP server whose every write is validated and built before it lands |
| Test a model | A seeded benchmark scored by measuring the solid, with a regression gate |

The water-loop checks cite their sources. Open **Help > Sources and limits** in the app, or read
[docs/COOLING-SOURCES.md](docs/COOLING-SOURCES.md) and [docs/CAD-SOURCES.md](docs/CAD-SOURCES.md).

## Modes

<table>
  <tr>
    <td width="50%"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/preview-build.jpg" alt="Build mode: a turbofan on the workshop grid, the Object Manager listing fourteen components, and the timeline of 22 build steps."><br><b>Build.</b> Play, scrub or jump to any step, change its parameters, rebuild in milliseconds.</td>
    <td width="50%"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/preview-dissect.jpg" alt="Dissect mode: the turbofan exploded along its axis with labelled callouts for each component."><br><b>Dissect.</b> Every part slides out along its own axis, with callouts that follow it.</td>
  </tr>
  <tr>
    <td width="50%"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/preview-section.jpg" alt="A section plane cuts the liquid-cooled PC open; the cut faces of the coolant loop and case show in cyan."><br><b>Section.</b> Cut a plane through the build on X, Y or Z and move it with <code>[</code> and <code>]</code>.</td>
    <td width="50%"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/preview-reverse.jpg" alt="Reverse mode: an evidence ledger lists observed facts about the turbofan, such as a radial array of 22 fan blades."><br><b>Reverse.</b> Take any model apart; each finding is marked observed, inferred or unknown.</td>
  </tr>
</table>

<p align="center"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/preview-cycles.jpg" alt="A Cycles still of the turbofan from behind on a reflective studio floor, rendered on the CPU." width="720"><br><sub>Showcase renders path-traced stills with Blender Cycles on the CPU.</sub></p>

## How it works

<p align="center"><img src="https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/how-it-works.svg" alt="A sentence becomes a blueprint written by the model you choose, then a BuildProgram of ordered operations, which the manifold3d kernel evaluates step by step for the workshop. Validation errors go back to the model for repair, and edits in plain words become JSON Patches on the program." width="100%"></p>

The model plans; the code computes. A nozzle takes a throat radius and an expansion ratio and draws the bell from
the formula. A screw hole takes `M5` and a fit and reads the diameter from the ISO 273 table. Knowledge cards give
the model real proportions, and when validation or the kernel fails, the errors go back to it for repair. Edits
arrive as JSON Patches, so every change is a version you can step back to. The [guide](https://github.com/T-Crypt/replicator/blob/main/docs/GUIDE.md) covers each
stage, every operation and the program format.

## For agents and scripts

```sh
replicator-mcp                                    # the workshop as MCP tools over stdio
python -m tools.check program.json                # validate, build, measure, check
python -m tools.printcheck program.json --scale 0.1
python -m tools.bench run --engine local --task all --seed 13 --trials 3
```

Set `REPLICATOR_MCP_ROOT` to keep an agent inside one folder. [AGENTS.md](https://github.com/T-Crypt/replicator/blob/main/AGENTS.md) maps the code and explains
how to add an operation, a check, a knowledge card or a recipe.

## Privacy

Replicator calls only the model endpoints you name, and research is off until you turn it on. Geometry, checks,
rendering and slicing run on your machine, on the CPU. Imported files are never executed. The checks are
geometric: Replicator never states that a design is safe.

## Contributing

Issues and pull requests are welcome; [CONTRIBUTING.md](https://github.com/T-Crypt/replicator/blob/main/CONTRIBUTING.md) lists the checks a change must pass.
Report security problems privately as [SECURITY.md](https://github.com/T-Crypt/replicator/blob/main/SECURITY.md) describes.

Released under the [MIT licence](https://github.com/T-Crypt/replicator/blob/main/LICENSE). The vendored mcp-for-blender add-on is MIT, copyright its authors.
