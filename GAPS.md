# Known limitations

[Remaining work](PLAN.md) · [Verification](port-ae3d/PROGRESS.md)

## Mac and Vulkan

- **Presentation.** Immediate presentation follows the refresh rate of the display containing most of the window. It can tear. `AE3D_PRESENT=fifo` requests display sync, but a visibility change can block drawable retrieval for about a second. Explicit presentation or frame cap settings disable automatic refresh tracking.
- **Frame spikes.** A separate 345 ms driving hitch has no confirmed cause. Use the [watchdog](port-ae3d/PROGRESS.md#frame-pacing) for evidence.
- **First launch.** Shader compilation can take several seconds on a new machine. The app is ad-hoc signed. Distribution outside the local machine can encounter Gatekeeper restrictions.
- **Verification limits.** The tests use simulated gamepad input and audio playback counters. They cannot establish physical controller feel or audible balance.

## Rendering

- Vulkan estimates nearby tree cover for reflections. Individual branches and cloud bands are procedural. OpenGL screen-space reflections use a horizontal plane that cannot follow the full road crown and gradient.
- The far meadow can show a pale band. Inspect the ridge tips for shimmer in motion. Repeated roadside vegetation and a sharp visor reflection also affect the browser version.
- Software Vulkan on Mesa llvmpipe can render a black dashboard or dark bodywork. Use the default OpenGL path on Debian. Virtualized OpenGL can stall with synchronized swaps.
- The [comparison frames](port-ae3d/visual/README.md) align simulation time and view selection. Camera damping, exposure, lighting, rain and wiper phase differ between renderers.
