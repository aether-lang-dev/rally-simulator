# Rally visual comparison

Open [index.html](index.html) locally in a browser. Select a camera and drag the divider, or use the buttons to see either renderer at full width. The slider also takes arrow keys.

The native frames here are the Debian OpenGL baseline. Keep Mac hardware captures separate until they have been reviewed. See the [Mac capture procedure](../../HANDOVER.md#diagnose-what-the-mac-actually-renders).

## What changed since the first comparison

The original native captures are in commit `31cf472`. For the previous bodywork, see the native images at `96a83c3`. The previous cockpit is at `1f26871`. The environment before this pass is at `e6c7d3c`. The browser images are unchanged.

The [coupe generator](../tools/coupe.py) builds the curved tail, rear glass, rounded lamps and wheel hardware. The [OpenGL finish](../src/surfaces/module.ae) uses a procedural sky and treeline for reflections. It approximates the environment, so individual trees in the paint will differ from the actual roadside. The rear wiper is parked.

1. [Forest placement](../src/forest/module.ae) now opens up at bends. Compare the bracken, wire fence and layers of hills. Low mist now gathers below the crowns. A pale band remains at the distant edge of the meadow in chase view.
2. The camera behind the driver now looks farther down at the switches, vent and cables. The wheel and grip now share the original 168 mm radius. Compare the cuff seams, shift lights and dashboard stitching.
3. [Road and shoulder shaders](../src/surfaces/module.ae) break up the asphalt edge with gravel and vary the highlights across wet patches. Look for muddy channels beyond the gravel and twin wakes below the rear tyres. These marks follow the car for a few metres and fade. They do not record a whole lap of tyre positions.
4. Look for the rear demister, exhaust rim and broader spray. The blade now starts 0.23 seconds into its 2.3-second cycle. The last pair isolates traces from both strokes and the merging droplets.
5. The initial studio elevation is now 0.10 radians. The rear springs are teal, the console is hidden and the OpenGL floor grid fades into the backdrop.

## Steering checks

The two largest opposing steering angles in the first 17,100 autopilot ticks occur at [tick 8,372](steer-8372.png) and [tick 14,526](steer-14526.png). These native close-ups check the wrists and sleeves during the sharpest turns in the replay. Manual driving can turn the wheel farther. Reproduce them with view 1 and the corresponding tick count below.

## What matches

Both games start from reset, run autopilot at 240 Hz and draw one frame at High quality, 960 × 540, with the timing overlay hidden. Each camera gets a fresh run. The instruments remain visible. These are lossless screenshots from the game, without resizing, registration or colour correction.

| View | Time | Ticks | Three.js | Ae3D |
|---|---:|---:|---|---|
| Behind driver | 1.5 s | 360 | [Browser](browser-1-360.png) | [Native](native-1-360.png) |
| Driver's eyes | 10 s | 2400 | [Browser](browser-2-2400.png) | [Native](native-2-2400.png) |
| Chase | 24 s | 5760 | [Browser](browser-3-5760.png) | [Native](native-3-5760.png) |
| Studio | 0 s | 0 | [Browser](browser-4-0.png) | [Native](native-4-0.png) |
| Windscreen diagnostic | 1.5 s | 360 | [Browser](browser-5-360.png) | [Native](native-5-360.png) |

The logged X and Z positions, yaw and forward speed agreed to the native log’s printed precision in all five pairs. The frames match simulation time and camera selection. They preserve each renderer's camera placement, rain, lighting and wiper phase. Neither camera has accumulated a moving shot's suspension or motion-blur history. The browser uses Chromium WebGL with SwiftShader. The native captures used the Aether 0.1025.0 development build with Ae3D 42be86e1 and Mesa llvmpipe OpenGL under Xvfb. These frames cannot establish frame pacing or how smooth a wiper stroke looks in motion.

## Reproduce a pair

Build the port as described in the [project README](../../README.md). From the repository root, run the following for the first pair. Change the view and tick count using the table for the others.

```sh
RALLY_VIEW=1 RALLY_CAPTURE_TICKS=360 RALLY_HUD=0 RALLY_QUALITY=2 \
AE3D_SNAPSHOT=/tmp/native-1-360.png xvfb-run -a ./port-ae3d/build/rally
```

The capture mode accepts 0 to 72,000 ticks, advances the vehicle once from reset, steps the camera mount for 1/60 second and exits after a single rendered frame. Omit the variable to play normally.

Run `node serve.mjs`, visit [manual mode](http://127.0.0.1:8080/?manual&q=2&w=960&h=540), start the game and wait for loading to finish. Run this in the browser console. Reload before each pair. Browser view numbers are zero-based.

```js
const view = 1, ticks = 360
const r = window.__rally
r.setLevel(2)
r.setView(view - 1)
r.step(ticks / 240)
r.draw(1 / 60)
console.log(r.state, r.car.x, r.car.z, r.car.psi, r.car.vx)
const link = document.createElement('a')
link.href = document.querySelector('canvas').toDataURL('image/png')
link.download = `browser-${view}-${ticks}.png`
link.click()
```
