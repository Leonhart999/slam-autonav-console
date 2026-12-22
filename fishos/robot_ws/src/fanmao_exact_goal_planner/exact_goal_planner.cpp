// NavFn setup and path extraction adapted from Nav2 Humble navfn_planner.cpp.
// Copyright (c) 2018 Intel Corporation; 2018 Simbe Robotics;
// Copyright (c) 2019 Samsung Research America.
// Licensed under the Apache License, Version 2.0 (see LICENSE).
#include <algorithm>
#include <cmath>
#include <vector>
#include "nav2_navfn_planner/navfn_planner.hpp"
#include "pluginlib/class_list_macros.hpp"

namespace fanmao_navigation {

class ExactGoalNavfnPlanner : public nav2_navfn_planner::NavfnPlanner {
public:
  void configure(const rclcpp_lifecycle::LifecycleNode::WeakPtr & parent,
                 std::string name, std::shared_ptr<tf2_ros::Buffer> tf,
                 std::shared_ptr<nav2_costmap_2d::Costmap2DROS> costmap) override {
    NavfnPlanner::configure(parent, name, tf, costmap);
  }

  nav_msgs::msg::Path createPlan(const geometry_msgs::msg::PoseStamped & start,
                                const geometry_msgs::msg::PoseStamped & goal) override {
    nav_msgs::msg::Path path;
    path.header.frame_id = global_frame_;
    path.header.stamp = clock_->now();
    if (!std::isfinite(start.pose.position.x) || !std::isfinite(start.pose.position.y) ||
        !std::isfinite(goal.pose.position.x) || !std::isfinite(goal.pose.position.y)) return path;
    std::unique_lock<nav2_costmap_2d::Costmap2D::mutex_t> lock(*costmap_->getMutex());
    unsigned int sx, sy, gx, gy;
    if (!costmap_->worldToMap(start.pose.position.x, start.pose.position.y, sx, sy) ||
        !costmap_->worldToMap(goal.pose.position.x, goal.pose.position.y, gx, gy) ||
        costmap_->getCost(gx, gy) >= nav2_costmap_2d::INSCRIBED_INFLATED_OBSTACLE) return path;

    // Use Costmap2D's cell convention consistently. Humble's Navfn wrapper
    // rounds world coordinates, selecting an adjacent (possibly occupied)
    // cell at boundaries. The NavFn search itself is unchanged.
    const auto nx = costmap_->getSizeInCellsX(), ny = costmap_->getSizeInCellsY();
    planner_->setNavArr(nx, ny);
    std::vector<unsigned char> costs(costmap_->getCharMap(), costmap_->getCharMap()+nx*ny);
    costs[sy*nx+sx] = nav2_costmap_2d::FREE_SPACE;
    planner_->setCostmap(costs.data(), true, false);
    int search_start[2] = {static_cast<int>(gx), static_cast<int>(gy)};
    int search_goal[2] = {static_cast<int>(sx), static_cast<int>(sy)};
    planner_->setStart(search_start);
    planner_->setGoal(search_goal);
    if (use_astar_) planner_->calcNavFnAstar();
    else planner_->calcNavFnDijkstra(true);
    if (planner_->potarr[gy*nx+gx] >= POT_HIGH ||
        planner_->calcPath(4*std::max(nx, ny)) == 0) return path;

    const auto xs = planner_->getPathX(), ys = planner_->getPathY();
    for (int i = planner_->getPathLen()-1; i >= 0; --i) {
      geometry_msgs::msg::PoseStamped pose;
      pose.header = path.header;
      // A grid index denotes its cell center, not its lower-left corner.
      pose.pose.position.x = costmap_->getOriginX()+(xs[i]+.5)*costmap_->getResolution();
      pose.pose.position.y = costmap_->getOriginY()+(ys[i]+.5)*costmap_->getResolution();
      pose.pose.orientation.w = 1.;
      path.poses.push_back(pose);
    }

    // NavFn checks the goal cell against inscribed inflation, just like the
    // standard planner. The connection from that cell's center to the actual
    // goal stays entirely in the same free cell; no neighboring goal is used.
    // Full rectangular footprint / swept-motion collision checks remain in
    // the controller's 1 cm local costmap. Repeating them on the 5 cm global
    // grid can falsely block narrow passages due to obstacle quantization.
    auto exact = goal;
    exact.header = path.header;
    path.poses.push_back(exact);
    return path;
  }
};
}  // namespace fanmao_navigation

PLUGINLIB_EXPORT_CLASS(fanmao_navigation::ExactGoalNavfnPlanner, nav2_core::GlobalPlanner)
