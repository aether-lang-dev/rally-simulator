# Mac handover for Codex

27 December 2026 · [Roadmap](PLAN.md) · [Porting method](PORTING_APPROACH.md) · [Dependency gaps](GAPS.md)

**Mac checkpoint** — Rally `cefed85`, macOS 27.4 arm64, Apple M6, Aether 0.1034.0, Ae3D `cc8bfeaf`, aephysics `f3c08656`, ae2d `e421294f` and MoltenVK 1.4.2. All five views passed from a symlink. The Mac defaults to immediate Vulkan presentation paced to the display containing most of the window, checked once per second. The old FIFO path could block for one second retrieving a CAMetalDrawable. Run `swift port-ae3d/tools/check_drawables.swift` to compare them on a Mac desktop. See [measurements and caveats](port-ae3d/PROGRESS.md#mac-drawable-wait).

For a [standalone Mac app and ZIP](README.md#apple-silicon-app) run `./port-ae3d/package-mac.sh --from-build` after building. The destination player can launch the extracted app directly. A first interactive launch shows loading progress and caches shaders on normal shutdown. Never copy the build machine's cache. The optional `"Rally Simulator.app/Contents/MacOS/rally" --prepare-vulkan` command prepares all five views in a desktop session. See [destination Mac tests](port-ae3d/PROGRESS.md#destination-mac-first-launch).

Mac builds use the same native preparation command. Set `RALLY_PRIME_PIPELINES=0` when building without a desktop. An explicit `AE3D_PIPELINE_CACHE` also skips this step. After a manual build run `./port-ae3d/build/rally --prepare-vulkan` to prepare the standard cache. Keep the cache local to this machine. Use `python3 port-ae3d/tools/profile_startup.py --pipelines` for the [empty versus prepared comparison](port-ae3d/PROGRESS.md#moltenvk-pipeline-preparation).

For [Vulkan startup timings](port-ae3d/PROGRESS.md#vulkan-cloud-startup), run `python3 -Bu port-ae3d/tools/profile_startup.py`. This times warm launches from entry into main through the two graphics warm-up frames. Use `--baseline port-ae3d/build/rally.baseline` only with a comparison binary built against the same engine and shaders.

To inspect the [Vulkan hills and rear glass](port-ae3d/PROGRESS.md#vulkan-forest-and-reflections) from the repo root, run `AE3D_API=vulkan RALLY_QUALITY=2 RALLY_VIEW=3 ./port-ae3d/build/rally`. For the open stretch add `RALLY_HUD=0 RALLY_CAPTURE_TICKS=10100 AE3D_SNAPSHOT=/tmp/ridges.png` before the executable. Nearby tree positions and heights influence the reflections. Branches and cloud bands remain procedural.

If the separate 345 ms hitch returns, check [the stack capture procedure](port-ae3d/PROGRESS.md#short-hitch-investigation). The Mac regression saves a sample and both logs under build/hitch-paced-PID when the game stops reporting progress for 100 ms. Check for tearing on other displays, particularly when moving the game between monitors. The [device and pacing trial](port-ae3d/PROGRESS.md#window-pacing-and-audio-startup) verified audio source activity. Still check audible balance and physical controls. Trees now fade in place. Check the distant crowns at chase ticks 5280, 5520, 5760, 6000 and 6240.

## Resume the right checkout

Work on `aether-port` in `git@github.com:paul-hammant/rally-simulator.git`. The fork's `upstream` branch preserves the original game. The Chromebook also has a remote named `upstream` pointing to Plotwide. Push the port to `origin/aether-port`. Keep commits small and playable, test each change and push as you go. Prefer Ae3D scene declarations and typed Aether GPU quotes. Preserve the original browser game as the regression reference.

For a new checkout from `~/scm`, use

```sh
git clone -b aether-port git@github.com:paul-hammant/rally-simulator.git
cd rally-simulator
```

For an existing checkout, check local edits and remotes before switching branches or fast-forwarding. From the repository root, record the environment.

```sh
git status -sb
git remote -v
git log -1 --oneline
sw_vers
uname -m
command -v ae aetherc glslangValidator
ae --version
git -C ../ae3d rev-parse HEAD
git -C ../ae3d submodule status deps/aephysics deps/ae2d
```

The Debian baseline was Rally `d0e41d0`, Aether 0.1025.0, Ae3D `42be86e1` and aephysics `a60db27`. Record differences before changing dependencies. Use a native Mac toolchain. The Chromebook's temporary compiler path, caches and ignored build outputs will not follow the clone.

## First playable slice

1. [aether.toml](port-ae3d/aether.toml) resolves Ae3D from the sibling checkout `../ae3d`. If missing, clone `https://github.com/aether-lang-dev/ae3d.git` recursively there. Initialize its aephysics and ae2d submodules if absent. The generator uses `ae3d.quotelit.add_lit` and the surface hook passes through occlusion. These require the updated engine. [build.sh](port-ae3d/build.sh) uses the engine's pinned physics commit without switching an existing submodule checkout. The HUD uses Ae3D directly. AetherUI is unnecessary.
2. Check the sibling engine's `docs/building.md`. At the tested revision it lists GLFW, MoltenVK and the Vulkan loader for Homebrew, plus the C toolchain, pkg-config, zlib and Vulkan headers. Check Homebrew include and library paths for the actual architecture. Rally also uses glslangValidator, optional spirv-val and Python 3 with NumPy and Pillow with WebP support for asset conversion. Node is optional for the browser oracle.
3. From the Mac desktop, confirm the backend independently, then build the game. Check the backend reported at launch.

```sh
(cd ../ae3d && AE3D_API=vulkan ae run examples/spinning_cube.ae)
./port-ae3d/build.sh
```

4. [executable.c](port-ae3d/src/executable.c) resolves the executable through dyld on Darwin and procfs on Linux. Keep art, effects and resources beside the binary. On this Mac run `source port-ae3d/build/venv/bin/activate` before building or running smoke tests. For a fresh checkout create it with `python3 -m venv port-ae3d/build/venv` and install NumPy and Pillow there.
5. The game defaults to Vulkan on macOS. The explicit setting below also works on Linux. Run the following from the repo root. Check that the game is visible and drive with the arrow keys. Press H for controls and close the window before running the smoke test.

```sh
game="$PWD/port-ae3d/build/rally"
(cd /tmp && AE3D_API=vulkan RALLY_VIEW=1 RALLY_PROFILE=1 "$game")
AE3D_API=vulkan ./port-ae3d/smoke.sh
```

## Diagnose what the Mac actually renders

Linux software Vulkan on llvmpipe showed a black lower cockpit in views 1, 2 and 5, plus dark exterior parts and wheels. Low quality, disabling refraction and disabling the mesh cache did not cure it. The cause is open. Do not carry the Linux ICD override or Xvfb commands onto the Mac.

Capture the same five poses in a separate directory. Use an absolute output path because Rally changes its working directory.

```sh
shots="$PWD/port-ae3d/build/mac-finish"
mkdir -p "$shots"
for pair in 1-360 2-2400 3-5760 4-0 5-360; do
    AE3D_API=vulkan RALLY_QUALITY=2 RALLY_HUD=0 \
    RALLY_VIEW=${pair%-*} RALLY_CAPTURE_TICKS=${pair#*-} \
    AE3D_SNAPSHOT="$shots/$pair.png" ./port-ae3d/build/rally || break
done
```

Compare against [the five reference pairs](port-ae3d/visual/README.md). Check the hands, instruments, rear lamps, studio wheels and cleared wiper arc. A contrast pass alone cannot establish parity. If the cockpit is black, capture the same pose with `RALLY_REFRACTION=0`, then test `RALLY_SHADERS=0` separately. The latter also changes posing and fallback materials. Record which combination changes the result.

- [rallyhooks](port-ae3d/src/rallyhooks/module.ae) and [vkstage](port-ae3d/src/vkstage/module.ae) share one LitHooks object to control pipeline memory. Preserve the UV encoding for material IDs and skin weights.
- [generate-spirv.sh](port-ae3d/generate-spirv.sh) regenerates the ignored `src/rallyspirv/module.ae` before linking. Rebuild after changing quotes or the engine. Compiling SPIR-V alone does not validate a rendered frame.
- Search for `simple_gl` in [main.ae](port-ae3d/src/main.ae). The exterior camera, studio grid and instanced forest have OpenGL-specific paths. Both renderers share the procedural paint reflection. See [the shader reference](PORTING_APPROACH.md#vulkan-shaders).
- Run `RALLY_QUALITY=2 python3 port-ae3d/tools/profile_lap.py` for a full lap and grass recovery. Save build/profile-lap.log and build/profile-grass.log before repeating a run. They include the five slowest engine frames by default. Compare the simulation, submission and GPU sections around any stall. Set `AE3D_PROFILE=0` for a control run. Mac RSS is sampled with ps roughly every 100 ms, so transient peaks can be missed. Keep Debian packaging and Xvfb checks on Linux.

## Evidence to preserve

The [last Debian results](port-ae3d/PROGRESS.md#forest-and-weather) include the full lap, grass recovery and distribution checks. The browser oracle matched 18,705 samples and the separate boundary check was within 3.90 mm. Run `node port-ae3d/test.cjs` after a successful native build if Node is present. Keep the comparison tolerances intact while diagnosing platform differences.

Before the next handoff update [PLAN.md](PLAN.md), this handover, the [progress log](port-ae3d/PROGRESS.md) and any affected [dependency gaps](GAPS.md). Include the working commit, exact launch command, renderer, tested views and first remaining failure.
