#!/bin/sh
# Run on a desktop or with xvfb-run -a ./port-ae3d/smoke.sh.
set -eu
cd "$(dirname "$0")"
./build/check
# Exercise asset discovery from outside the build tree via a symlink.
launch=$(mktemp -d)
trap 'rm -f "$launch/rally"; rmdir "$launch"' EXIT
ln -s "$PWD/build/rally" "$launch/rally"
for view in 1 2 3 4 5; do
    shot="$PWD/build/view-$view-$$.png"
    (cd "$launch" && RALLY_VIEW="$view" AE3D_FRAMES=5 AE3D_SNAPSHOT="$shot" ./rally)
    test -s "$shot"
    mv "$shot" "build/view-$view.png"
done
python3 tools/check_views.py
