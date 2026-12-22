// Exercise the production XML with real Nav2 control/decorator nodes and fake
// planner/controller outcomes. No ROS graph, sensors or velocity publishers.
#include <chrono>
#include <iostream>
#include <stdexcept>
#include <thread>
#include "behaviortree_cpp_v3/bt_factory.h"

struct Scenario {
  int plans = 0, checks = 0, waits = 0, followed = 0;
  bool valid = true, planner_fails = false, controller_fails = false;
  BT::NodeStatus controller = BT::NodeStatus::RUNNING;
} scenario;

void require(bool condition, const std::string & message) {
  if (!condition) throw std::runtime_error(message);
}

class Plan : public BT::SyncActionNode {
public:
  using BT::SyncActionNode::SyncActionNode;
  static BT::PortsList providedPorts() {
    return {BT::InputPort<std::string>("goal"), BT::InputPort<std::string>("goals"),
      BT::InputPort<std::string>("planner_id"), BT::OutputPort<int>("path")};
  }
  BT::NodeStatus tick() override {
    ++scenario.plans;
    if (scenario.planner_fails) return BT::NodeStatus::FAILURE;
    setOutput("path", scenario.plans);  // A different route on every computation.
    scenario.valid = true;
    return BT::NodeStatus::SUCCESS;
  }
};

class Valid : public BT::ConditionNode {
public:
  using BT::ConditionNode::ConditionNode;
  static BT::PortsList providedPorts() {
    return {BT::InputPort<int>("path"), BT::InputPort<int>("server_timeout")};
  }
  BT::NodeStatus tick() override {
    ++scenario.checks;
    return scenario.valid ? BT::NodeStatus::SUCCESS : BT::NodeStatus::FAILURE;
  }
};

// Same first-tick/blackboard-change contract as Nav2's GlobalUpdatedGoal.
class Updated : public BT::ConditionNode {
  std::string previous;
public:
  using BT::ConditionNode::ConditionNode;
  static BT::PortsList providedPorts() { return {}; }
  BT::NodeStatus tick() override {
    const auto current = config().blackboard->get<std::string>("goal") +
      config().blackboard->get<std::string>("goals");
    if (previous == current) return BT::NodeStatus::FAILURE;
    previous = current;
    return BT::NodeStatus::SUCCESS;
  }
};

class Follow : public BT::StatefulActionNode {
public:
  using BT::StatefulActionNode::StatefulActionNode;
  static BT::PortsList providedPorts() {
    return {BT::InputPort<int>("path"), BT::InputPort<std::string>("controller_id")};
  }
  BT::NodeStatus onStart() override { return onRunning(); }
  BT::NodeStatus onRunning() override {
    scenario.followed = getInput<int>("path").value();
    if (scenario.controller_fails) {
      scenario.controller_fails = false;
      return BT::NodeStatus::FAILURE;
    }
    return scenario.controller;
  }
  void onHalted() override {}
};

class Wait : public BT::StatefulActionNode {
public:
  using BT::StatefulActionNode::StatefulActionNode;
  static BT::PortsList providedPorts() { return {BT::InputPort<double>("wait_duration")}; }
  BT::NodeStatus onStart() override {
    require(getInput<double>("wait_duration").value() == 3., "Recovery wait changed");
    ++scenario.waits;
    return BT::NodeStatus::RUNNING;
  }
  BT::NodeStatus onRunning() override { return BT::NodeStatus::SUCCESS; }
  void onHalted() override {}
};

void tickFor(BT::Tree & tree, double seconds) {
  const auto end = std::chrono::steady_clock::now() + std::chrono::duration<double>(seconds);
  do {
    require(tree.tickRoot() == BT::NodeStatus::RUNNING, "Unexpected termination");
    std::this_thread::sleep_for(std::chrono::milliseconds(10));
  } while (std::chrono::steady_clock::now() < end);
}

int main(int argc, char ** argv) {
  try {
    require(argc == 3, "Expected ROS prefix and project root");
    BT::BehaviorTreeFactory factory;
    for (const auto * plugin : {"rate_controller", "pipeline_sequence", "recovery_node"}) {
      factory.registerFromPlugin(std::string(argv[1]) + "/lib/libnav2_" + plugin + "_bt_node.so");
    }
    factory.registerNodeType<Plan>("ComputePathToPose");
    factory.registerNodeType<Plan>("ComputePathThroughPoses");
    factory.registerNodeType<Valid>("IsPathValid");
    factory.registerNodeType<Updated>("GlobalUpdatedGoal");
    factory.registerNodeType<Follow>("FollowPath");
    factory.registerNodeType<Wait>("Wait");
    for (const auto * filename : {"navigate-to-region.xml", "navigate-through-regions.xml"}) {
      scenario = Scenario{};
      auto blackboard = BT::Blackboard::create();
      blackboard->set("goal", std::string("A"));
      blackboard->set("goals", std::string("A,B"));
      auto tree = factory.createTreeFromFile(std::string(argv[2]) + "/config/" + filename, blackboard);
      tickFor(tree, 2.2);
      // GlobalUpdatedGoal initializes itself with SUCCESS once. After that,
      // periodic checks must retain the accepted route without more planning.
      require(scenario.checks >= 2, "Remaining route must still be checked every second");
      require(scenario.plans == 2 && scenario.followed == 2,
        "Equivalent-cost routes must not replace a still-valid route");
      scenario.valid = false;  // New obstacle blocks the route.
      tickFor(tree, 1.1);
      require(scenario.plans == 3 && scenario.followed == 3,
        "Blocked route must be replanned and delivered while following");
      scenario.controller_fails = true;  // Local footprint collision, global path still valid.
      tickFor(tree, .2);
      require(scenario.waits == 1 && scenario.plans == 4 && scenario.followed == 4,
        "Controller recovery must compute a fresh route, even if cached route is valid");
      tree.haltTree();  // Cancellation then a different goal in the same navigator.
      tickFor(tree, .2);
      require(scenario.plans == 5 && scenario.followed == 5, "New goal reused previous route");
      blackboard->set("goal", std::string("C"));
      blackboard->set("goals", std::string("C,D"));
      tickFor(tree, 1.1);
      require(scenario.plans == 6 && scenario.followed == 6, "Updated goal reused previous route");
      scenario.controller = BT::NodeStatus::SUCCESS;
      require(tree.tickRoot() == BT::NodeStatus::SUCCESS, "Arrival did not complete");
      tree.haltTree();
      scenario = Scenario{};
      scenario.planner_fails = true;
      BT::NodeStatus result = BT::NodeStatus::RUNNING;
      for (int i = 0; i < 20 && result == BT::NodeStatus::RUNNING; ++i) result = tree.tickRoot();
      require(result == BT::NodeStatus::FAILURE && scenario.plans == 4 && scenario.waits == 3,
        "Unpassable route must terminate after exactly three stopped retries");
      std::cout << "PASS: " << filename
        << " retains valid route, replans blocked route, refreshes after recovery/new goal, bounds retries\n";
    }
  } catch (const std::exception & error) {
    std::cerr << error.what() << '\n';
    return 1;
  }
}
