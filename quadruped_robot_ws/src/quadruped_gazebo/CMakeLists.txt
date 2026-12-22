cmake_minimum_required(VERSION 3.8)
project(quadruped_gazebo)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

ament_python_install_package(${PROJECT_NAME})

install(DIRECTORY config launch worlds
  DESTINATION share/${PROJECT_NAME}
  PATTERN "__pycache__" EXCLUDE
)

install(PROGRAMS
  scripts/gazebo_command_bridge.py
  scripts/gazebo_contact_bridge.py
  scripts/gazebo_visualization_bridge.py
  scripts/terrain_teleport.py
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(gazebo_contract test/test_gazebo_contract.py)
  ament_add_pytest_test(terrain_model test/test_terrain_model.py)
  ament_add_pytest_test(visualization test/test_visualization.py)
  ament_add_pytest_test(terrain_presets test/test_terrain_presets.py)
endif()

ament_package()
