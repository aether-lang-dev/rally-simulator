# Native architecture

The browser keeps the track, vehicle and autopilot together in [game.js](game.js). The desktop executable implements those systems in Aether and uses Ae3D for presentation, input and sound. The [trace comparison](port-ae3d/test.cjs) reads the JavaScript model directly, keeping the original game as the test reference.

## Simulation and assets

The driving clock starts after two warm-up frames. The native loop accumulates elapsed time and advances in 1/240-second steps. Camera changes and quality settings leave the simulation clock alone. Track generation and collision placement must stay deterministic. Decorative plants use separate hashes so changing their density cannot move a collidable trunk.

The build decodes the browser's compact geometry and WebP textures offline. Road and vegetation meshes are grouped by material in 96 m sections for culling. The native game resolves its assets relative to the executable or the Mac app's Resources directory.

## Vulkan shaders

[generate-spirv.sh](port-ae3d/generate-spirv.sh) compiles the windscreen pass and scene hooks into a generated Aether module. Regenerate it before linking whenever the engine or quotes change. The scene shares one set of lit hooks across materials to limit pipeline count. Integer UV tiles identify surfaces and encode skinning data. Foliage needs its original UVs for the cutout pass.

The cloud textures share temporary storage. One worker generates them in sequence while the main thread builds the stage. The renderer waits for completion before reading the buffers. On macOS the app loads GLFW, the Vulkan loader and MoltenVK from its Frameworks directory.

## Code map

| Area | Implementation |
|---|---|
| Scene, cameras, input, instrumentation, HUD and sound | [src/main.ae](port-ae3d/src/main.ae) |
| Cutaway and live suspension | [studio](port-ae3d/src/studio/module.ae) |
| Analog controls and camera response | [controller](port-ae3d/src/controller/module.ae), [mount](port-ae3d/src/mount/module.ae) |
| Presets and automatic reduction | [detail](port-ae3d/src/detail/module.ae) |
| Centre line, curvature, noise, road projection, height and trunk grid | [stage](port-ae3d/src/stage/module.ae) |
| Throttle, automatic gearbox, springs, tyres, collision response and autopilot | [drive](port-ae3d/src/drive/module.ae) |
| Procedural road and forest meshes, signs | [forest](port-ae3d/src/forest/module.ae) |
| Roadside scans and distance-based plant selection | [scenery](port-ae3d/src/scenery/module.ae) |
| Exterior capture and canopy shade | [exterior](port-ae3d/src/exterior/module.ae), [daylight](port-ae3d/src/daylight/module.ae) |
| Wet road, foliage and shader linking | [surfaces](port-ae3d/src/surfaces/module.ae) |
| Arm targets, driver pose and cockpit lighting | [cockpit](port-ae3d/src/cockpit/module.ae), [cabinshader](port-ae3d/src/cabinshader/module.ae) |
| Live dashboard texture | [instruments](port-ae3d/src/instruments/module.ae) |
| Projected rain, blade motion and GPU refraction | [glass](port-ae3d/src/glass/module.ae), [wiper](port-ae3d/src/wiper/module.ae), [refraction](port-ae3d/src/refraction/module.ae) |
| Vulkan scene hooks and mesh bindings | [rallyhooks](port-ae3d/src/rallyhooks/module.ae), [vkstage](port-ae3d/src/vkstage/module.ae) |
| Rear tyre spray | [spray](port-ae3d/src/spray/module.ae) |
| Offline geometry decoder, mesh simplification, tree and shrub projections | [tools/art.py](port-ae3d/tools/art.py) |
| Offline coupe bodywork, livery, rim and wheel meshes | [tools/coupe.py](port-ae3d/tools/coupe.py) |
