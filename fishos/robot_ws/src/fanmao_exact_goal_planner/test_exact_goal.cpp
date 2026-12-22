#include <cmath>
#include <iostream>
#include <stdexcept>
#include "nav2_core/global_planner.hpp"
#include "nav2_costmap_2d/costmap_2d_ros.hpp"
#include "pluginlib/class_loader.hpp"

void require(bool pass, const char * message) {
  if (!pass) throw std::runtime_error(message);
}

int main(int argc, char ** argv) {
  require(std::string(std::getenv("ROS_DOMAIN_ID") ? std::getenv("ROS_DOMAIN_ID") : "") == "187",
          "Test requires isolated Domain 187");
  rclcpp::init(argc, argv);
  try {
    auto parent = std::make_shared<rclcpp_lifecycle::LifecycleNode>("exact_goal_planner_test");
    auto costmap = std::make_shared<nav2_costmap_2d::Costmap2DROS>("exact_goal_costmap");
    costmap->set_parameters({rclcpp::Parameter("plugins", std::vector<std::string>{}),
      rclcpp::Parameter("footprint", "[[-0.10,-0.10],[0.10,-0.10],[0.10,0.10],[-0.10,0.10]]"),
      rclcpp::Parameter("footprint_padding", .02)});
    costmap->configure();
    auto grid = costmap->getCostmap();
    grid->resizeMap(80, 80, static_cast<double>(.05f), -2., -1.);
    for (unsigned int y=0; y<80; ++y) for (unsigned int x=0; x<80; ++x) grid->setCost(x,y,0);
    for (double x=-1.; x<1.5; x+=.01) for (double y : {-.19, .19}) {
      unsigned int mx, my;
      grid->worldToMap(x,y,mx,my);
      grid->setCost(mx,my,nav2_costmap_2d::LETHAL_OBSTACLE);
    }
    pluginlib::ClassLoader<nav2_core::GlobalPlanner> loader("nav2_core", "nav2_core::GlobalPlanner");
    auto planner = loader.createSharedInstance("fanmao_navigation/ExactGoalNavfnPlanner");
    auto tf = std::make_shared<tf2_ros::Buffer>(parent->get_clock());
    planner->configure(parent, "GridBased", tf, costmap);
    geometry_msgs::msg::PoseStamped start, goal;
    start.header.frame_id = goal.header.frame_id = "map";
    start.pose.position.x = .5;
    start.pose.orientation.w = goal.pose.orientation.w = 1.;
    for (const double x : {.9, .9173, .499}) {
      goal.pose.position.x=x;
      auto path=planner->createPlan(start,goal);
      require(!path.poses.empty(), "Free exact target falsely rejected at cell boundary");
      require(std::hypot(path.poses.back().pose.position.x-x, path.poses.back().pose.position.y) < 1e-9,
              "Planner replaced target with a nearby point or cell center");
    }
    goal.pose.position.x=.9;
    unsigned int mx,my;
    grid->worldToMap(.9,0.,mx,my);
    grid->setCost(mx,my,nav2_costmap_2d::LETHAL_OBSTACLE);
    require(planner->createPlan(start,goal).poses.empty(), "Obstacle at requested target ignored");
    grid->setCost(mx,my,nav2_costmap_2d::NO_INFORMATION);
    require(planner->createPlan(start,goal).poses.empty(), "Unknown target accepted");
    grid->setCost(mx,my,nav2_costmap_2d::FREE_SPACE);
    goal.pose.position.x=9.;
    require(planner->createPlan(start,goal).poses.empty(), "Off-map target accepted");
    start.pose.position.x=9.;
    goal.pose.position.x=.9;
    require(planner->createPlan(start,goal).poses.empty(), "Off-map start accepted");
    planner->cleanup();
    planner.reset();
    costmap->cleanup();
    std::cout << "PASS: actual planner plugin preserves exact boundary/non-boundary/same-cell targets and rejects occupied/unknown/off-map targets\n";
  } catch(const std::exception & error) {
    std::cerr << error.what() << '\n';
    rclcpp::shutdown();
    return 1;
  }
  rclcpp::shutdown();
}
