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
log=$out/view_$distro.log
# The sliders publish /joint_states once they have the model.
timeout -s INT 40 xvfb-run -a ros2 launch feather_description view_robot.launch.py > "$log" 2>&1 &
joints=$(timeout 30 ros2 topic echo --once /joint_states --field name 2>/dev/null || true)
wait
before_stop=$(sed -n "1,/sending signal 'SIGINT'/p" "$log")
if echo "$before_stop" | grep -q "process has died"; then
    echo "FAIL view_robot: $(echo "$before_stop" | grep -m1 'process has died' | cut -c1-200)"; fail=1
elif echo "$joints" | grep -q "SpL" && echo "$before_stop" | grep -q "rviz2\]: OpenGl version"; then
    echo "ok   view_robot under Xvfb: the sliders publish the robot's joints, RViz drew"
else
    echo "FAIL view_robot: no /joint_states from the sliders, or RViz never drew"; fail=1
fi
log=$out/rviz_$distro.log
timeout -s INT 60 xvfb-run -a ros2 launch feather_moveit_config demo.launch.py > "$log" 2>&1 || true
# RViz is up when its MotionPlanning panel connects to move_group; it may only die once the launch's SIGINT has come
# (Xvfb closes first, so RViz then exits with an X11 error).
before_stop=$(sed -n "1,/sending signal 'SIGINT'/p" "$log")
if echo "$before_stop" | grep -q "process has died.*rviz2"; then
    echo "FAIL rviz: $(echo "$before_stop" | grep -m1 'process has died.*rviz2' | cut -c1-200)"; fail=1
elif echo "$before_stop" | grep -q "rviz2.*Ready to take commands for planning group"; then
    echo "ok   rviz under Xvfb: the MotionPlanning panel connected to move_group"
else
    echo "FAIL rviz: the MotionPlanning panel never connected to move_group"; fail=1
fi
exit $fail
