import os 
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

#to launch another launch file
from launch.launch_description_sources import PythonLaunchDescriptionSource 
from launch.actions import IncludeLaunchDescription

def generate_launch_description():

    pkg_share = get_package_share_directory('path_planner_server')
    localization_pkg = get_package_share_directory('localization_server')
    launch_localization = os.path.join(localization_pkg,'launch','localization.launch.py')


    planner_config = os.path.join(pkg_share,'config','planner_server.yaml')
    controller_yaml = os.path.join(pkg_share,'config','controller.yaml')
    bt_navigator_yaml =  os.path.join(pkg_share,'config','bt_navigator.yaml')
    recovery_yaml = os.path.join(pkg_share,'config','recovery.yaml')


    planner_server = Node(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        output='screen',
        parameters=[planner_config])
    
    controller = Node(
        name='controller_server',
        package='nav2_controller',
        executable='controller_server',
        output='screen',
        parameters=[controller_yaml]
    )

    bt_navigator = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        output='screen',
        parameters=[bt_navigator_yaml]
    )

    recoveries_server = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='recoveries_server',
        parameters=[recovery_yaml],
        output='screen')

    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_path',
        output='screen',
        parameters=[{'use_sim_time': True},
                    {'autostart': True},
                    {'node_names': ['planner_server','controller_server', 'bt_navigator','recoveries_server']}]
    )
        
    #to launch the localization server
    localization_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([launch_localization])
    )
    

    return LaunchDescription([
        localization_server,
        planner_server,
        controller,
        bt_navigator,
        recoveries_server,
        lifecycle_manager
    ])