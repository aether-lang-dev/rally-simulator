# Verification and measurements

Run these commands from the repository root after [building](../HANDOVER.md). The generated traces and packages stay in `port-ae3d/build/`.

## Driving model

```sh
node test/physics.cjs
(cd port-ae3d && ./build/check && ./build/check_controller)
node port-ae3d/test.cjs
```

The native check writes `reference.bin`. The [JavaScript comparison](test.cjs) reads it in order and fails on missing or extra samples. It checks 8,305 track values, 9,600 vehicle values from 1,200 autopilot observations and 800 values from four handling tests. The two lap times and peak sampled speed are in the [README](../README.md#how-closely-does-the-port-drive).

The 1,661 boundary heights have their own 4 mm tolerance. Tiny rounding differences at a segment boundary can select the adjacent road tangent. The native checks also test the 240 Hz driving clock at 8 and 144 rendered frames per second, pause, reverse and injected controller input.

## Rendering

Run `./port-ae3d/smoke.sh` on a desktop with Pillow available. It launches via a symlink and checks contrast, lower cockpit visibility and five distinct camera images. On Linux without a desktop use `xvfb-run -a ./port-ae3d/smoke.sh`. Check stderr for stale shader warnings even if contrast passes.

The [visual guide](visual/README.md) gives the tick counts and browser console commands for matched shots. Reproduce the README's Vulkan frame with

```sh
AE3D_API=vulkan RALLY_QUALITY=2 RALLY_VIEW=3 RALLY_HUD=0 \
RALLY_CAPTURE_TICKS=5760 AE3D_SNAPSHOT=/tmp/rally-chase.png ./port-ae3d/build/rally
```

## Frame pacing

```sh
AE3D_API=vulkan RALLY_QUALITY=2 python3 -Bu port-ae3d/tools/profile_lap.py
swift port-ae3d/tools/check_drawables.swift --laps 1
```

The Python trial drives one mixed-camera lap and a grass recovery. Save `profile-lap.log` and `profile-grass.log` before repeating. The Swift watchdog runs on a Mac desktop. If frame reports stop for 100 ms, look under `build/watch-*/hitch-*.sample` for a stack sample and correlate it with engine timings and MoltenVK counters.

| Apple M6, Vulkan, 960 × 540 at 60 Hz | Lap average | 99th percentile | Longest frame |
| --- | ---: | ---: | ---: |
| High, mixed-camera lap | 60.0 FPS | 16.7 ms | 20.1 ms |
| Maximum, mixed-camera lap | 60.0 FPS | 16.8 ms | 22.7 ms |

These are individual runs. The High lap took 71.28 seconds with 464.8 MiB sampled peak RSS and zero audio underruns. They exclude the two warm-up frames. High and Maximum are quality levels 2 and 4. A fixed level disables automatic quality changes. The timing data do not measure uncapped throughput.

## Mac packaging

```sh
python3 -B port-ae3d/tools/check_first_launch.py
python3 -B port-ae3d/tools/profile_startup.py --pipelines
python3 -B port-ae3d/tools/check_mac_package.py
```

The first test uses a read-only game folder and fresh user directories. The second alternates empty and prepared Vulkan caches on the same machine. Neither clears the OS driver cache. The last requires the [Mac ZIP](../HANDOVER.md#apple-silicon-app) and verifies it before and after play.
