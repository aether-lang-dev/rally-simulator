# Rally simulator

A rainy forest rally stage you can drive in the browser, written with three.js.

![View from behind the driver](media/cover.jpg)

This is a learning project: a drivable recreation inspired by the rally demo clip on [OpenAI's Voyager page](https://openai.com/index/voyager/). It is not affiliated with OpenAI and contains none of their footage or files. The code was written with Claude Opus 5.6.

I drove the course by hand and checked the steering, brakes and handbrake.

## ae3d desktop port

[Current roadmap](PLAN.md) · [Mac handover](HANDOVER.md) · [Porting approach](PORTING_APPROACH.md) · [Progress log](port-ae3d/PROGRESS.md) · [Dependency gaps](GAPS.md)

macOS defaults to Vulkan through MoltenVK on Metal, tested on Apple M6 with Aether 0.1034.0. Debian amd64 defaults to OpenGL. Set `AE3D_API` to override the platform default.

The native build runs the game and 240 Hz simulation in one native process. From the repository root, launch an existing build with

```sh
./port-ae3d/build/rally
```

For a fresh build, place the repository beside `ae3d` with its `deps/aephysics` submodule initialized. Install Aether (tested with 0.1025.0), Git, tar, the engine's native development dependencies, glslang-tools for the Vulkan shaders, Python 3, NumPy and Pillow with WebP support. Run `./port-ae3d/build.sh` or add `--quick` for an unoptimized development build. The build converts assets offline and runs native checks. Keep the generated `art/`, `effects/` and `resources/` directories beside the executable. It loads Debian system libraries including GLFW dynamically. No Node.js or Python interpreter is needed to play.

The game starts on autopilot in chase view. Press an arrow or WASD to take over. Space pulls the handbrake, P toggles autopilot, R resets on the road, Enter pauses driving, M mutes, U toggles the HUD, H shows help and Q cycles quality. C cycles the five views. Keys 1 through 5 select cabin, driver, chase, cutaway studio and windscreen drops. In the studio, drag with the left mouse button to orbit and scroll to zoom.

On a gamepad, steer with the left stick, accelerate with the right trigger, brake with the left trigger and pull the handbrake with A or the right bumper. The bindings have been tested with injected inputs.

Quality starts at High and drops after two consecutive 1.5-second intervals averaging below 30 FPS. Press Q to take manual control for the session. Set `RALLY_QUALITY=0` through `4` at launch to lock Low, Medium, High, Ultra or Maximum.

```sh
RALLY_VIEW=1 RALLY_PROFILE=1 ./port-ae3d/build/rally
```

On macOS the game requests immediate presentation, paced to the primary display at startup. Use `AE3D_PRESENT=fifo` for display sync if you see tearing. FIFO can stall for a second on window visibility changes. Run `swift port-ae3d/tools/check_drawables.swift` on a Mac desktop to compare both paths.

The profile shows rendered frames per second and simulation ticks per second separately. Run `python3 port-ae3d/tools/profile_lap.py` for a mixed-camera lap and grass recovery with frame percentiles and RSS. Vulkan can leave the dashboard and parts of the car black on software Mesa. See [the porting guide](PORTING_APPROACH.md), [progress](port-ae3d/PROGRESS.md) and [dependency gaps](GAPS.md).

### Apple Silicon app

Unzip `Rally-Simulator-macOS-arm64.zip` and open **Rally Simulator.app**. The local build targets Apple Silicon and requires macOS 27.4 or later. Allow several seconds for Vulkan to prepare the first drive. The car starts on autopilot. Press WASD or an arrow key to drive, C to switch cameras and H for help.

The bundle contains GLFW, the Vulkan loader, MoltenVK, game assets and licenses. It is ad-hoc signed for local testing. Apple has not notarized it, so macOS may block a downloaded copy.

To package from source on Apple Silicon, follow [Mac build setup](HANDOVER.md#first-playable-slice), use the Python environment with Pillow, and run

```sh
./port-ae3d/package-mac.sh
python3 -B port-ae3d/tools/check_mac_package.py
```

Use `./port-ae3d/package-mac.sh --from-build` to reuse a current native build. The script needs Homebrew's glfw, vulkan-loader and molten-vk packages and Apple developer tools. It writes the app and ZIP to `port-ae3d/build/dist/` and derives the minimum system version from the executable and libraries. The test extracts the ZIP, checks each camera and the loaded libraries, launches through macOS Launch Services and verifies the signature after play.

### Debian amd64 packages

[Player instructions](port-ae3d/PLAY.md) cover the two native distributions. The archive extracts into `rally-simulator/`. Launch its `rally` executable from any working directory. The Debian package installs a games menu entry and `/usr/games/rally-simulator`.

From the distribution directory, verify the files with `sha256sum -c SHA256SUMS`. For the portable archive, run

```sh
tar -xzf rally-simulator-debian-amd64.tar.gz
./rally-simulator/rally
```

For a system installation, use `sudo apt install ./rally-simulator-debian-amd64.deb`.

To build both from source, run `./port-ae3d/package.sh`. Packaging also needs binutils, dpkg, gzip and the Aether source checkout at `../aether` for the licence notices. Use `./port-ae3d/package.sh --from-build` to reuse a current optimized build. The outputs and `SHA256SUMS` go to `port-ae3d/build/dist/`.

Run `./port-ae3d/check-package.sh` with Xvfb, xauth and Pillow installed to extract and test both formats without installing either.

## Run the browser game

You need [Node.js](https://nodejs.org) and a current Chrome or Edge on a computer. There is nothing to install.

```
node serve.mjs
```

Open http://localhost:8080. Opening `index.html` by double-clicking does not work, because the page loads files from `assets/`.

## Controls

| Key | Action |
|---|---|
| ↑ / ↓ | throttle / brake, reverse |
| ← → | steer |
| Space | handbrake |
| C or 1-5 | camera |
| P | autopilot |
| R | back to the road |
| Q | quality |
| M / H | sound / help |

There is gamepad support in the code, but it has not been tested with this version.

## What is in it

- A 1.66 km closed course with forest, rain, puddles, fences and bend signs
- Car physics at 240 steps per second: suspension, tire slip, gears, handbrake
- A windshield where drops smear in the wind and come back after each wiper pass
- Engine, rain, tire and wiper sound made in code

The course, car, cockpit, rain, light and sound are code. The plants and ground are CC0 scans from Poly Haven, and the driver is a generated 3D model. See [ASSETS.md](ASSETS.md).

## Problems worth reading about

**A cockpit that flashed black.** One pixel of the outside view came out as NaN, and the blur pass spread it across the whole cockpit. A check before the blur now replaces broken values. What broke the pixel in the first place is still unknown.

**A car that glided.** Tracking a dashboard box over 240 frames gave a vertical shake of 5.83 px in the reference clip and 2.56 px here. It is now 6.05 px, but the shaking is still about half as fast (2.9 Hz against 5.6 Hz).

**File size.** The assets went from 112 MB to 26 MB by storing positions in 16 bits as differences between neighboring points, and halving the ground textures. Four test frames differ from the full-size version by a PSNR of 40 to 46 dB.

## Speed

| Graphics | Setting | Time per frame |
|---|---|---|
| RTX 5090, 1920x1080, full-size version | highest | about 14 ms (median) |
| Radeon 740M integrated, 1600x900 window | medium | 26 ms |
| Radeon 740M integrated, 1600x900 window | low | 19 ms |

On automatic, the quality drops by itself when frames are slow.

## Still missing

- The roadside bushes repeat.
- No mud is washed across the bends.
- The reflection in the helmet visor is too sharp.
- It cannot be driven on a phone.

## Test

```
node test/physics.cjs
```

## License

The code is MIT. The driver model is not; see [ASSETS.md](ASSETS.md).
