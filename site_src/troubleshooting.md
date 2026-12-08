# Troubleshooting

Find the problem, then the fix. Each entry says what you see, why it happens and what to do. Commands that use `python -m tools...` need a checkout of the repository; `replicator` and `replicator-mcp` are installed commands.

## Install and start

### `replicator` starts an old version

`pipx` keeps the version it installed. Check what is there, then upgrade:

```sh
pipx list | grep replicator
pipx upgrade replicator-workshop
```

If it still shows an old version, the package on PyPI is older than the release. Compare with the [PyPI page](https://pypi.org/project/replicator-workshop/). Installing from a checkout uses the working tree: `pipx install --force .` from the repository root.

### The window opens but the viewport is black

Qt Quick 3D needs a GPU and a display connection. Qt's `offscreen` platform cannot run Quick3D, so a shell without `WAYLAND_DISPLAY` or `DISPLAY` produces a black or aborted window. Run it from your desktop session, or pass the socket explicitly:

```sh
WAYLAND_DISPLAY=wayland-1 replicator
```

For a machine with no usable GPU, draw with the CPU:

```sh
replicator --software
```

That uses Mesa llvmpipe and is slow; it exists for checks and remote sessions.

### The app exits with a message about the GPU

The window normally draws on the Intel iGPU when an NVIDIA card is present, so the card stays free for a model server. On a machine where that policy does not fit, choose one:

```sh
REPLICATOR_GPU=any replicator    # allow the discrete card
REPLICATOR_GPU=igpu replicator   # force the integrated GPU
```

### The window is too small or the panels crowd the build

Press `F11` for focus mode: the viewport alone, no panels. `Ctrl+J` hides the manager dock, `Ctrl+T` the timeline. In Showcase and Present the chrome is hidden already.

## Models

### Replicate does nothing, or the console shows an engine error

No endpoint answered. Replicator calls only the endpoints you name; there is no built-in cloud service. Check, in order:

1. The server is running and its URL ends in `/v1`.
2. `REPLICATOR_LLM_URL` and `REPLICATOR_LLM_MODEL` point at it, or the `default_engine` in `services.json` does.
3. The key variable named by `key_env` is set. The error `engine 'x' needs an API key in $Y, which is not set` names the variable.
4. The model name is exactly what the server lists.

Test the endpoint outside Replicator with the OpenAI-compatible `/models` route, for example:

```sh
python -c "import urllib.request,os;u=os.environ.get('REPLICATOR_LLM_URL','http://127.0.0.1:8080/v1');print(urllib.request.urlopen(u+'/models',timeout=5).read()[:200])"
```

### `no valid program after 3 rounds`

The model's program failed validation or the kernel three times. This is a model quality problem, not a geometry bug. In order of effect:

- Use a larger model. A 27B to 32B model is a sensible floor for complex builds; small models fail on assemblies.
- Keep constrained decoding off unless you have measured it. `"constrained": true` and `REPLICATOR_CONSTRAINED=1` are opt-in for a reason.
- Run the benchmark on the model before giving it a role: `python -m tools.bench run --engine local --task all --seed 13 --trials 3`.
- Windows shows "Windows protected your PC": the 0.4.0 preview is unsigned. Choose **More info**, then **Run anyway**. Code signing is pending.
- Read the last error in the console. It quotes the failing operation and parameter.

### The reply is empty

The error `the reply was empty (the model may have spent its budget thinking)` means the server returned no content, usually because a reasoning model used its whole budget on hidden tokens. Raise the server's output budget, or use a model that answers in JSON directly.

### The model changes something I did not ask for

Scope the edit to a part: select it, press `Ctrl+E`, and describe the change. The edit is then limited to that component's operations; the server refuses anything outside the scope and sends it back to the model as an error. For a whole-build edit, use the specify box and check the diff in the timeline.

## Imports and reverse

### A CAD file will not import

Replicator routes 24 formats: meshes (GLB, GLTF, OBJ, PLY, STL, 3MF, OFF, DAE), CAD (STEP, IGES, 3DXML, ABC), Blender formats (BLEND, FBX, USD, USDA, USDC, USDZ), and ZIP, TAR, TGZ and GZ archives. The importer reads STEP and IGES directly. Formats that need conversion use Blender; if Blender is missing, the error is `Blender could not convert <file>`. Install Blender, or export the file as STEP or GLB from its own application.

### An archive is refused

Archives unpack into their own new folder, with limits and no execution. The errors name the reason: more than 5000 entries, more than 2 GB unpacked, or an entry that would land outside its folder. Repack the archive without those entries.

### A file imports at the wrong scale or orientation

The importer normalises every file to Y-up and millimetres. The importer treats STL and 3MF as Z-up and rotates them. A model in centimetres or inches arrives 10 or 25.4 times too large; scale it after import. The Reverse ledger marks what was measured and what was assumed.

## Geometry and checks

### A part is reported as buried or floating

A housing must be hollow for parts inside it to count as visible. Use `tube`, `shell` or a `revolve` with an inner wall. A part that sits in a cavity touches nothing, and the checker reports it as loose. Place it against a wall or give it a seat.

### `round` deletes a thin feature

`round` erodes then regrows, so anything thinner than twice its radius vanishes. Reduce the radius or thicken the feature. The kernel reports the failure rather than returning a broken solid.

### The section cut shows only a disc

You are cutting across the length of a body that lies along the cut axis. A Z cut on a Z-long engine shows its cross-section. Press `X` to cycle to the axis along the body, then move the plane with `[` and `]`. `Shift+X` keeps the other side.

### Mass is marked with `*`

The material's name does not contain a substance in the density table, so the mass uses an assumed density. Pick a preset whose id names the substance (`titanium_ti6al4v`, `steel_...`), or accept the flag. The status bar never hides an assumption.

## Printing

### An export is refused because the build does not fit

The active printer's bed is smaller than the build. The message gives the overflow on each axis and the scale that would fit. Add a larger bed to `services.json`, or export without an active printer. Replicator never clips a build silently.

### `print_job` cannot find OrcaSlicer

Replicator looks up the slicer as `--slicer`, then `$REPLICATOR_SLICER`, then the usual binary names on `PATH`. Point it at the binary:

```sh
REPLICATOR_SLICER=/path/to/orca-slicer python -m tools.print_job program.json
python -m tools.print_job program.json --dry-run   # show the command it would run
```

A real slice needs OrcaSlicer installed; CI only tests the command builder and the result parser.

### `printcheck` flags details that look fine

At 1:50, a 10 mm mullion is 0.2 mm and will not print. That is a correct finding, not a false alarm. The report gives the 5th percentile and the minimum wall so a single bad ray does not dominate. Thicken the part, or accept the warning for a display model.

## Blender and images

### *Open in Blender* cannot connect

Replicator talks to the vendored mcp-for-blender add-on over `localhost:9876`, and only there. Start Blender with the add-on enabled, then use the menu action. A firewall or a second Blender instance holding the port gives `Blender closed the connection without a reply`. Close the other instance and retry.

### Image to 3D does nothing

It needs a ComfyUI you run, with the Hunyuan3D 2.x models installed. Set `COMFY_URL` if it is not on `http://127.0.0.1:8188`. Replicator does not download or host these models.

## Development

### Tests fail in a fresh checkout

Use the repository's virtual environment and install the app and test extras:

```sh
python -m venv .venv
.venv/bin/pip install -e ".[all]"
.venv/bin/python -m pytest -q
```

The suite runs headless in about 25 seconds. A `--shot` still needs a Wayland socket; `tools.review` and `tools/shot.sh` need one too, because Qt Quick 3D cannot render offscreen.

### A change made the benchmark worse

`python -m tools.bench gate` exits 1 when the score drops. Compare the report with the previous run before changing the gate. The bracket task grades hole size against ISO 273; the hinge task grades the measured gap between the moving parts.
