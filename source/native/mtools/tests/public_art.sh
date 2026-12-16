#!/bin/sh
# From source/native after resource generation
set -eu
mkdir -p build
cc -std=gnu99 -O2 mtools/tests/test_public_art.c -lz -lm -o build/test-public-art
set -- plugin/MTools_screen.pak plugin/MCodes_screen.pak plugin/MCodes_ALL_Images.zip \
    plugin/MHDLive_screen.pak plugin/MHDLive_ALL_Images.zip plugin/MLaunch_screen.pak \
    plugin/MStrobe_screen.pak plugin/mstrobe_cars/*/MStrobe_screen.pak
test "$#" -eq "$(grep -c '^file ' plugin/accent-apps.map)"
status=0
for colour in E5A365 0066FF 43D397; do
    build/test-public-art plugin/accent-apps.map "$colour" "$@" || status=1
done
exit "$status"
