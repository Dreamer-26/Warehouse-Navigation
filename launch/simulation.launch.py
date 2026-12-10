import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription

from launch.actions import IncludeLaunchDescription, ExecuteProcess, TimerAction

from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch.substitutions import Command, FindExecutable

from launch_ros.actions import Node

from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    # ==========================================
    # 1. PACKAGE PATHS
    # ==========================================

    package_path = get_package_share_directory("robomanthan_nav")

    gazebo_ros_path = get_package_share_directory("gazebo_ros")

    # ==========================================
    # 2. ROBOT DESCRIPTION
    # ==========================================

    xacro_file = os.path.join(package_path, "urdf", "robot.urdf.xacro")

    robot_description = ParameterValue(
        Command([FindExecutable(name="xacro"), " ", xacro_file]), value_type=str
    )

    # ==========================================
    # 3. WAREHOUSE WORLD
    # ==========================================

    world_file = os.path.join(package_path, "worlds", "warehouse.world")

    # ==========================================
    # 4. GAZEBO SERVER
    # ==========================================

    server_launch_file = os.path.join(gazebo_ros_path, "launch", "gzserver.launch.py")

    gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(server_launch_file),
        launch_arguments={
            "world": world_file,
            "verbose": "true",
            "pause": "false",
        }.items(),
    )

    # ==========================================
    # 5. ROBOT STATE PUBLISHER
    # ==========================================

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": robot_description, "use_sim_time": True}],
    )

    # ==========================================
    # 6. SPAWN ROBOT IN GAZEBO
    # ==========================================

    spawn_robot = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=[
            "-entity",
            "robomanthan_robot",
            "-topic",
            "robot_description",
            "-x",
            "-4.0",
            "-y",
            "0.0",
            "-z",
            "0.02",
        ],
        output="screen",
    )

    # ==========================================
    # 7. STANDALONE GAZEBO GUI
    # ==========================================

    gazebo_gui = ExecuteProcess(
        cmd=["gzclient", "--verbose"],
        output="screen",
        additional_env={
            "GAZEBO_RESOURCE_PATH": "/usr/share/gazebo-11",
            "GAZEBO_MODEL_PATH": "/usr/share/gazebo-11/models",
            "GAZEBO_PLUGIN_PATH": "/usr/lib/x86_64-linux-gnu/gazebo-11/plugins",
        },
    )

    # ==========================================
    # 8. STARTUP DELAYS
    # ==========================================

    delayed_gui = TimerAction(period=3.0, actions=[gazebo_gui])

    delayed_spawn = TimerAction(period=5.0, actions=[spawn_robot])

    # ==========================================
    # 9. LAUNCH EVERYTHING
    # ==========================================

    return LaunchDescription(
        [gazebo_server, robot_state_publisher, delayed_gui, delayed_spawn]
    )
