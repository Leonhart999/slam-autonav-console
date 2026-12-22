// Exercise the pinned SDK parser on a PTY. Python controls the revolution rate.
#include "CYdLidar.h"
#include <cassert>
#include <chrono>
#include <iostream>
#include <string>
#include <thread>
#include <unistd.h>

int main(int argc, char **argv) {
  assert(argc == 2);
  alarm(20);
  CYdLidar laser;
  laser.setSerialPort(argv[1]);
  laser.setSerialBaudrate(115200);
  laser.setSingleChannel(true);
  laser.setSampleRate(4);
  laser.setLidarType(TYPE_TRIANGLE);
  laser.setFixedResolution(true);
  laser.setAutoReconnect(false);
  assert(laser.initialize());
  assert(laser.turnOn());
  assert(laser.getSampleRate() == 4);

  LaserScan scan;
  bool error = false;
  std::string line;
  std::cout << "FAST" << std::endl;
  std::getline(std::cin, line);
  uint64_t last = 0;
  for (int i = 0; i < 12; ++i) {
    assert(laser.doProcessSimple(scan, error));
    if (i > 1) {
      assert(scan.stamp > last);
      const auto now = std::chrono::system_clock::now().time_since_epoch();
      const auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(now).count();
      assert(scan.stamp <= static_cast<uint64_t>(ns));
      assert(ns - static_cast<int64_t>(scan.stamp) < 350000000);
      assert(scan.config.scan_time > .05 && scan.config.scan_time < .18);
      assert(scan.config.time_increment > .00012 && scan.config.time_increment < .0005);
    }
    last = scan.stamp;
  }

  std::cout << "HOLD" << std::endl;
  std::getline(std::cin, line);
  // A completed scan is in the driver's cache. Wait without sending any data.
  std::this_thread::sleep_for(std::chrono::milliseconds(800));
  assert(laser.doProcessSimple(scan, error));
  const auto now = std::chrono::system_clock::now().time_since_epoch();
  const auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(now).count();
  assert(ns - static_cast<int64_t>(scan.stamp) > 800000000);
  laser.turnOff();
  laser.disconnecting();
}
