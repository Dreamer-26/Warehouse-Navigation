import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():

    # Package paths
    nav2_bringup_dir = get_package_share_directory("nav2_bringup")
    robot_pkg_dir = get_package_share_directory("robomanthan_nav")

    # Default warehouse map and Nav2 configuration
    map_file = os.path.join(robot_pkg_dir, "maps", "warehouse_map.yaml")

    params_file = os.path.join(robot_pkg_dir, "config", "nav2_params.yaml")

    # Include the standard Nav2 bringup launch file
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, "launch", "bringup_launch.py")
        ),
        launch_arguments={
            "map": LaunchConfiguration("map"),
            "use_sim_time": LaunchConfiguration("use_sim_time"),
            "params_file": LaunchConfiguration("params_file"),
            "autostart": LaunchConfiguration("autostart"),
            "use_composition": "False",
        }.items(),
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("map", default_value=map_file),
            DeclareLaunchArgument("params_file", default_value=params_file),
            DeclareLaunchArgument("use_sim_time", default_value="True"),
            DeclareLaunchArgument("autostart", default_value="True"),
            nav2_launch,
        ]
    )
