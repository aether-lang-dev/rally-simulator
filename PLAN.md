# Remaining work

Both versions are playable. The native port is paused at a local testing build. [Play or build](README.md) · [Test results](port-ae3d/PROGRESS.md) · [Known limitations](GAPS.md)

If development resumes, prioritize Vulkan on Apple Silicon.

1. **Frame pacing.** Check for tearing while moving between physical displays with different refresh rates. If the intermittent 345 ms hitch returns, correlate the [watchdog trace](port-ae3d/PROGRESS.md#frame-pacing) with Metal and engine timings.
2. **Hardware checks.** Try the ZIP on another Mac, drive with a physical controller and listen for changes in sound balance through mute and pause. Measure all five quality presets on the same hardware.
3. **Rendering.** Inspect distant treetops in motion, the pale meadow edge and reflections in the glass, paint and wet road. Use the [matched views](port-ae3d/visual/README.md) to check for regressions.
4. **Distribution.** Retest both Debian packages on Linux. Before a public Mac release, decide on the minimum OS, Developer ID signing and notarization.
