import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription

from launch_ros.actions import Node


def generate_launch_description():

    # ==========================================
    # 1. PACKAGE DIRECTORY
    # ==========================================

    package_path = get_package_share_directory("robomanthan_nav")

    # ==========================================
    # 2. SLAM CONFIGURATION FILE
    # ==========================================

    slam_config = os.path.join(package_path, "config", "slam_params.yaml")

    # ==========================================
    # 3. SLAM TOOLBOX NODE
    # ==========================================

    slam_node = Node(
        package="slam_toolbox",
        executable="async_slam_toolbox_node",
        name="slam_toolbox",
        output="screen",
        parameters=[slam_config],
    )

    # ==========================================
    # 4. LAUNCH DESCRIPTION
    # ==========================================

    return LaunchDescription([slam_node])
