import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    world_file = '/home/salah/hospital_robot_ws/src/hospital_robot/worlds/hospital.world'
    turtlebot3_gazebo = get_package_share_directory('turtlebot3_gazebo')

    return LaunchDescription([
        ExecuteProcess(
            cmd=['gzserver', '--verbose', '-s', 'libgazebo_ros_init.so',
                 '-s', 'libgazebo_ros_factory.so', world_file],
            output='screen'
        ),
        ExecuteProcess(
            cmd=['gzclient'],
            output='screen'
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'use_sim_time': True,
                'robot_description': open(
                    os.path.join(turtlebot3_gazebo, 'urdf', 'turtlebot3_burger.urdf')
                ).read()
            }]
        ),
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-entity', 'burger',
                       '-file', os.path.join(turtlebot3_gazebo,
                           'models', 'turtlebot3_burger', 'model.sdf'),
                       '-x', '0.0', '-y', '0.0', '-z', '0.01'],
            output='screen'
        ),
    ])
