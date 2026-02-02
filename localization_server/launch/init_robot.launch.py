import os 
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    
    init_node = Node(
    package='localization_server',
    executable='initial_pose_pub',
    name='initial_pose_pub',
    output='screen',
    parameters=[{'use_sim_time': True}, 
    ])



    return LaunchDescription([
    init_node
    ])