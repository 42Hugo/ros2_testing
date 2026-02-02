import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from ros_gz_bridge.actions import RosGzBridge
from ros_gz_sim.actions import GzServer

def generate_launch_description():
    pkg_share = get_package_share_directory('diffbot_desc')
    default_model_path = os.path.join(pkg_share, 'urdf', 'diffbot.sdf')
    default_rviz_config_path = os.path.join(pkg_share, 'rviz', 'config.rviz')

    #required to run gazebo sim:
    bridge_config_path = os.path.join(pkg_share, 'config', 'bridge_config.yaml')
    world_path = os.path.join(pkg_share, 'world', 'my_world.sdf')
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')
    gz_spawn_model_launch_source = os.path.join(ros_gz_sim_share, "launch", "gz_spawn_model.launch.py")

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': Command(['xacro ', LaunchConfiguration('model')])}, {'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    #Wee added the use_sim_time to the parameters 
    """
    Many ROS2 nodes such as RViz2 use the parameter use_sim_time which 
    if set to True will indicate to the node to begin subscribing 
    to the /clock topic and synchronizing to the published simulation 
    time.
    """

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', LaunchConfiguration('rvizconfig')],
    )

    ### Joint state ublisher are no longer required as they will be handled by gaebo###
    """
    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{'robot_description': Command(['xacro ', default_model_path])}],
        condition=UnlessCondition(LaunchConfiguration('gui'))
    )
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        condition=IfCondition(LaunchConfiguration('gui'))
    )
    """



    #starting gazebo new nodes requirements
    gz_server = GzServer(
        world_sdf_file=world_path,
        container_name='ros_gz_container',
        create_own_container='True',
        use_composition='True',
    )
    ros_gz_bridge = RosGzBridge(
        bridge_name='ros_gz_bridge',
        config_file=bridge_config_path,
        container_name='ros_gz_container',
        create_own_container='False',
        use_composition='True',
    )
    spawn_entity = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gz_spawn_model_launch_source),
        launch_arguments={
            'world': 'my_world',
            'topic': '/robot_description',
            'entity_name': 'diff_bot',
            'z': '0.65',
        }.items(),
    )

    robot_localization_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[os.path.join(pkg_share, 'config/ekf.yaml'), {'use_sim_time': LaunchConfiguration('use_sim_time')}]
        #remappings=[('/odometry/filtered', '/odom')],
    )


    #since we only have a depthcamera and no lidar we need
    #to publish a /scan topic, a 2D scan based on the depthcamera using the folowingpackage
    depthimage_to_laserscan = Node(
        package='depthimage_to_laserscan',
        executable='depthimage_to_laserscan_node',
        name='depthimage_to_laserscan',
        #we need a remapping, because the node standard topic name doesn't match my setup
        remappings=[
        ('depth', '/depth_camera/image_raw'),
        ('depth_camera_info', '/depth_camera/camera_info'),
        ('scan', '/scan')
        ],
        parameters=[{
        'output_frame': 'base_link',
        'range_min': 0.3,
        'range_max': 8.0,
        'scan_height': 1
        }]
    )

    pointcloud_to_laserscan = Node(
        package='pointcloud_to_laserscan',
        executable='pointcloud_to_laserscan_node',
        name='pointcloud_to_laserscan',
        #we need a remapping, because the node standard topic name doesn't match my setup
        remappings=[
        ('cloud_in', '/depth_camera/points'),
        ('scan', '/scan')
        ],
        parameters=[{
        'target_frame': 'base_link',
        'min_height': -10.0,
        'max_height': 10.0,
        'angle_min': -1.57,
        'angle_max': 1.57,
        'angle_increment': 0.0087,
        'range_min': 0.05,
        'range_max': 10.0,
        'use_inf': True,
        'use_sim_time': True,
        }]
    )
    """
    slam_toolbox = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        remappings=[
        ('odom', '/demo/odom'),
        ('scan', '/scan')
        ],
        parameters=[{
            'use_sim_time': True
        }]
    )"""

    #commented nodes not needed to run gazebo

    return LaunchDescription([
        #commented nodes nt needed to run gazebo
        #DeclareLaunchArgument(name='gui', default_value='True', description='Flag to enable joint_state_publisher_gui'),
        #joint_state_publisher_node,
        #joint_state_publisher_gui_node,
        
        
        DeclareLaunchArgument(name='model', default_value=default_model_path, description='Absolute path to robot model file'),
        DeclareLaunchArgument(name='rvizconfig', default_value=default_rviz_config_path, description='Absolute path to rviz config file'),

        #needed to sinc the clock between simulation and ros2
        DeclareLaunchArgument(name='use_sim_time', default_value='True', description='Flag to enable use_sim_time'),
        ExecuteProcess(cmd=['gz', 'sim', '-g'], output='screen'),
        gz_server,
        ros_gz_bridge,
        spawn_entity,
        robot_localization_node, #sensor fusion for the odometry
        pointcloud_to_laserscan,
        #slam_toolbox,
        
        
        robot_state_publisher_node,
        rviz_node
    ])