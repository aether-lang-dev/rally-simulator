# Rally Simulator on Debian amd64

Run `./rally` from the extracted directory, or launch Rally Simulator from the games menu if you installed the Debian package. The installed command is `/usr/games/rally-simulator`. Keep the art, effects and resources folders together with the executable.

Use an X11 or XWayland desktop with OpenGL and GLFW 3. Debian 12 users of the archive can install the runtime libraries with `sudo apt install libglfw3 libgl1 libasound2`. The Debian package declares the system dependencies. No development tools are needed to play.

The car starts on autopilot. Press an arrow key or WASD to drive. Space pulls the handbrake, P toggles the pilot, R resets, Enter pauses, M mutes and H shows help. Use C to cycle cameras or 1–5 for behind the driver, driver's eyes, chase, studio and windscreen. Drag in the studio to orbit and scroll to zoom.

Quality starts at High and adapts to frame rate. Q selects a fixed quality. Set `RALLY_QUALITY=0` for Low. Set `AE3D_MESH_CACHE=off` to disable mesh caching or point it to a writable directory to cache parsed meshes for subsequent launches.

The included driver and glove assets are for this game only. See ASSETS.md and the accompanying licence notices.
