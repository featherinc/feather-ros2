# Generated from the Feather robot model, hardware v0.6.0.
cmake_minimum_required(VERSION 3.22)
project(feather_description)

find_package(ament_cmake REQUIRED)

install(DIRECTORY urdf meshes launch rviz DESTINATION share/${PROJECT_NAME})

ament_package()
