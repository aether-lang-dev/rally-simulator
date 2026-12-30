# Rally native port roadmap

Updated 27 December 2026 on `aether-port`. Last verified playable revision **`d0e41d0`** on Debian 12 amd64. Mac Vulkan presentation verified at `b9697bd` on Apple M6. **Prioritize Vulkan on Metal, especially intermittent long frames.** Start with the [Mac handover](HANDOVER.md).

## Completed on the Chromebook

| Workstream | Verified result |
|---|---|
| Native migration | One Aether and Ae3D executable runs the 240 Hz simulation, input, rendering, HUD and audio. The Node launcher and socket bridge are gone. The browser remains the reference. |
| Startup and performance | The driving clock waits through two startup swaps. [Lap and grass tests](port-ae3d/tools/profile_lap.py) measure frame intervals, camera changes, RSS and simulation drift. Graphics initialization still takes a few seconds. |
| Driver and cockpit | Original glove topology, 168 mm grip radius, moving wrists and shoulders, dashboard, mirrors, wet glass and linked wiper. [Steering checks](port-ae3d/visual/README.md#steering-checks) cover both extremes of the reference lap. |
| Exterior and studio | Curved shell, rear fittings, wheels and suspension cutaway. All five views have [matched browser and OpenGL captures](port-ae3d/visual/README.md). |
| Environment | Layered forest, verge flattening, drainage, valley mist, wet road and crosswind. Collision placement and physics still match the reference tests. |
| Mac distribution | [Apple Silicon app and ZIP](README.md#apple-silicon-app) with ad-hoc signing for local tests. |
| Debian distribution | [Portable archive and Debian package](README.md#debian-amd64-packages) built and tested after extraction. The binaries are local build outputs. No GitHub release was published. |

The last High lap on virgl averaged **43.4 FPS and 239.997 Hz** over 71.29 seconds. The slowest frame took 50.8 ms. The lowest one-second interval was 35 FPS. This is one Chromebook run. See [the progress log](port-ae3d/PROGRESS.md#forest-and-weather) for the measurements.

## Remaining work in order

1. **Check Mac display compatibility.** Immediate presentation paced to the game window avoided the [FIFO drawable wait](port-ae3d/PROGRESS.md#mac-drawable-wait) on the 60 Hz ASUS. Check for tearing and verify other refresh rates and mixed displays. The 345 ms hitch is unresolved. Correlate the next automatic stack sample with the slow-frame sections and Metal counters before changing rendering quality.
2. **Verify live input and sound.** Mac device playback and symlink smoke tests passed. Verify audible balance, mute, pause and physical controls. Retest Linux startup when available.
3. **Close Vulkan visual gaps one at a time.** The extended forest, layered hills, wet shoulders and procedural paint and rear glass reflections are in place. The lower fir layer and forested ridges share the skyline. Look for shimmer on the ridge tips in motion. Glass, paint and the nearby road use a directional estimate of tree cover. Individual reflected trees remain approximate. Compare the shared hooks against the OpenGL-only effects before assuming a backend bug. Keep the original browser and the Linux OpenGL path playable.
4. **Measure on hardware.** Repeat the portable lap and grass trials across quality settings. Work towards a steady 60 FPS using comparable settings and frame-time percentiles. Test a physical controller when available. Existing controller checks inject inputs.
5. **Polish and release.** Revisit the pale band at the far meadow, reflection approximations and frame spikes. [Cloud generation now overlaps stage setup](port-ae3d/PROGRESS.md#vulkan-cloud-startup). Mac builds [prepare the local pipeline cache](port-ae3d/PROGRESS.md#moltenvk-pipeline-preparation). The [destination Mac helper](port-ae3d/PROGRESS.md#destination-mac-first-launch) can run in the player’s desktop session. Verify the ZIP on a second physical Mac. Retest Debian packaging after portability changes. Developer ID signing, notarization and public release remain separate decisions.

## Keeping this current

Update this page when priorities or completion status change. Append dated evidence to [PROGRESS.md](port-ae3d/PROGRESS.md), keep reproducible dependency issues in [GAPS.md](GAPS.md) and replace [HANDOVER.md](HANDOVER.md) at each machine or session change. Record the last working revision, tests run, unresolved issues and first next check. Keep the [porting approach](PORTING_APPROACH.md) for the method and technical reference.
