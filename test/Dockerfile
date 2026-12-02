# The exported packages on an official ROS image: ros:<distro>-ros-base, plus what their package.xml files name
# (rosdep, as a user installs them) and the check's own tools (colcon, Xvfb). The build context is the exported repo.
# Built with a network; the checks run without one.
ARG DISTRO=humble
FROM ros:${DISTRO}-ros-base
ARG DISTRO
COPY feather_description /deps/src/feather_description
COPY feather_moveit_config /deps/src/feather_moveit_config
RUN apt-get update && apt-get install -y --no-install-recommends python3-colcon-common-extensions xvfb \
    && rosdep update --rosdistro "$DISTRO" \
    && rosdep install -y --from-paths /deps/src --ignore-src --rosdistro "$DISTRO" \
    && rm -rf /var/lib/apt/lists/* /deps
