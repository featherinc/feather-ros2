#!/bin/bash
# usage: check.sh DISTRO REPO OUT  (inside the image test/Dockerfile builds, no network; test.sh runs it)
# Builds the exported packages in a clean workspace, runs their launch test (the demo headless: controllers up, a
# planned and executed goal per arm), then starts view_robot and the demo with RViz under Xvfb: the sliders publish the
# joints, and the demo's MotionPlanning panel connects.
set -eu
distro=$1 repo=$2 out=$3
set +u; source /opt/ros/"$distro"/setup.bash; set -u
mkdir -p /tmp/ws/src && cp -r "$repo"/feather_description "$repo"/feather_moveit_config /tmp/ws/src/
cd /tmp/ws
colcon build --event-handlers console_direct+ > "$out/build_$distro.log" 2>&1 || { tail -30 "$out/build_$distro.log"; exit 1; }
echo "ok   build"
set +u; source install/setup.bash; set -u
fail=0
if colcon test --packages-select feather_moveit_config --event-handlers console_direct+ > "$out/test_$distro.log" 2>&1 \
   && colcon test-result --verbose >> "$out/test_$distro.log" 2>&1; then
    echo "ok   launch test: $(colcon test-result | tail -1)"
else
    echo "FAIL launch test: $(colcon test-result | tail -1)"; fail=1
fi
# A launch under Xvfb, stopped with SIGINT by the check itself: what it logged up to then is $before_stop, so a process
# that dies on the stop (RViz loses its X server first) isn't counted, whatever the distro's launch prints.
start() { log=$1; shift; timeout -s INT 300 xvfb-run -a ros2 launch "$@" > "$log" 2>&1 & launch=$!; }
until_ready() {  # PATTERN SECONDS: wait for the pattern in the log, then 3 s more for a crash right after it
    for _ in $(seq "$2"); do grep -q "$1" "$log" && break; sleep 1; done; sleep 3
}
stop() { before_stop=$(cat "$log"); kill -INT "$launch"; wait "$launch" || true; }

start "$out/view_$distro.log" feather_description view_robot.launch.py
# The sliders publish /joint_states once they have the model.
joints=$(timeout 30 ros2 topic echo --once /joint_states --field name 2>/dev/null || true)
until_ready "rviz2\]: OpenGl version" 30
stop
if echo "$before_stop" | grep -q "process has died"; then
    echo "FAIL view_robot: $(echo "$before_stop" | grep -m1 'process has died' | cut -c1-200)"; fail=1
elif echo "$joints" | grep -q "SpL" && echo "$before_stop" | grep -q "rviz2\]: OpenGl version"; then
    echo "ok   view_robot under Xvfb: the sliders publish the robot's joints, RViz drew"
else
    echo "FAIL view_robot: no /joint_states from the sliders, or RViz never drew"; fail=1
fi

# RViz is up when its MotionPlanning panel connects to move_group.
start "$out/rviz_$distro.log" feather_moveit_config demo.launch.py
until_ready "rviz2.*Ready to take commands for planning group" 60
stop
if echo "$before_stop" | grep -q "process has died"; then
    echo "FAIL rviz: $(echo "$before_stop" | grep -m1 'process has died' | cut -c1-200)"; fail=1
elif echo "$before_stop" | grep -q "rviz2.*Ready to take commands for planning group"; then
    echo "ok   rviz under Xvfb: the MotionPlanning panel connected to move_group"
else
    echo "FAIL rviz: the MotionPlanning panel never connected to move_group"; fail=1
fi
exit $fail
