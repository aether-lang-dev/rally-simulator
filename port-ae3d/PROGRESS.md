# Native port progress

[Roadmap](../PLAN.md) · [Mac handover](../HANDOVER.md) · [Dependency gaps](../GAPS.md)

This is a chronological engineering log. Older entries describe their own builds, including superseded measurements and implementation details. For the latest Debian results see [forest and weather](#forest-and-weather) and [distribution](#debian-distribution).

## Baseline

The first playable version used a Node launcher and one synchronous request per rendered frame. The old 100 ms cap lost simulation time below 10 FPS. Historical captures are preserved separately from the smoke tests.

[First live virgl capture](shots/early-virgl.jpg) · [Chase](shots/early-chase.png) · [Cabin](shots/early-cabin.png)

## Native migration

[Native cabin](shots/native-cabin.png) · [Native chase](shots/native-chase.png)

- Track, surface sampling, vehicle, four suspension corners, gearbox, tyres, autopilot, steering and lap timing run in Aether.
- The build and runtime no longer depend on Node. The original browser game remains intact as a regression reference.
- The original compact driver, cabin and plant assets feed the offline converter. The OpenGL driver uses the original skin weights, a two-link arm pose and moving gloves. The native scene includes dashboard instruments, projected rain, a wiper and GPU foliage.
- The native trace matched 18,705 JavaScript samples within 0.00001 absolute error. This comparison covers 150 seconds of autopilot and four manual scenarios, including reverse and handbraking. A separate check of 1,661 exact segment boundaries found a maximum height difference of 3.90 mm.

## Verification on Debian x86-64

The optimized OpenGL build ran two 110-frame trials on Mesa virgl (Intel ADL GT2) at the default 960×540 window size. The one-second reports showed 47 and 60 FPS in chase and 14–20 FPS in the cabin. Simulation throughput was 239–240 ticks/s, with under 0.07 ms per frame spent advancing physics. These are short runs. The cabin fell below target in those trials.

All five OpenGL views produced captures under Xvfb. The software Vulkan driver rendered the driver view, with visible noise in the dark cabin. A separate native manual-control run under Xvfb switched from autopilot to manual, changed camera and displayed help. A trace of execve and socketpair recorded only the game launch.

## Live cockpit instruments

[Over the shoulder on virgl](shots/live-cabin.png) · [Driver view on llvmpipe](shots/live-driver.png)

The steering column carries an emissive display with gear, speed, RPM rounded to hundreds and ten shift lights. View 2 shows the entire display. The driver's glove can obscure the right edge in view 1. The driver and windscreen cameras share the lower aim point. Native tests cover rain clearing through both blade reversals.

On the same virgl desktop at 960×540, the optimized cockpit replay measured 60.4 and 60.0 FPS in its two full passes. A separate 900-frame wall-clock run in view 1 reported 9 FPS in the first second and 48–61 FPS thereafter, with 239–241 physics ticks/s throughout. The five-camera Xvfb smoke test ran concurrently. Startup and longer drives still need profiling. These measurements do not isolate a single cause for the earlier slow frames.

## Steering wheel and cockpit comparison

| Browser cover | Native OpenGL on virgl |
| --- | --- |
| ![Cover](../media/cover.jpg) | ![Native cockpit](shots/wheel.png) |

The cameras show different points on the course. Reproduce the native frame from the repository root with `RALLY_HUD=0 RALLY_BENCH=1 AE3D_SNAPSHOT=/tmp/cabin.png ./port-ae3d/build/rally`. Press U during normal driving to toggle the panel.

View 1 now looks farther up the road. The wheel has tapered spokes, a recessed hub, six fasteners, a curved stripe and four controls. The glove mesh uses 13,912 triangles per hand. OpenGL adds dashboard grain and a seam. At this stage the driver had visible helmet and glove artefacts, the pillars obscured more of the road than in the cover, and the rain lacked refraction.

The refreshed optimized build measured 60.6 and 60.1 FPS in the full passes with the HUD hidden. The previous build with its original assets and HUD enabled measured 36.6 and 33.7 FPS earlier in the same session. The runs had different loads and conditions, so these numbers cannot establish a speedup.

## Forest, weather and exterior pass

| Browser cover | Native OpenGL replay |
| --- | --- |
| ![Cover](../media/cover.jpg) | ![Cockpit](shots/forest-cabin.png) |

[Chase at 769 m](shots/forest-chase.png) · [Exterior livery](shots/forest-orbit.png)

The forest now has a second layer of young firs and ferns. The wet film varies across the wheel paths and shoulders. An Aether screen shader samples the rendered scene through drops and clears them as the blade passes. The driver's helmet retains the original visor layers. The coupe has tinted glazing, side numbers, alloy wheels, brake lights and rear tyre spray. Reflections are approximate. The gloves and tree silhouettes still differ from the cover.

### Virgl pacing

The old benchmark reset the rendering variant after the last measured pass, hiding the glass in its screenshot. The new snapshot holds the full scene. Both timed full passes measured 60.0 FPS with the new frame cap. A separate real-time test used 1,800 frames per view. The combined command terminated during the second launch, so chase ran separately.

| Camera | First interval | Subsequent intervals | Mean FPS after startup | FPS range after startup | Physics ticks/s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cabin | 48 | 29 | 59.8 | 56–60 | 239–240 |
| Chase | 46 | 32 | 53.8 | 49–59 | 239–241 |

Both drives stayed above 30 FPS in every reported interval. Chase still falls short of a steady 60. These tests cover about half a minute per view. The previous synced run dropped below 2 FPS on the same virgl desktop. The default OpenGL executable now requests swap interval zero and uses the engine's 60 FPS cap. This can introduce tearing. Use `RALLY_VSYNC=1` to restore display sync.

## Windscreen and verge clearance

The [wiper assembly](shots/wiper.png) rotates about a fixed spindle 30 mm below the windscreen. A rubber edge, backing strip and linked carrier sweep the pane between 90 and 660 mm from the spindle. Both rain paths use the same circular sweep.

| Compression disabled | Compression enabled |
| --- | --- |
| ![Shrubs through cabin](shots/verge-before.png) | ![Clear cabin](shots/verge-after.png) |

These captures use a temporary test build parked on shrub 26 of the first section at the same wiper phase. The normal game always compresses shrubs and young firs that overlap the rotated car footprint. Their roots stay fixed and their height recovers over 1.25 simulation seconds. Mature trunks keep their original collision behaviour.

## Driver wrists and water film

[Clockwise lock](shots/wrist-right.png) · [Anticlockwise lock](shots/wrist-left.png) · [Driving on virgl](shots/water-film.png)

The two lock captures use a test build with the steering angle fixed at ±1.75 radians. The OpenGL driver and glove cuffs share wrist and elbow targets. The driver's-eye view hides the helmet and keeps the sleeves. The glove conversion retains cuff weights and adds an inner lining at the sleeve opening.

The refraction pass tracks the last blade crossing on both strokes. A brief blur follows the rubber and curved streaks fade more slowly. These effects use the default OpenGL shaders. Vulkan and the standard-material fallback retain static posing and simple rain.

In a 360-frame cockpit drive on virgl the first interval reported 36 FPS. The next five reported 59–60 FPS and physics stayed at 239–241 ticks/s.

## Cutaway, controls and camera pass

[Studio](shots/studio.png) · [Drop view](shots/drops.png)

View 4 exposes steering links, moving dampers and springs. View 5 isolates windscreen drops. Chase follows the car over crests and the driver's view responds to steering. The sequential lever kicks with gear changes and the handbrake pivots with manual input.

The 360-frame cockpit run on virgl began at 29–42 FPS on High. Automatic quality selected Medium and the last four intervals reported 50–53 FPS at 239–241 physics ticks/s. Controller checks use injected input. Physical gamepad testing remains open.

The quoted windscreen shader adds a short radial blur at speed. Mirrors and road reflections remain approximations. The wiper sound could not be saved locally and is absent from this build.

## Aether mesh shaders

The road, foliage and cabin now use paired Aether quotes. The windscreen already used a quoted fragment pass. Run `./check-shaders.sh` to inspect the generated mesh programs.

Compared the last frames of two `RALLY_BENCH=1 RALLY_HUD=0` runs on virgl, before and after migration. At 960 × 541, 93.15% of RGB pixels matched exactly. Mean absolute channel difference was 0.188 out of 255. The two full cockpit passes took 24.36 and 23.99 ms/frame before, 24.05 and 27.11 ms/frame after. This comparison checks one camera and does not establish a speed improvement.

## Vulkan shader pass

The windscreen uses the same Aether quote on both backends. Vulkan now runs lit hooks for the driver, gloves, cabin, asphalt and vegetation. The ten generated SPIR-V stages passed validation. The optimized OpenGL build passed all five camera checks, including the lower cockpit check.

In a single llvmpipe session, switching through all five views showed the wet road, tail lamp glow, driver in the studio and wiper streaks. The dashboard and parts of the car were black. Software Vulkan ran at 1–4 FPS in this test. Keep OpenGL selected for driving. See [GAPS.md](../GAPS.md) for reproduction details.

## OpenGL forest, cockpit and rain

The [forest view](shots/forest-detail.png) shows instanced timber, stones and grass. All four plant species have close and middle distance meshes and eight distinct, populated distant views.

The [cockpit view](shots/canopy-light.png) uses four estimates of exterior light from tree coverage. Switching SSR on at High changed the road in matched benchmark captures. The reflection plane follows road height but cannot match every slope. See [GAPS.md](../GAPS.md) for both limitations.

The [glass diagnostic](shots/wind-trails.png) shows outward-moving rain trails. Travel continues across lap boundaries and freezes on pause. All 18,705 physics samples matched the JavaScript reference within tolerance.

On Chromebook virgl at 960 × 540 the optimized run recorded 239–241 physics ticks per second. Adaptive quality stepped down from High through Medium to Low, reaching 51 FPS in the final two intervals.

The optimized OpenGL executable passed all five smoke-test views under Xvfb, including the lower cockpit brightness check.

## Wind, tyres and reflective glass

The native mixer now plays wind with forward speed and blade friction with the cube of the absolute sweep speed. Mute and pause silence both loops. Tyre gain follows slip, wheelspin, handbrake and speed. Crossing the road edge lowers the bandpass centre from 1050 to 380 Hz and adds rolling noise. A one-second Ae3D recording contained 48,000 stereo frames with no clipped samples.

The OpenGL door mirrors and visor reflect a moving procedural forest. In a fixed-camera offscreen test of the emitted driver shader, advancing travel by six metres changed 21,279 pixels on a convex mirror test mesh and 15,740 on the imported visor at 360 × 180. Resetting travel reproduced both initial images exactly. Rebuild the posed mesh to pick up the visor flag when updating from an older build.

All five optimized OpenGL views passed the smoke test. The [driver view](shots/door-mirror.png) shows the left mirror at the edge of the windscreen.

## High quality on Chromebook OpenGL

Aether 0.1025.0, Ae3D `42be86e1`, aephysics `a60db27`, virgl on Mesa Intel ADL GT2, requested window 960 × 540. The optimized pre-change cockpit ran at 33.0 FPS over 11 one-second intervals following startup. The eight-pass development benchmark isolated individual drawing costs. The full-scene readings varied between runs, so small differences do not establish a GPU speedup. Hiding the dashboard consistently made the scene slower.

The [exterior preview](shots/exterior-preview.png) shows the shared texture used in the cabin and on the road. The fixed-frame test measured a mean absolute channel change of 9.02 on the dashboard and 7.95 on the asphalt on llvmpipe. Toggling the asphalt layer alone left the dashboard unchanged. The port keeps the full 240 Hz simulation, with 18,705 reference samples within tolerance.

After camera culling and the exterior lighting and road changes, the optimized 600-frame High drive averaged 33.6 FPS in the cockpit (30–35 after startup) and 27.6 in chase (26–30). Turning off either the secondary view or screen-space reflection alone still left chase below 30 FPS on average.

A paired High test compared the original material and [quoted tyre mist](shots/chase-mist.png) in the same optimized executable. In separate 420-frame chase runs the averages after startup were 31.5 and 37.0 FPS respectively. The lighter shader retains the same 240 spray particles and their ballistic motion. The benchmark uses elapsed time for driving, so faster runs cover less road in a fixed frame count.

Final check with `RALLY_QUALITY=2 AE3D_FRAMES=600 ./profile.sh` on virgl. The cockpit averaged 34.9 FPS (30–38) and chase 37.5 (37–39) after the first interval in each view. Startup measured 26 and 28 FPS respectively. Physics stayed at 239–241 ticks/s. These are one-second samples in short runs on this host, not minimum instantaneous frame rates or whole-lap guarantees.

## Five-view visual pass

The [matched comparison](visual/README.md) now covers the revised clearings and skyline, cockpit controls, gravel shoulders, rear spray, wiper timing and suspension studio. The original native captures remain in `31cf472`.

With Aether 0.1025.0 and Ae3D 42be86e1 on virgl, two High runs of 360 frames measured 2 FPS in the first cockpit interval and 13 FPS in the first chase interval. The next eight intervals averaged 42.0 FPS in the cockpit and 40.4 FPS in chase. Physics held at 239–241 ticks/s. These short runs show a startup hitch and cover only the opening section of the stage.

## Chromebook startup and full lap

On virgl with High quality, the first two frames took 208 and 172 ms. The car now waits at reset through both swaps. Launch to the driving clock took 2.51 s, including 1.35 s in device and backend initialization. A separate pair of six-frame tests measured 2.10 s for that phase with a fresh Mesa cache and 1.13 s on reuse. The change prevents a jump in simulation time. The graphics startup cost remains.

Running `python3 port-ae3d/tools/profile_lap.py` gave 71.29 s for one lap, 46.3 FPS overall, 239.993 Hz and 366.8 MiB peak resident memory. Frame intervals were 21.2 ms median, 27.5 ms at p95 and 36.2 ms at p99. The slowest frame was 94 ms behind the driver at 814 m. The lowest reported one-second rate was 34 FPS. Seven camera changes took up to 32.9 ms for the first frame in the new view.

The six-second grass recovery started 4.6 m from centre and ended 0.91 m from centre at 41.8 FPS and 239.983 Hz. It tests a standing start on grass. A high-speed excursion could behave differently.

## Exterior fidelity

Compare the [mirror mount](visual/native-2-2400.png), [tail](visual/native-3-5760.png) and [wheels](visual/native-4-0.png) with the previous captures at `96a83c3`. The browser reference frames are unchanged.

After an interrupted trial, a complete High lap on Chromebook virgl took 71.29 s at 49.0 FPS and 239.987 Hz. The previous run averaged 46.3 FPS. Host load varies, so these runs alone cannot establish a speedup. Median, p95 and p99 frame intervals were 20.0, 27.0 and 30.6 ms. The worst was 88.5 ms in chase at 932 m. Peak RSS was 371.2 MiB. The grass run recovered from 4.60 m off centre to 0.95 m in 6.02 s.

## Driver and windscreen

The [steering captures](visual/README.md#steering-checks) show both extremes of the reference lap. The generated rim and palm centres now share the original 168 mm radius. Keeping the source glove topology removes small holes at the knuckles. The driver responds to braking and lateral load, with shoulder position shared between the arm solver and sleeve shader. Both strokes leave a fading film and the projected rain shader blends nearby beads within a cell. This is a visual approximation of coalescence.

A High lap on virgl took 71.31 s at 46.7 FPS and 239.991 Hz, with 405.3 MiB peak RSS. The preceding exterior run recorded 49.0 FPS and 371.2 MiB. These figures include all changes and variation in host load. Frame times were 21.0 ms median, 28.3 ms at p95 and 32.3 ms at p99. One frame took 146.9 ms in view 2 at 465 m. The lowest one-second interval was 33 FPS on the lap and 29 FPS during grass recovery. The pilot returned from 4.60 m off centre to 0.93 m in 6.01 s.

## Forest and weather

The [matched comparison](visual/README.md) covers a denser verge, the drainage ditch, layered mist and wet tyre wakes. Ae3D supplies a shared wind vector for falling rain, tyre mist and the quoted foliage shaders. The dry trunks and rock meshes stay still. Extra decorative placements use independent samples to preserve the collision grid.

The High lap on virgl took 71.29 s at 43.4 FPS and 239.997 Hz. Peak RSS was 386.1 MiB. The previous driver pass averaged 46.7 FPS. Median, p95 and p99 intervals were 22.7, 30.5 and 34.9 ms. The worst frame was 50.8 ms at 1,407 m. The lowest one-second interval was 35 FPS. Grass recovery averaged 39.8 FPS and ended 0.92 m from the centreline.

## Debian distribution

On 27 December 2026, revision `d0e41d0` was the last verified playable build on Debian 12 amd64. The engine was Ae3D `42be86e1` with aephysics `a60db27` and Aether 0.1025.0. Native, browser physics, GLSL, SPIR-V generation, OpenGL smoke, exterior lighting and comparison viewer checks passed. No hardware Vulkan run was made.

[package.sh](package.sh) built a portable tarball and a Debian package, about 46 MiB each. [check-package.sh](check-package.sh) verified SHA256SUMS, extracted both under `/tmp`, compared the executables and captured all five views across the two formats under Xvfb with an empty development environment and mesh caching disabled. APT simulated installation successfully. The package was not installed system-wide or published. The [build outputs](../README.md#debian-amd64-packages) live under the ignored `port-ae3d/build/dist/` on the Chromebook.

## Mac hardware Vulkan · 27 December 2026

Rally `559fc36`, macOS 27.4 arm64, Aether 0.1034.0, Ae3D f66c4b1a, aephysics d6fc4b99. The cube reported Apple M6 Vulkan 4x MSAA and Rally reported 1x. Native, controller, shader and five symlink smoke checks passed. Node matched 18,705 samples with maximum absolute error 9.72e-9 or less and 1,661 boundary heights within 2.462 mm.

From the repository root reproduce the first of the [five matched captures](../HANDOVER.md#diagnose-what-the-mac-actually-renders) with

```sh
game="$PWD/port-ae3d/build/rally"
shots="$PWD/port-ae3d/build/mac-vulkan"
mkdir -p "$shots"
(cd /tmp && AE3D_API=vulkan RALLY_QUALITY=2 RALLY_HUD=0 RALLY_VIEW=1 RALLY_CAPTURE_TICKS=360 AE3D_SNAPSHOT="$shots/1-360.png" "$game")
```

Views 1, 2 and 5 show gloves, instruments and dashboard. View 3 has visible rear lamps and less spray than Debian OpenGL. View 4 shows spokes and suspension against a darker studio. The first conspicuous discrepancy is the striped wiper sweep, especially the bright teal arc in view 5. Keyboard driving, audible output and Linux startup remain unverified in this pass.

## MoltenVK wet glass and timing

At `dec96e6`, launch with `./port-ae3d/build/rally` on macOS. With AE3D_API unset all five smoke views reported Vulkan on Apple M6. Matched captures in build/mac-wet compared with build/mac-vulkan and refraction-off controls in build/mac-no-refraction show much fainter bands in views 1 and 2 and a dark cleared arc in 5. The Node oracle matched all 18,705 samples.

`RALLY_QUALITY=2 python3 port-ae3d/tools/profile_lap.py` measured 71.29 s, 113.6 FPS, 239.990 Hz, p50/p95/p99 of 8.4/9.5/16.8 ms and sampled peak RSS 388.6 MiB. View 1 had a 1027 ms frame at 75 m. Grass recovery passed at 49.6 FPS with a 1029 ms frame. A repeat passed at 60.1 FPS, worst 25 ms. Both reached 4.60 m offset. The cause of the stalls remains open.

## Vulkan canopy and frame traces

At `6e95594` run `RALLY_QUALITY=2 python3 port-ae3d/tools/profile_lap.py` on Mac. The profiler keeps the five slowest frame breakdowns and reports local cadence around frames of 100 ms or more. CPU submission and GPU work can overlap, so do not add them.

The prior lap stalled at 5.47 s, for 1027 ms, with the adjacent 60-frame windows averaging 60.0 and 120.9 FPS. Grass stalled at 5.71 s for 1029 ms on its last frame. The original logs lacked engine timings. Five instrumented grass repeats and a baseline lap peaked at 33.6 ms. In the baseline lap's slowest frame Vulkan submission took 32.8 ms, simulation 0.17 ms and GPU scene work 6.64 ms. This does not identify the cause of the original stalls. With AE3D_PRESENT=immediate requested the revised grass trial peaked at 17.8 ms.

Compare build/mac-wet with build/mac-canopy at the [five fixed poses](../HANDOVER.md#diagnose-what-the-mac-actually-renders). The shared surface hook uses the stage tree grid for cabin fill and shades foliage from root to crown. The extra verge clumps share the bending path and leave collision seeds alone. Point sprites expand and fade behind the rear tyres. Use RALLY_MIST=0 to compare with the old Vulkan wake. The distant treeline still looks flat.

Final High lap on Apple M6 ran 71.29 s at 60.0 FPS and 239.993 Hz. Median, p95 and p99 were 16.7, 17.1 and 17.3 ms. The worst frame was 33.6 ms, including 32.8 ms in submission. Seven camera switches peaked at 23.6 ms. Recovery averaged 60.1 FPS, worst 20.5 ms, returning from 4.60 m to -0.92 m. None of three laps and eight grass trials in this pass exceeded 100 ms.

## Vulkan treeline and wet surfaces

At `ca25d71`, use the [Mac capture loop](../HANDOVER.md#diagnose-what-the-mac-actually-renders) with `AE3D_API=vulkan` and `RALLY_QUALITY=2`. Compare local build/mac-before-finish and build/mac-finish at chase ticks 360, 2400, 5760, 10100 and 14526. Two additional rows of firs fill the gaps behind the verge. The 155 m Vulkan far plane leaves room for crowns to drop behind the terrain. Wet gravel breaks up the dark shoulders. A shared procedural environment brightens the rear glass and paint according to the viewing angle. The browser still has more layered hills and finer vegetation. See [shader details](../PORTING_APPROACH.md#vulkan-shaders).

The intermediate 105 m build captured the stall in build/profile-stall-105m.log. In frame 208 at 3.40 s and 35 m the engine measured 1028.59 ms in the loop, 1016.88 ms in Vulkan submission, 0.572 ms in simulation and 11.17 ms of GPU scene work. These timings overlap. Ae3D f66c4b1a brackets vkQueueSubmit directly in src/ae3d/vkframe/module.ae. The adjacent 60-frame windows averaged 60.0 and 120.9 FPS. The location of the wait is known. Its relationship to the cadence change needs investigation.

Final 155 m High run on Apple M6 (build/profile-stall-155m.log) averaged 117.5 FPS and 239.995 Hz over 71.28 s. Median, p95 and p99 were 8.4, 9.1 and 9.6 ms. Frame 59 at 0.90 s repeated the pause at a different location, 2 m. Of 1029.07 ms, 1015.46 ms were in vkQueueSubmit. Cadence changed from 61.9 to 120.9 FPS. The seven camera switches peaked at 11.0 ms. Recovery averaged 120 FPS, worst 9.6 ms, returning from 4.60 m to −0.91 m. All five camera smoke checks passed. The existing Node oracle matched 18,705 samples.

## Mac drawable wait

On Apple M6, MoltenVK 1.4.2 and a 60 Hz ASUS MX299, sampling the Rally process showed vkQueueSubmit reaching CAMetalLayer.nextDrawable through MoltenVK command encoding. The [MoltenVK swapchain image implementation](https://github.com/KhronosGroup/MoltenVK/blob/v1.4.2/MoltenVK/MoltenVK/GPUObjects/MVKImage.mm#L1454-L1482) times this call as drawable retrieval. [Apple documents the drawable pool wait](https://developer.apple.com/documentation/quartzcore/cametallayer). The counters locate the observed pause there. They do not explain why the window server withheld a drawable.

Requesting a hide during driving reproduced the problem. Simply covering the window changed cadence without reliably stalling. Max drawable retrieval across three short FIFO trials ranged from 1003 to 1009 ms. Asynchronous submission moved the stall to a fence, still 1019–1021 ms for retrieval. Limiting FIFO to 60 FPS passed the short trials but a later hide at 28 seconds still took 1009 ms. Immediate presentation and a 60 FPS cap reduced the same late trial to 14.2 ms max drawable retrieval. This is a Rally workaround. No installed MoltenVK or Ae3D files changed.

From the repo root run `swift port-ae3d/tools/check_drawables.swift`. It launches an uncapped FIFO control and the Mac default, requests window visibility changes, and saves build/drawable-uncapped.log and build/drawable-paced.log under port-ae3d. Corresponding .mvk.log files hold the MoltenVK counters separately so driver diagnostics cannot interrupt a driving sample. The default run must report active immediate mode (2), the startup display rate and a matching cap. The test flags a 100 ms or longer driving frame or drawable wait. The control may vary with the display and compositor.

Tree cards now stay fixed at their generated positions. From 103 to 145 m the surface hook thins coverage instead of lifting the canopy from underground as the car approaches. A nonzero model fade keeps the texture-only depth prepass from leaving black silhouettes. Five chase frames one second apart (ticks 5280 through 6240) are in build/mac-fade. Check for visible stippling in the far band.

One repeat at 54.36–54.89 s failed the 100 ms check with three driving intervals of 188, 345 and 103 ms. The maximum drawable wait across that lap was 35.4 ms. This does not match the one-second FIFO wait. The root cause of the shorter hitch remains open. Local logs are build/slow-gpu.log and build/slow-gpu.mvk.log. The regression now records the five slowest engine frames as well. No frame-time thresholds changed.

Final instrumented run at `b9697bd` passed. FIFO control waited 1003.616 ms for a drawable. Immediate presentation paced at 60 Hz peaked at 14.427 ms for drawable retrieval and 24.944 ms between driving updates. High lap ran 71.28 s at 60.0 FPS and 240.000 Hz with p99 16.8 ms. All seven camera switches took at most 16.8 ms for their first frame. Grass recovery and five camera smoke checks passed.

## Short hitch investigation

The old build/slow-gpu.log contains 187.6, 344.8 and 103.3 ms intervals in view 2 between 54.36 and 54.89 seconds. The corresponding Metal log recorded at most 35.4 ms for drawable retrieval. The whole-run command buffer and presentation maxima span submission to completion callbacks. They cannot identify a particular slow frame or prove the GPU spent that time executing a shader. See [MoltenVK queue timing](https://github.com/KhronosGroup/MoltenVK/blob/v1.4.2/MoltenVK/MoltenVK/GPUObjects/MVKQueue.mm#L490-L497) and [presentation timing](https://github.com/KhronosGroup/MoltenVK/blob/v1.4.2/MoltenVK/MoltenVK/GPUObjects/MVKImage.mm#L1550-L1584).

Run `swift port-ae3d/tools/check_drawables.swift` after rebuilding Rally. Lap tests flush every driving sample. The Mac test watches the file length through a separate reader. After 100 ms without progress it starts a one-second /usr/bin/sample recording of the test child and copies the engine and Metal logs after the run. Look in port-ae3d/build for hitch-paced-PID.sample and the two matching logs. The console records the byte offset of the last update. Only the first such pause triggers a sample. Short delays can end before the sampler attaches, and the sampler itself may affect subsequent frames. A confirmed sample interval of 100 ms or more still fails the paced test.

Pass `--sample-control` to check capture against the old uncapped FIFO path. This reproduced a 1025 ms frame and captured vkQueueSubmit waiting in CAMetalLayer nextDrawable. The paced lap finished at 60 FPS and 240 Hz with a 24.1 ms worst frame. The worst intervals between 1270 and 1320 m in three High runs were 16.72, 16.68 and 16.82 ms. Short tests with another Rally window and separate Metal compute work peaked below 27 ms. The 345 ms hitch remains unexplained.

A fourth lap started another Rally renderer at 53.12 s. The paced game held 60.0 FPS and 239.998 Hz, with a 26.5 ms worst interval at 1269 m and 19.4 ms maximum over 1270–1320 m.

### Repeated watchdog laps

Run `swift port-ae3d/tools/check_drawables.swift --laps 12` to repeat only the display-paced Mac trial. Each lap starts a new process, changes visibility twice and runs the full mixed-camera route at High. The first failure stops the batch. Each invocation prints its own build/watch-UUID directory with lap-N.log, lap-N.mvk.log and any captured stack. The normal no-argument test still includes the FIFO control.

Twelve consecutive monitored laps on the Apple M6 produced 51,336 driving samples. Worst interval was 30.416 ms and the maximum between 1270 and 1320 m was 16.848 ms. The original 345 ms hitch remains unresolved.

A further 24 laps with the committed repeat runner passed. Across both batches, 36 full mixed-camera laps averaged 60.0 FPS each. The 153,972 measured driving intervals (excluding each initial zero-tick sample) had p99 16.778 ms and maximum 32.769 ms. The worst between 1270 and 1320 m was 16.925 ms. No interval triggered the 100 ms threshold. A fresh trace from a failing run is still needed to identify the cause.

## Vulkan hills and rear glass

At `f7d3364`, Vulkan reuses the three circular ridge profiles from OpenGL at 139, 142 and 145 m. Each uses Ae3D's luminous material path with a baked haze colour because the ordinary fog reaches full strength at 100 m. The sky stays open for the weather pass. The rear pane projects its reflected ray onto a procedural canopy in world space. Individual tree positions are approximate. Nine heater wires now follow the glass in the shader to avoid intersecting the curved pane.

All five Mac Vulkan smoke views passed on Apple M6. Captured view 1 at tick 360 and view 3 at 360, 2400, 5760, 10100 and 14526. Compare 5760 with the browser reference and 10100 for the three ridges. The native driving and controller checks passed and 18,705 simulation samples matched the browser. Linux OpenGL was not retested.

At quality 2 the mixed-camera lap averaged 60.0 FPS over 71.28 s, with p99 16.7 ms and a worst frame of 30.7 ms in view 2. Grass recovery averaged 60.0 FPS with a 17.3 ms worst frame. The 345 ms hitch remains unexplained.

## Vulkan forest and reflections

At `6edd136`, the distant fir batch includes a younger tier, and the three circular ridges carry smaller treetop silhouettes. The new trees use independent hashes and leave the collision sequence intact. The existing 18 m daylight query estimates canopy coverage and its direction from trunk positions and heights. The rear glass, paint and nearby wet road use that estimate. The sky bands and fine branches are procedural, so individual reflected objects can differ from the scene.

Run `AE3D_API=vulkan RALLY_QUALITY=2 RALLY_VIEW=3 ./port-ae3d/build/rally` from the repo root. Checked view 3 at ticks 360, 2400, 5760, 10100 and 14526 and view 1 at 360. All five Vulkan smoke views passed on Apple M6. The native checks now test a turn beside a tree and open sky beyond it. Controller checks passed and 18,705 samples matched the browser. Linux OpenGL was not retested.

The quality 2 lap ran for 71.29 s at 60.0 FPS, p99 17.2 ms, worst 22.4 ms in view 3 at 1629 m. Grass recovery averaged 60.0 FPS with p99 and maximum both 16.7 ms. The intermittent 345 ms hitch did not recur and remains unresolved.

## Window pacing and audio startup

At `8a56ba2` run `AE3D_API=vulkan RALLY_PROFILE=1 ./port-ae3d/build/rally` from the repo root. Automatic Mac pacing samples window overlap once per second. Ties keep the current refresh. Either AE3D_PRESENT or AE3D_FRAME_CAP disables automatic changes. The ASUS MX299 reported 60 Hz. The 45 FPS override held and a 75 FPS cap remained configured on this 60 Hz screen. The controller test covers simulated 60/144 Hz layouts, negative origins, a split window, no overlap and missing refresh. A physical second monitor and a controller were unavailable.

Device streaming previously started before Vulkan initialization. The first profile sample counted 13,024 silent stream frames at 48 kHz. Live streaming now begins after both warm-up swaps. Headless and explicitly stepped mixes retain first-frame playback. The profiler reports device and source state, queued frames and cumulative underrun frames. AE3D_AUDIO=0 also passed. These counters cannot establish audible balance.

The five Vulkan smoke views, native checks, controller tests and 18,705 browser comparisons passed. On Apple M6, `swift port-ae3d/tools/check_drawables.swift --laps 1` ran High at 60 FPS (p99 16.7 ms, worst 21.8 ms, maximum drawable wait 1.879 ms). All 70 audio samples showed live playback with zero underruns. The first warm-up frame took 239 ms before driving. The separate 345 ms hitch remains unexplained.

`AE3D_API=vulkan RALLY_QUALITY=4 python3 -Bu port-ae3d/tools/profile_lap.py` ran Maximum at 60 FPS for the lap (p99 16.8 ms, worst 22.7 ms) and grass recovery (worst 16.7 ms). All 75 samples showed all sources playing with zero underruns.

## Vulkan cloud startup

Rally `1de36a3` on Apple M6 with Ae3D `cc8bfeaf`, aephysics `f3c08656`, ae2d `e421294f` and Aether 0.1034.0. The new engine requires `quotelit.add_lit` and an occlusion pass-through. Compare with `f1dae40` to hold those changes constant. Launch with `AE3D_API=vulkan RALLY_PROFILE=1 AE3D_START_TIMES=1 ./port-ae3d/build/rally`.

Vulkan now makes the same three cloud textures on one worker during stage construction. Only CPU generation runs on the worker. The main thread drains its completion before starting the renderer. A failed dispatch falls back to Ae3D's lazy generation. In one paired trace the settings and sky phase fell from 90.3 ms to 0.3 ms with 24.0 ms spent waiting for the remaining bake.

Run `python3 -Bu port-ae3d/tools/profile_startup.py --baseline port-ae3d/build/rally.baseline` with both binaries beside the same assets. Seven alternating launches per version after priming each executable gave the following median milliseconds from main at High. This excludes process loading and cold pipeline compilation.

| Marker | Baseline | Overlapped |
| --- | ---: | ---: |
| Scene ready | 95.96 | 117.48 |
| First update | 417.24 | 343.68 |
| After two warm-up frames | 483.69 | 410.34 |

Both shaders regenerated and passed SPIR-V validation. All five Vulkan smoke views passed. Views 2–5 matched the baseline byte for byte. Across three runs each, both binaries produced the same two variants of view 1 at tick 360. The native checks and all 18,705 browser samples passed.

The High watchdog lap averaged 60.0 FPS and 240.000 Hz, p99 16.7 ms, worst frame 25.5 ms and maximum drawable wait 6.844 ms. All 70 audio samples reported live playback with zero underruns. The earlier 345 ms hitch remains unresolved.

## MoltenVK pipeline preparation

At `c48321e` launch with `AE3D_API=vulkan AE3D_START_TIMES=1 RALLY_PROFILE=1 ./port-ae3d/build/rally`. Mac build.sh runs the new binary hidden for three frames with audio off at High. This pays the shader translation cost during the local build. If preparation fails, the build remains usable and the driver compiles on demand. Only the normal local cache is retained. Do not distribute it.

On the Apple M6, `python3 port-ae3d/tools/profile_startup.py --pipelines` alternated seven launches per condition with fresh temporary files, either absent or copied from one isolated preparation. Median time from main through the second warm-up frame was 903.06 ms empty versus 615.71 ms prepared. The engine's pipeline phase took 181.69 versus 1.72 ms. This controls the Vulkan cache only. The OS and Metal driver caches remain intact. Timings exclude the preparation run and should be compared within the same trial.

MoltenVK counted 73 SPIR-V to MSL conversions without a cache and zero on the first visible launch after the hidden run. Relative, absolute and symlink launches read the same cache. AE3D_PIPELINE_CACHE=0 still disabled it. Five Vulkan camera checks, native checks and 18,705 browser samples passed. A new device or incompatible cache still requires local compilation.

## Destination Mac first launch

At `46c5424` the destination user can run `./port-ae3d/build/rally --prepare-vulkan` during setup in a Mac desktop session. The native executable renders each view once in a hidden window without audio, then exits. The game writes its local caches under `~/Library/Caches/RallySimulator` and honors explicit cache overrides. Launch normally with `AE3D_API=vulkan ./port-ae3d/build/rally`. Without setup, a missing pipeline cache triggers an interactive loading screen. Ae3D persists the cache on normal shutdown. The native helper is available for packaging, which remains separate.

`python3 -Bu port-ae3d/tools/check_first_launch.py` uses a read-only game folder and two fresh HOME directories. On Apple M6 with MoltenVK, direct launch converted 73 shaders and drew six loading frames. A repeat chase launch converted zero. The helper converted 74 shaders, including the cockpit pass. All five subsequent camera launches loaded 2,679,253 bytes each and converted zero shaders. All five smoke views, native checks and 18,705 reference samples passed. This isolates user caches on the existing machine. A second physical Mac, a cold OS driver cache and an actual installer remain untested.

## Standalone Apple Silicon ZIP

At `cefed85` run `./port-ae3d/package-mac.sh --from-build` after a native build and `python3 -B port-ae3d/tools/check_mac_package.py` with Pillow. Launch with `open "port-ae3d/build/dist/Rally Simulator.app"`. This build targets Apple Silicon on macOS 27.4 or later. It uses ad-hoc signing and includes no installer. Developer ID signing and notarization remain untested.

The extracted ZIP loaded GLFW, libvulkan and MoltenVK from its own Frameworks directory on Apple M6. The first trial broke the signature by writing Ae3D cluster files next to the binary. Moving them into the user cache fixed this. The final ZIP passed strict signature checks before and after all five camera checks and a Launch Services launch. A separate 145-frame run reported 60 FPS, 240 simulation ticks per second and zero audio underruns. All 18,705 browser samples matched. First-launch compilation took several seconds in some trials. Verify on another Mac before release.
