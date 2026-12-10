# Robomanthan Warehouse Navigation

ROS 2 Humble / Gazebo Classic warehouse-navigation assignment package.

## Build

```bash
cd ~/robomanthan_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-select robomanthan_nav
source install/setup.bash
```

## Mapping workflow

In separate terminals after building and sourcing the workspace:

```bash
ros2 launch robomanthan_nav simulation.launch.py
ros2 launch robomanthan_nav slam.launch.py
```

Use RViz to inspect `/scan`, the SLAM `/map`, RobotModel, and TF. Save a map only when intentionally remapping; the submission map is `maps/warehouse_map.yaml` and must be preserved.

## Saved-map navigation workflow

Stop SLAM Toolbox before localization so only AMCL publishes `map -> odom`, then run:

```bash
ros2 launch robomanthan_nav navigation.launch.py
rviz2 -d $(ros2 pkg prefix robomanthan_nav)/share/robomanthan_nav/rviz/nav2.rviz --ros-args -p use_sim_time:=true
```

In RViz, set the fixed frame to `map`, use **2D Pose Estimate** at the robot's current Gazebo pose, wait for `map -> odom -> base_footprint`, then use **Nav2 Goal** on a visibly clear, non-inflated costmap cell.

## Live SLAM navigation demonstration

For a mapping-and-navigation demonstration, use the dedicated launch below. It starts the package's asynchronous SLAM Toolbox configuration and Nav2 navigation nodes only; it intentionally does **not** start AMCL or the static map server, so SLAM Toolbox is the sole `map -> odom` publisher.

```bash
ros2 launch robomanthan_nav slam_navigation.launch.py
```

The launch starts Nav2 lifecycle transitions after SLAM initializes. The live map, local/global costmaps, and plans can be viewed in `rviz/nav2.rviz`. This mode complements—but does not replace—the assignment's saved-map AMCL workflow.

### Verified final live-SLAM test status

On the clean single-stack run, SLAM Toolbox was the only `map -> odom` publisher and the Nav2 lifecycle manager reported all navigation nodes active. DWB's `trans_stopped_velocity` was corrected from `0.25` to `0.05 m/s`, because the former exceeded the robot's `0.18 m/s` maximum and classified every feasible forward command as stopped. With the correction, Nav2 planned and completed a roughly 1 m forward-facing live-SLAM route: `NavigateToPose` returned `SUCCEEDED`, with the robot moving from about `(0.48, 0.68)` to `(1.17, 0.32)` in the live map. The controller publishes `/cmd_vel_nav`, the velocity smoother relays it to `/cmd_vel`, and Gazebo odometry confirmed physical motion.

A small collision-enabled box was spawned on a second route and the navigation action also returned `SUCCEEDED`. It was not possible to capture sufficient costmap/scan evidence to prove LiDAR marking or a visible avoidance detour, so dynamic obstacle avoidance remains **unverified** and must not be presented as a verified result.

## Runtime interfaces

- LiDAR: `/scan`
- Odometry: `/odom`
- Gazebo drive input: `/cmd_vel`
- Nav2 controller output: `/cmd_vel_nav`
- Navigation action: `/navigate_to_pose`

The Nav2 launch remaps `/cmd_vel_nav` through `velocity_smoother` to `/cmd_vel`, which is subscribed to by Gazebo's differential-drive plugin. The Smac 2D planner uses a `0.1 m` goal tolerance so a compact-warehouse goal is not accepted at the default `0.5 m` planning tolerance.

## Demonstration checklist

1. Show the custom chassis, two wheels, caster, and LiDAR in Gazebo/RViz.
2. Drive briefly and show `/odom` and `/scan`.
3. Show the saved occupancy map in RViz.
4. With SLAM stopped, initialize AMCL and verify the TF chain.
5. Choose a costmap-clear goal and use Nav2 Goal.
6. Place an obstacle on a clear planned route and show replanning or a safe stop.
