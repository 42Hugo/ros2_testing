import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration




def generate_launch_description():
    pkg_share = get_package_share_directory('cartographer_slam')
    cartographer_config_dir = os.path.join(pkg_share, 'config')
    configuration_basename = 'cartographer.lua'
    map_server_yaml = os.path.join(pkg_share, 'maps', 'turtlebot_area.yaml')

    #launch configuration
    use_sim_time = LaunchConfiguration('use_sim_time')

    
    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[{'use_sim_time': True}, {'yaml_filename':map_server_yaml}],
    )



    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager',
        output='screen',
        parameters=[{'use_sim_time': True}, 
        {'autostart':True}, 
        {'node_names':['map_server']}],
    )
    
    

    return LaunchDescription([
        map_server,
        lifecycle_manager
    ])
