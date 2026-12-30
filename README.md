# Rally Simulator

Drive a 1.66 km forest loop in the rain. Take the wheel, watch the autopilot pick its line, or switch to the cutaway view to see the suspension work.

There are two playable versions in this repository. The original runs in the browser with **Three.js**. The **Aether and Ae3D** port runs as a native desktop game, with Vulkan on Metal on Apple Silicon and OpenGL on Debian.

| Three.js · browser | Ae3D · Vulkan on Apple Silicon |
| --- | --- |
| ![Three.js chase camera approaching a wet right-hand bend](port-ae3d/visual/browser-3-5760.png) | ![Native Vulkan chase camera approaching the same bend](port-ae3d/visual/vulkan-3-5760.png) |

Both shots are 24 seconds into the same autopilot run. One day and one night, though. The car is doing 87.7 km/h at tick 5,760. Compare the light on the wet road, the distant treeline and the spray behind the rear wheels. [Compare all five views with the OpenGL port](port-ae3d/visual/README.md) · [Watch the original drive](media/drive.mp4)

## Play

**Browser** — Run `node serve.mjs` from the repository root, open [localhost:8080](http://localhost:8080) in desktop Chrome or Edge and start the game. The server supplies the assets, so opening the HTML file directly won't work. Phones and tablets get a video.

**Apple Silicon** — Unzip `Rally-Simulator-macOS-arm64.zip` and open **Rally Simulator.app**. The tested build requires macOS 27.4 or later. Vulkan prepares shaders on first launch. This took up to 14 seconds in the package tests. The app is ad-hoc signed for local testing. macOS may block a downloaded copy because it lacks Apple notarization.

**Debian amd64** — Run `./rally` in the extracted archive or start the installed game from the games menu. See the [Debian player guide](port-ae3d/PLAY.md).

The native packages are local build outputs. [Build from source](#build-the-desktop-game) to create them. Neither Node nor Python is needed to play the native game.

## Controls

The car starts on autopilot. Press an arrow key or WASD to take over.

| Control | Action |
| --- | --- |
| ↑ / ↓ or W / S | Accelerate / brake, then reverse |
| ← / → or A / D | Steer |
| Space | Handbrake |
| P / R | Toggle autopilot / reset on the road |
| C or 1–5 | Cycle views or select behind driver, driver's eyes, chase, cutaway or windscreen |
| Drag / scroll in cutaway | Orbit / zoom |
| Q / M / H | Change quality / mute / help |
| Enter / U (native) | Pause / toggle HUD |

The native gamepad bindings use the left stick for steering, right and left triggers for throttle and brake, and A or the right bumper for the handbrake. Automated tests simulate a controller. Physical hardware remains unverified.

## How closely does the port drive?

The native game implements the vehicle model in Aether. The [comparison test](port-ae3d/test.cjs) runs the original JavaScript physics against a [native trace](port-ae3d/src/check.ae). Both simulations start from reset and follow the same autopilot for 150 simulated seconds.

| Measurement | Three.js original | Native Ae3D |
| --- | ---: | ---: |
| Physics updates per second | 240 | 240 |
| First lap from rest | 71.283 s | 71.283 s |
| Second lap | 69.667 s | 69.667 s |
| Highest sampled forward speed | 113.87 km/h | 113.87 km/h |
| Camera views | 5 | 5 |
| Quality presets | 5 | 5 |

The replay covers **36,000 physics ticks**, sampling the car every 30 ticks. Across the track, replay and four handling tests, all **18,705 values** agreed within the test tolerance of 0.00001. The largest absolute difference was about 9.71 × 10⁻⁹. A separate check of **1,661** terrain boundaries found a maximum height difference of **2.46 mm**, within the 4 mm allowance.

## Rendering performance

The native game averaged **60 FPS** on an Apple M6 at 960 × 540 with a 60 Hz display. At High, 99% of frame intervals were at most 16.7 ms across a lap switching between cockpit and chase views. The simulation ran at 240 Hz.

| Renderer and hardware | Resolution | Quality | Frame time |
| --- | --- | --- | ---: |
| Three.js · RTX 5090, full-size assets | 1920 × 1080 | Highest | ~14 ms median |
| Three.js · Radeon 740M | 1600 × 900 window | Medium / Low | 26 / 19 ms |
| Ae3D · Apple M6, Vulkan | 960 × 540 | High / Maximum | 16.7 / 16.8 ms at the 99th percentile |

The machines, render resolutions and timing statistics differ. These runs show what each setup achieved. They cannot establish a speedup from porting. [Test conditions and reproduction commands](port-ae3d/PROGRESS.md)

## Build the desktop game

Place this checkout beside [Ae3D](https://github.com/aether-lang-dev/ae3d) with its aephysics and ae2d submodules initialized. Install Aether, the engine's native dependencies, Git, tar, Python 3, NumPy, Pillow with WebP support and glslangValidator. See the [build and packaging guide](HANDOVER.md) for the tested toolchain and package dependencies.

```sh
./port-ae3d/build.sh
./port-ae3d/build/rally
```

The build converts the artwork, compiles Vulkan shaders and runs native checks. For a development build use `./port-ae3d/build.sh --quick`. Keep the generated art, effects and resources beside the executable.

Run the original physics tests and compare the native trace after building.

```sh
node test/physics.cjs
node port-ae3d/test.cjs
```

[Architecture](PORTING_APPROACH.md) · [Verification](port-ae3d/PROGRESS.md) · [Known limitations](GAPS.md) · [Remaining work](PLAN.md)

## Credits and licensing

The original game is a learning project inspired by the rally clip on [OpenAI's Voyager page](https://openai.com/index/voyager/). It is unaffiliated with OpenAI and includes none of the clip's footage or files. The original code was written with Claude Opus 5.6.

The [code is MIT licensed](LICENSE). Plants and ground textures include CC0 scans from Poly Haven. The driver and glove assets are for this project only. See [asset sources and terms](ASSETS.md).
