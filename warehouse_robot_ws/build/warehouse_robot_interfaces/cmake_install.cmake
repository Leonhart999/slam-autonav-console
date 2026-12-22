# Install script for directory: /home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/install/warehouse_robot_interfaces")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "Release")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Install shared libraries without execute permission?
if(NOT DEFINED CMAKE_INSTALL_SO_NO_EXE)
  set(CMAKE_INSTALL_SO_NO_EXE "1")
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

# Set default install directory permissions.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/usr/bin/objdump")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/rosidl_interfaces" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_index/share/ament_index/resource_index/rosidl_interfaces/warehouse_robot_interfaces")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/warehouse_robot_interfaces/warehouse_robot_interfaces" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_c/warehouse_robot_interfaces/" REGEX "/[^/]*\\.h$")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/environment" TYPE FILE FILES "/opt/ros/humble/lib/python3.10/site-packages/ament_package/template/environment_hook/library_path.sh")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/environment" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/library_path.dsv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_c.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_c.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_c.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/libwarehouse_robot_interfaces__rosidl_generator_c.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_c.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_c.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_c.so"
         OLD_RPATH "/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_c.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/warehouse_robot_interfaces/warehouse_robot_interfaces" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_typesupport_fastrtps_c/warehouse_robot_interfaces/" REGEX "/[^/]*\\.cpp$" EXCLUDE)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_c.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_c.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_c.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_c.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_c.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_c.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_c.so"
         OLD_RPATH "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces:/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_c.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/warehouse_robot_interfaces/warehouse_robot_interfaces" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_cpp/warehouse_robot_interfaces/" REGEX "/[^/]*\\.hpp$")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/warehouse_robot_interfaces/warehouse_robot_interfaces" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_typesupport_fastrtps_cpp/warehouse_robot_interfaces/" REGEX "/[^/]*\\.cpp$" EXCLUDE)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_cpp.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_cpp.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_cpp.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_cpp.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_cpp.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_cpp.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_cpp.so"
         OLD_RPATH "/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_fastrtps_cpp.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/warehouse_robot_interfaces/warehouse_robot_interfaces" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_typesupport_introspection_c/warehouse_robot_interfaces/" REGEX "/[^/]*\\.h$")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_c.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_c.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_c.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_c.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_c.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_c.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_c.so"
         OLD_RPATH "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces:/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_c.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_c.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_c.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_c.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/libwarehouse_robot_interfaces__rosidl_typesupport_c.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_c.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_c.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_c.so"
         OLD_RPATH "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces:/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_c.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/warehouse_robot_interfaces/warehouse_robot_interfaces" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_typesupport_introspection_cpp/warehouse_robot_interfaces/" REGEX "/[^/]*\\.hpp$")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_cpp.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_cpp.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_cpp.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_cpp.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_cpp.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_cpp.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_cpp.so"
         OLD_RPATH "/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_introspection_cpp.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_cpp.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_cpp.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_cpp.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/libwarehouse_robot_interfaces__rosidl_typesupport_cpp.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_cpp.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_cpp.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_cpp.so"
         OLD_RPATH "/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_typesupport_cpp.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/environment" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/pythonpath.sh")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/environment" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/pythonpath.dsv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces-0.5.0-py3.10.egg-info" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_python/warehouse_robot_interfaces/warehouse_robot_interfaces.egg-info/")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_py/warehouse_robot_interfaces/" REGEX "/[^/]*\\.pyc$" EXCLUDE REGEX "/\\_\\_pycache\\_\\_$" EXCLUDE)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  execute_process(
        COMMAND
        "/usr/bin/python3" "-m" "compileall"
        "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/install/warehouse_robot_interfaces/local/lib/python3.10/dist-packages/warehouse_robot_interfaces"
      )
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_fastrtps_c.cpython-310-x86_64-linux-gnu.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_fastrtps_c.cpython-310-x86_64-linux-gnu.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_fastrtps_c.cpython-310-x86_64-linux-gnu.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_py/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_fastrtps_c.cpython-310-x86_64-linux-gnu.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_fastrtps_c.cpython-310-x86_64-linux-gnu.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_fastrtps_c.cpython-310-x86_64-linux-gnu.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_fastrtps_c.cpython-310-x86_64-linux-gnu.so"
         OLD_RPATH "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_py/warehouse_robot_interfaces:/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces:/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_fastrtps_c.cpython-310-x86_64-linux-gnu.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_introspection_c.cpython-310-x86_64-linux-gnu.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_introspection_c.cpython-310-x86_64-linux-gnu.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_introspection_c.cpython-310-x86_64-linux-gnu.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_py/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_introspection_c.cpython-310-x86_64-linux-gnu.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_introspection_c.cpython-310-x86_64-linux-gnu.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_introspection_c.cpython-310-x86_64-linux-gnu.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_introspection_c.cpython-310-x86_64-linux-gnu.so"
         OLD_RPATH "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_py/warehouse_robot_interfaces:/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces:/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_introspection_c.cpython-310-x86_64-linux-gnu.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_c.cpython-310-x86_64-linux-gnu.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_c.cpython-310-x86_64-linux-gnu.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_c.cpython-310-x86_64-linux-gnu.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_py/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_c.cpython-310-x86_64-linux-gnu.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_c.cpython-310-x86_64-linux-gnu.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_c.cpython-310-x86_64-linux-gnu.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_c.cpython-310-x86_64-linux-gnu.so"
         OLD_RPATH "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_py/warehouse_robot_interfaces:/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces:/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/local/lib/python3.10/dist-packages/warehouse_robot_interfaces/warehouse_robot_interfaces_s__rosidl_typesupport_c.cpython-310-x86_64-linux-gnu.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_py.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_py.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_py.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_py/warehouse_robot_interfaces/libwarehouse_robot_interfaces__rosidl_generator_py.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_py.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_py.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_py.so"
         OLD_RPATH "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces:/opt/ros/humble/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libwarehouse_robot_interfaces__rosidl_generator_py.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces" TYPE DIRECTORY FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_generator_rs/warehouse_robot_interfaces/rust")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/action" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/action/ExecuteMission.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/action" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/action/RunScenario.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/FaultState.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/HardwareStatus.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/LocalizationStatus.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/ConfigurationSnapshot.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/MissionMetrics.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/MissionStatus.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/RecoveryStatus.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/SafetyStatus.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/SystemMetrics.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/TrainingStatus.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/msg/TransportFaultStatus.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ApplyTransportFault.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ApplyFault.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/CaptureConfiguration.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ClearTransportFault.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ClearFault.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ControlMission.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ControlTraining.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ExportReport.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ResetHardware.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/ResetSafety.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_adapter/warehouse_robot_interfaces/srv/SetScenario.idl")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/action" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/action/ExecuteMission.action")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/action" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/action/RunScenario.action")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/FaultState.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/HardwareStatus.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/LocalizationStatus.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/ConfigurationSnapshot.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/MissionMetrics.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/MissionStatus.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/RecoveryStatus.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/SafetyStatus.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/SystemMetrics.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/TrainingStatus.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/msg" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/msg/TransportFaultStatus.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ApplyTransportFault.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ApplyTransportFault_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ApplyTransportFault_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ApplyFault.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ApplyFault_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ApplyFault_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/CaptureConfiguration.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/CaptureConfiguration_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/CaptureConfiguration_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ClearTransportFault.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ClearTransportFault_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ClearTransportFault_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ClearFault.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ClearFault_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ClearFault_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ControlMission.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ControlMission_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ControlMission_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ControlTraining.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ControlTraining_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ControlTraining_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ExportReport.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ExportReport_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ExportReport_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ResetHardware.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ResetHardware_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ResetHardware_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/ResetSafety.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ResetSafety_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/ResetSafety_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/srv/SetScenario.srv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/SetScenario_Request.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/srv" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/srv/SetScenario_Response.msg")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/package_run_dependencies" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_index/share/ament_index/resource_index/package_run_dependencies/warehouse_robot_interfaces")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/parent_prefix_path" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_index/share/ament_index/resource_index/parent_prefix_path/warehouse_robot_interfaces")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/environment" TYPE FILE FILES "/opt/ros/humble/share/ament_cmake_core/cmake/environment_hooks/environment/ament_prefix_path.sh")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/environment" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/ament_prefix_path.dsv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/environment" TYPE FILE FILES "/opt/ros/humble/share/ament_cmake_core/cmake/environment_hooks/environment/path.sh")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/environment" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/path.dsv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/local_setup.bash")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/local_setup.sh")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/local_setup.zsh")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/local_setup.dsv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_environment_hooks/package.dsv")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/ament_index/resource_index/packages" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_index/share/ament_index/resource_index/packages/warehouse_robot_interfaces")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cExport.cmake")
  if("${CMAKE_INSTALL_CONFIG_NAME}" MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cExport-release.cmake")
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cExport.cmake")
  if("${CMAKE_INSTALL_CONFIG_NAME}" MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cExport-release.cmake")
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cppExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cppExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cppExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cppExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cppExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_cppExport.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cppExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cppExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cppExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cppExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cppExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cppExport.cmake")
  if("${CMAKE_INSTALL_CONFIG_NAME}" MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_typesupport_fastrtps_cppExport-release.cmake")
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cExport.cmake")
  if("${CMAKE_INSTALL_CONFIG_NAME}" MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cExport-release.cmake")
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cExport.cmake")
  if("${CMAKE_INSTALL_CONFIG_NAME}" MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cExport-release.cmake")
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cppExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cppExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cppExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cppExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cppExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cppExport.cmake")
  if("${CMAKE_INSTALL_CONFIG_NAME}" MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_introspection_cppExport-release.cmake")
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cppExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cppExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cppExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cppExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cppExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cppExport.cmake")
  if("${CMAKE_INSTALL_CONFIG_NAME}" MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/warehouse_robot_interfaces__rosidl_typesupport_cppExport-release.cmake")
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_pyExport.cmake")
    file(DIFFERENT EXPORT_FILE_CHANGED FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_pyExport.cmake"
         "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_pyExport.cmake")
    if(EXPORT_FILE_CHANGED)
      file(GLOB OLD_CONFIG_FILES "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_pyExport-*.cmake")
      if(OLD_CONFIG_FILES)
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_pyExport.cmake\" will be replaced.  Removing files [${OLD_CONFIG_FILES}].")
        file(REMOVE ${OLD_CONFIG_FILES})
      endif()
    endif()
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_pyExport.cmake")
  if("${CMAKE_INSTALL_CONFIG_NAME}" MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/CMakeFiles/Export/share/warehouse_robot_interfaces/cmake/export_warehouse_robot_interfaces__rosidl_generator_pyExport-release.cmake")
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/rosidl_cmake-extras.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_export_dependencies/ament_cmake_export_dependencies-extras.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_export_include_directories/ament_cmake_export_include_directories-extras.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_export_libraries/ament_cmake_export_libraries-extras.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_export_targets/ament_cmake_export_targets-extras.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/rosidl_cmake_export_typesupport_targets-extras.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/rosidl_cmake_export_typesupport_libraries-extras.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/rosidl_cmake/rosidl_cmake_aggregate_target-extras.cmake")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces/cmake" TYPE FILE FILES
    "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_core/warehouse_robot_interfacesConfig.cmake"
    "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/ament_cmake_core/warehouse_robot_interfacesConfig-version.cmake"
    )
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/share/warehouse_robot_interfaces" TYPE FILE FILES "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/src/warehouse_robot_interfaces/package.xml")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for each subdirectory.
  include("/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/warehouse_robot_interfaces__py/cmake_install.cmake")
  include("/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/warehouse_robot_interfaces__rs/cmake_install.cmake")

endif()

if(CMAKE_INSTALL_COMPONENT)
  set(CMAKE_INSTALL_MANIFEST "install_manifest_${CMAKE_INSTALL_COMPONENT}.txt")
else()
  set(CMAKE_INSTALL_MANIFEST "install_manifest.txt")
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
file(WRITE "/home/houyi/2222/slam-autonav-console/warehouse_robot_ws/build/warehouse_robot_interfaces/${CMAKE_INSTALL_MANIFEST}"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
