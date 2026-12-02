#!/bin/bash
# Builds both packages and runs their checks in clean official ROS images, one per distro:
#   colcon build, the launch test (the demo headless: controllers up, a goal planned and executed per arm),
#   view_robot under Xvfb (the sliders publish the joints), and the demo with RViz under Xvfb (its MotionPlanning panel
#   connects to move_group).
# Needs Docker. Usage: ./test.sh [humble] [jazzy]   (default: both). Logs go to test/out/.
set -eu
repo=$(cd "$(dirname "$0")" && pwd)
out=$repo/test/out
mkdir -p "$out"
if [ $# -gt 0 ]; then distros=("$@"); else distros=(humble jazzy); fi
fail=0
for d in "${distros[@]}"; do
    echo "== $d"
    docker build -q -f "$repo/test/Dockerfile" --build-arg DISTRO="$d" -t feather-ros2-check:"$d" "$repo" > /dev/null
    docker run --rm --init --network none --tmpfs /tmp:exec,mode=1777 -e HOME=/tmp \
        -v "$repo":"$repo":ro -v "$out":"$out" feather-ros2-check:"$d" \
        bash "$repo/test/check.sh" "$d" "$repo" "$out" || fail=1
done
exit $fail
