"""Run live SLAM mapping and Nav2 navigation without AMCL or a map server."""

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, ExecuteProcess,
                            IncludeLaunchDescription, TimerAction)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    robot_pkg = get_package_share_directory("robomanthan_nav")
    nav2_pkg = get_package_share_directory("nav2_bringup")

    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(robot_pkg, "launch", "slam.launch.py")
        )
    )
    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_pkg, "launch", "navigation_launch.py")
        ),
        launch_arguments={
            "use_sim_time": LaunchConfiguration("use_sim_time"),
            # Start lifecycle nodes explicitly after SLAM and Nav2 processes
            # have finished creating their services.
            "autostart": "False",
            "params_file": LaunchConfiguration("params_file"),
            "use_composition": "False",
        }.items(),
    )
    startup_navigation = ExecuteProcess(
        cmd=[
            "ros2", "service", "call",
            "/lifecycle_manager_navigation/manage_nodes",
            "nav2_msgs/srv/ManageLifecycleNodes", "{command: 0}",
        ],
        output="screen",
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="True"),
            DeclareLaunchArgument("autostart", default_value="True"),
            DeclareLaunchArgument(
                "params_file",
                default_value=os.path.join(robot_pkg, "config", "nav2_params.yaml"),
            ),
            slam,
            # SLAM must publish the initial map->odom transform before Nav2
            # costmaps are activated.
            TimerAction(period=5.0, actions=[navigation]),
            # Nav2 processes need time to finish constructing lifecycle
            # services before their managed STARTUP transition.
            TimerAction(period=13.0, actions=[startup_navigation]),
        ]
    )
