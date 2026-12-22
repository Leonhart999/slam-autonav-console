// Exercise the actual SDK reconnect path with a local PTY, never real hardware.
#include "ydlidar_driver.h"
#include <cassert>
#include <iostream>
#include <chrono>
#include <thread>
#include <unistd.h>

class ReconnectDriver : public ydlidar::YDlidarDriver {
 public:
  using YDlidarDriver::checkAutoConnecting;
};

int main(int argc, char **argv) {
  assert(argc == 2);
  alarm(15); // A broken reconnect must fail rather than hang the test.
  ReconnectDriver driver;
  driver.setSingleChannel(true);
  driver.setAutoReconnect(true);
  assert(driver.connect(argv[1], 115200) == RESULT_OK);
  for (int i = 0; i < 3; ++i) {
    assert(driver.checkAutoConnecting() == RESULT_OK);
    assert(driver.isConnected);
  }
  // A missing device must be retried and recovered when it reappears.
  char target[512] = {};
  assert(readlink(argv[1], target, sizeof(target) - 1) > 0);
  assert(unlink(argv[1]) == 0);
  std::thread restore([&] {
    std::this_thread::sleep_for(std::chrono::milliseconds(800));
    assert(symlink(target, argv[1]) == 0);
  });
  assert(driver.checkAutoConnecting() == RESULT_OK);
  restore.join();
  assert(driver.isConnected);
  // A shutdown request must end retrying even when the device stays absent.
  assert(unlink(argv[1]) == 0);
  std::thread cancel([&] {
    std::this_thread::sleep_for(std::chrono::milliseconds(800));
    driver.setAutoReconnect(false);
  });
  assert(driver.checkAutoConnecting() == RESULT_FAIL);
  cancel.join();
  driver.disconnect();
  std::cout << "Three SDK reconnects succeeded; delayed recovery and cancellation passed" << std::endl;
}
