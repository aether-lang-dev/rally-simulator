#!/bin/sh
# Exercise the actual packaged binaries without installing system files.
set -eu
tools=$(cd "$(dirname "$0")/tools" && pwd)
cd "$(dirname "$0")/build/dist"
sha256sum -c SHA256SUMS
work=$(mktemp -d /tmp/rally-release.XXXXXXXX)
trap 'rm -rf "$work"' EXIT
mkdir "$work/extracted game" "$work/home"
tar -xzf rally-simulator-debian-amd64.tar.gz -C "$work/extracted game"
dpkg-deb -x rally-simulator-debian-amd64.deb "$work/debian"
archive="$work/extracted game/rally-simulator/rally"
installed="$work/debian/usr/games/rally-simulator"
cmp "$archive" "$installed"
cd "$work"
for binary in "$archive" "$installed"; do
    if ldd "$binary" | grep -q 'not found'; then ldd "$binary"; exit 1; fi
done
# Use the archive for two cameras and the installed symlink for three.
# No developer PATH, resource overrides or pre-populated mesh caches.
xvfb-run -a sh -ec '
    for view in 1 2 3 4 5; do
        binary=$1
        if [ "$view" -ge 3 ]; then binary=$2; fi
        env -i DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" PATH=/nonexistent \
            HOME="$PWD/home" AE3D_MESH_CACHE=off RALLY_VIEW="$view" \
            RALLY_CAPTURE_TICKS=360 RALLY_HUD=0 RALLY_QUALITY=2 \
            AE3D_SNAPSHOT="$PWD/view-$view.png" "$binary"
        test -s "view-$view.png"
    done
' sh "$archive" "$installed"
python3 -B -c 'import sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); import check_views; check_views.check(Path.cwd())' "$tools"
