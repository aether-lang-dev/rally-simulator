# Native build and packaging

Run commands from the repository root. The [README](README.md) covers playing, [verification](port-ae3d/PROGRESS.md) covers tests and [the plan](PLAN.md) lists open work.

## Build environment

The [Aether project](port-ae3d/aether.toml) expects a sibling `../ae3d` checkout. Use a recursive clone or initialize its submodules. The build uses the aephysics revision pinned by Ae3D. Packaging also reads license notices from `../aether`.

```sh
git -C ../ae3d submodule update --init --recursive
ae --version
git -C ../ae3d rev-parse HEAD
python3 -m venv port-ae3d/build/venv
. port-ae3d/build/venv/bin/activate
python3 -m pip install numpy pillow
./port-ae3d/build.sh
./port-ae3d/build/rally
```

Use Pillow with WebP support, Git, tar, glslangValidator and the native dependencies in Ae3D's build guide. Install spirv-val for shader validation. On the Mac use Apple developer tools and Homebrew's GLFW, MoltenVK and Vulkan loader. The verified Mac toolchain uses Aether 0.1034.0, Ae3D `6a1d096c`, aephysics `3edcfb0f` and ae2d `13466457` on macOS 27.4 arm64. The build and its native, controller, shader and JavaScript comparison checks also pass with Aether 0.1053.0, Ae3D `01e96072`, aephysics `3edcfb0f` and ae2d `13466457` (2026-12-31; the app was not launched or packaged). The same build and checks pass with Aether 0.1055.0, Ae3D `87dcf59d`, aephysics `7b0bb5b2` and ae2d `13466457` (2027-01-01; Vulkan pipelines not primed, the app not launched or packaged). They pass with Aether 0.1060.0, Ae3D `fc5f1692`, aephysics `7b0bb5b2` and ae2d `13466457` (2027-01-02), `art.py` included, on the Mac (not primed, launched or packaged). The same revisions build on Linux (CachyOS), where `smoke.sh` passes on llvmpipe under Xvfb and the three `check-exterior.sh` captures pass `check_exterior.py` (run on the Mac; the Linux machine has no NumPy).

Run the full build when changing engine revisions or shader quotes. Repackage after rebuilding. A stale SPIR-V warning means the renderer rejected the scene hooks even if a window opened. See [Vulkan shaders](PORTING_APPROACH.md#vulkan-shaders).

## Apple Silicon app

```sh
./port-ae3d/package-mac.sh --from-build
python3 -B port-ae3d/tools/check_mac_package.py
open "port-ae3d/build/dist/Rally Simulator.app"
```

Omit `--from-build` for a fresh build. The [packaging script](port-ae3d/package-mac.sh) creates an ad-hoc signed app and ZIP in `port-ae3d/build/dist/`. It derives the minimum OS from the executable and bundled libraries. The check extracts the ZIP, checks the loaded libraries and five cameras, launches through macOS Launch Services and verifies the signature after play.

The app prepares shaders on first use. To prepare all cameras ahead of time in the player's desktop session, run `"port-ae3d/build/dist/Rally Simulator.app/Contents/MacOS/rally" --prepare-vulkan`. Caches belong in `~/Library/Caches/RallySimulator`. Keep them out of the app and ZIP. For a build without a desktop set `RALLY_PRIME_PIPELINES=0`.

## Debian amd64

```sh
./port-ae3d/package.sh --from-build
./port-ae3d/check-package.sh
```

Packaging uses binutils, dpkg and gzip. The test needs Xvfb, xauth and Pillow. It extracts the archive and Debian package without installing either. Run `sha256sum -c SHA256SUMS` in the distribution directory. See [player instructions](port-ae3d/PLAY.md).
