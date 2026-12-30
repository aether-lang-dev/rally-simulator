#!/bin/sh
# Build a relocatable, ad-hoc signed Apple Silicon application and ZIP.
set -eu
cd "$(dirname "$0")"
test "$(uname -sm)" = "Darwin arm64" || { echo "Build on Apple Silicon" >&2; exit 1; }
case ${1:-} in
    '') RALLY_PRIME_PIPELINES=0 ./build.sh ;;
    --from-build) test -x build/rally ;;
    *) echo "Usage: $0 [--from-build]" >&2; exit 2 ;;
esac
mkdir -p build/dist
work=$(mktemp -d "$PWD/build/mac.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
app="$work/Rally Simulator.app"
res="$app/Contents/Resources"
lib="$app/Contents/Frameworks"
game="$app/Contents/MacOS/rally"
mkdir -p "$lib" "$app/Contents/MacOS" "$res/art" "$res/effects" "$res/resources/fonts" \
    "$res/vulkan/icd.d" "$res/Licenses" "$work/Rally.iconset"
install -m 755 build/rally "$game"
while IFS= read -r file; do
    install -m 644 "build/art/$file" "$res/art/"
done < runtime-art.txt
cp build/effects/blade.wav build/effects/wind.wav "$res/effects/"
cp build/resources/fonts/PT_Sans* "$res/resources/fonts/"
cp ../ASSETS.md ../LICENSE "$res/Licenses/"
for project in aether ae3d ae3d/deps/ae2d ae3d/deps/aephysics; do
    for file in LICENSE NOTICE THIRD_PARTY_LICENSES.md; do
        if [ -f "../../$project/$file" ]; then
            cp "../../$project/$file" "$res/Licenses/${project##*/}-$file"
        fi
    done
done
brew_root=$(brew --prefix)
glfw="$brew_root/opt/glfw"
loader="$brew_root/opt/vulkan-loader"
mvk="$brew_root/opt/molten-vk"
cp "$glfw/LICENSE.md" "$res/Licenses/glfw-LICENSE.md"
cp "$loader/LICENSE.txt" "$res/Licenses/vulkan-loader-LICENSE.txt"
cp "$mvk/LICENSE" "$res/Licenses/MoltenVK-LICENSE"
for src in "$glfw/lib/libglfw.3.dylib" "$loader/lib/libvulkan.1.dylib" "$mvk/lib/libMoltenVK.dylib"; do
    name=${src##*/}
    install -m 755 "$src" "$lib/$name"
    install_name_tool -id "@rpath/$name" "$lib/$name"
    codesign --force --sign - "$lib/$name"
done
linked=$(otool -L "$game" | awk '/libglfw.*dylib/{print $1}')
test -n "$linked"
install_name_tool -change "$linked" '@executable_path/../Frameworks/libglfw.3.dylib' "$game"
swift tools/mac_icon.swift "$work/Rally.iconset"
iconutil -c icns "$work/Rally.iconset" -o "$res/Rally.icns"
python3 - "$app" "$mvk" <<'PY'
import json, plistlib, re, subprocess, sys
from pathlib import Path
contents = Path(sys.argv[1]) / 'Contents'
manifest = Path('vulkan/icd.d/MoltenVK_icd.json')
icd = json.loads((Path(sys.argv[2]) / 'etc' / manifest).read_text())
icd['ICD']['library_path'] = '../../../Frameworks/libMoltenVK.dylib'
(contents / 'Resources' / manifest).write_text(json.dumps(icd, indent=2))
minimum = []
for binary in [contents/'MacOS/rally', *(contents/'Frameworks').glob('*.dylib')]:
    subprocess.run(['lipo', '-verify_arch', 'arm64', binary], check=True)
    info = subprocess.check_output(['vtool', '-arch', 'arm64', '-show-build', binary], text=True)
    minimum.append(tuple(map(int, re.search(r'minos\s+([\d.]+)', info)[1].split('.'))))
    for row in subprocess.check_output(['otool', '-L', binary], text=True).splitlines()[1:]:
        if not row.strip().startswith(('/System/Library/', '/usr/lib/', '@executable_path/', '@rpath/')):
            raise SystemExit(f'External dependency in {binary}: {row}')
version = subprocess.check_output(['git','rev-list','--count','HEAD'], text=True).strip()
info = dict(CFBundleName='Rally Simulator', CFBundleExecutable='rally',
            CFBundlePackageType='APPL', CFBundleIdentifier='com.paulhammant.rally-simulator',
            CFBundleVersion=version, CFBundleShortVersionString='0.1.0',
            CFBundleIconFile='Rally.icns', NSHighResolutionCapable=True,
            LSMinimumSystemVersion='.'.join(map(str,max(minimum))),
            NSPrincipalClass='NSApplication')
(contents / 'Info.plist').write_bytes(plistlib.dumps(info))
PY
plutil -lint "$app/Contents/Info.plist"
codesign --force --sign - "$app"
codesign --verify --deep --strict "$app"
archive=Rally-Simulator-macOS-arm64.zip
ditto -c -k --keepParent --norsrc "$app" "$work/$archive"
mv "$work/$archive" "build/dist/$archive"
# Replace only our generated output, never merge stale resources.
dest="build/dist/Rally Simulator.app"
if [ -e "$dest" ]; then mv "$dest" "$work/previous.app"; fi
mv "$app" "$dest"
echo "$dest and build/dist/$archive"
