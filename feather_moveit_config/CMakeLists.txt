# Generated from the Feather robot model, hardware v0.6.0.
cmake_minimum_required(VERSION 3.22)
project(feather_moveit_config)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch config DESTINATION share/${PROJECT_NAME})
install(FILES .setup_assistant DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(launch_testing_ament_cmake REQUIRED)
  # The demo on the mock: controllers up, a planned and executed goal per arm reaches /joint_states.
  add_launch_test(test/test_demo_launch.py TARGET test_demo_launch TIMEOUT 300)
  # Its own ROS domain isolates the test from other ROS machines on the LAN.
  set_tests_properties(test_demo_launch PROPERTIES ENVIRONMENT "ROS_DOMAIN_ID=87")
endif()

ament_package()
