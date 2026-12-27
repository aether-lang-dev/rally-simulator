# Rally native port roadmap

Updated 27 December 2026 on `aether-port`. Last verified playable revision **`d0e41d0`** on Debian 12 amd64. **Next up is macOS launch and hardware Vulkan through MoltenVK.** Start with the [Mac handover](HANDOVER.md).

## Completed on the Chromebook

| Workstream | Verified result |
|---|---|
| Native migration | One Aether and Ae3D executable runs the 240 Hz simulation, input, rendering, HUD and audio. The Node launcher and socket bridge are gone. The browser remains the reference. |
| Startup and performance | The driving clock waits through two startup swaps. [Lap and grass tests](port-ae3d/tools/profile_lap.py) measure frame intervals, camera changes, RSS and simulation drift. Graphics initialization still takes a few seconds. |
| Driver and cockpit | Original glove topology, 168 mm grip radius, moving wrists and shoulders, dashboard, mirrors, wet glass and linked wiper. [Steering checks](port-ae3d/visual/README.md#steering-checks) cover both extremes of the reference lap. |
| Exterior and studio | Curved shell, rear fittings, wheels and suspension cutaway. All five views have [matched browser and OpenGL captures](port-ae3d/visual/README.md). |
| Environment | Layered forest, verge flattening, drainage, valley mist, wet road and crosswind. Collision placement and physics still match the reference tests. |
| Debian distribution | [Portable archive and Debian package](README.md#debian-amd64-packages) built and tested after extraction. The binaries are local build outputs. No GitHub release was published. |

The last High lap on virgl averaged **43.4 FPS and 239.997 Hz** over 71.29 seconds. The slowest frame took 50.8 ms. The lowest one-second interval was 35 FPS. This is one Chromebook run. See [the progress log](port-ae3d/PROGRESS.md#forest-and-weather) for the measurements.

## Remaining work in order

1. **Launch on the Mac.** Record the actual machine, toolchain and engine revisions. Check an Ae3D Vulkan example, then build Rally and make asset discovery portable. Pass when a native executable launched outside the checkout renders a visible driving frame with assets and sound. Keep Linux launch working.
2. **Establish the Vulkan baseline.** Run all five views, inspect the dashboard, driver, wheels and rain, then save matched captures separately from the Linux references. Determine whether the [software Vulkan failure](GAPS.md#ae3d-rendering) reproduces on the Mac. Record the result even if it does not.
3. **Close Vulkan visual gaps one at a time.** Prioritize any black or missing geometry, then pose, glass and wet road, lighting and vegetation. Compare the shared hooks against the OpenGL-only effects before assuming a backend bug. Keep the original browser and the Linux OpenGL path playable.
4. **Measure on hardware.** Make the Linux lap profiler portable or report memory separately. Verify the 240 Hz clock, camera changes and grass recovery. Work towards a steady 60 FPS using comparable settings and frame-time percentiles. Test a physical controller when available. Existing controller checks inject inputs.
5. **Polish and release.** Revisit the pale band at the far meadow, reflection approximations, startup cost and frame spikes. Retest Debian packaging after portability changes. Mac packaging and public release publication remain separate decisions.

## Keeping this current

Update this page when priorities or completion status change. Append dated evidence to [PROGRESS.md](port-ae3d/PROGRESS.md), keep reproducible dependency issues in [GAPS.md](GAPS.md) and replace [HANDOVER.md](HANDOVER.md) at each machine or session change. Record the last working revision, tests run, unresolved issues and first next check. Keep the [porting approach](PORTING_APPROACH.md) for the method and technical reference.
