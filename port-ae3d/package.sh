#!/bin/sh
# Assemble both distributions from the same native payload.
set -eu
cd "$(dirname "$0")"
case ${1:-} in
    '') ./build.sh ;;
    --from-build) test -x build/rally ;;
    *) echo "Usage: $0 [--from-build]" >&2; exit 2 ;;
esac
export LC_ALL=C
test "$(dpkg --print-architecture)" = amd64
readelf -h build/rally | grep -q 'Machine:.*X86-64'
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct)}
revision=$(git rev-parse --short=12 HEAD)
version="0~git$(git rev-list --count HEAD).$revision"
out=build/dist
mkdir -p "$out"
work=$(mktemp -d build/package.XXXXXXXX)
trap 'rm -rf "$work"' EXIT
name=rally-simulator
root=$work/deb
game=$root/usr/lib/$name
doc=$root/usr/share/doc/$name
mkdir -p "$game/art" "$game/effects" "$game/resources/fonts" "$doc" "$root/usr/games" "$root/DEBIAN"
strip --strip-debug -o "$game/rally" build/rally
chmod 755 "$game/rally"
# Only ship game assets. Ignore development captures, caches and unused
# textures even if they were left alongside the generated artwork.
while IFS= read -r file; do
    install -m 644 "build/art/$file" "$game/art/"
done < runtime-art.txt
install -m 644 build/effects/blade.wav build/effects/wind.wav "$game/effects/"
install -m 644 build/resources/fonts/PT_Sans* "$game/resources/fonts/"
# Include redistribution notices for the statically linked runtime, engine
# and pinned physics dependency as well as the game and its asset credits.
install -m 644 ../LICENSE "$doc/copyright"
install -m 644 ../ASSETS.md PLAY.md "$doc/"
for project in aether ae3d; do
    for notice in LICENSE THIRD_PARTY_LICENSES.md; do
        install -m 644 "../../$project/$notice" "$doc/$project-$notice"
    done
done
install -m 644 ../../ae3d/NOTICE "$doc/ae3d-NOTICE"
pin=$(git -C ../../ae3d rev-parse HEAD:deps/aephysics)
git -C ../../ae3d/deps/aephysics show "$pin:LICENSE" > "$doc/aephysics-LICENSE"
ln -s ../lib/$name/rally "$root/usr/games/$name"
mkdir -p "$root/usr/share/applications"
cat > "$root/usr/share/applications/$name.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Rally Simulator
Exec=/usr/games/$name
Terminal=false
Categories=Game;SportsGame;
DESKTOP
libc=$(readelf --version-info build/rally | grep -o 'GLIBC_[0-9.]*' | sort -Vu | tail -1 | cut -d_ -f2)
test -n "$libc"
cat > "$root/DEBIAN/control" <<CONTROL
Package: $name
Version: $version
Architecture: amd64
Section: games
Priority: optional
Maintainer: Rally Simulator contributors <noreply@github.com>
Depends: libc6 (>= $libc), libglfw3, libgl1
Recommends: libasound2 | libpulse0
Description: Rainy forest rally stage with cockpit and chase views
 Native Aether and Ae3D rally simulation with a 240 Hz driving model,
 an autopilot and keyboard and controller support.
CONTROL
deb=$name-debian-amd64.deb
archive=$name-debian-amd64.tar.gz
dpkg-deb --root-owner-group -Zgzip -z6 --build "$root" "$work/$deb"
# A relocatable copy can be moved anywhere, including paths with spaces.
mv "$game" "$work/$name"
mv "$doc" "$work/$name/doc"
tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner \
    -C "$work" -czf "$work/$archive" "$name"
(cd "$work" && sha256sum "$archive" "$deb" > SHA256SUMS)
mv "$work/$archive" "$work/$deb" "$work/SHA256SUMS" "$out/"
echo "Built $version in $out"
