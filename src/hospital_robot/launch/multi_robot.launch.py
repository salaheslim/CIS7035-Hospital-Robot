import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    world_file = '/home/salah/hospital_robot_ws/src/hospital_robot/worlds/hospital.world'
    turtlebot3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    urdf_file = os.path.join(turtlebot3_gazebo, 'urdf', 'turtlebot3_burger.urdf')
    robot_desc = open(urdf_file).read()

    return LaunchDescription([
        ExecuteProcess(
            cmd=['gzserver', '--verbose', '-s', 'libgazebo_ros_init.so',
                 '-s', 'libgazebo_ros_factory.so', world_file],
            output='screen'
        ),
        ExecuteProcess(cmd=['gzclient'], output='screen'),

        # Robot 1 - starts at corridor centre
        Node(package='robot_state_publisher', executable='robot_state_publisher',
            name='robot_state_publisher_1', namespace='robot1', output='screen',
            parameters=[{'use_sim_time': True, 'robot_description': robot_desc}]),
        Node(package='gazebo_ros', executable='spawn_entity.py',
            arguments=['-entity', 'robot1', '-file',
                os.path.join(turtlebot3_gazebo, 'models', 'turtlebot3_burger', 'model.sdf'),
                '-x', '0.0', '-y', '0.0', '-z', '0.01',
                '-robot_namespace', 'robot1'],
            output='screen'),

        # Robot 2 - starts at corridor east
        Node(package='robot_state_publisher', executable='robot_state_publisher',
            name='robot_state_publisher_2', namespace='robot2', output='screen',
            parameters=[{'use_sim_time': True, 'robot_description': robot_desc}]),
        Node(package='gazebo_ros', executable='spawn_entity.py',
            arguments=['-entity', 'robot2', '-file',
                os.path.join(turtlebot3_gazebo, 'models', 'turtlebot3_burger', 'model.sdf'),
                '-x', '3.0', '-y', '0.0', '-z', '0.01',
                '-robot_namespace', 'robot2'],
            output='screen'),

        # Robot 3 - starts at corridor west
        Node(package='robot_state_publisher', executable='robot_state_publisher',
            name='robot_state_publisher_3', namespace='robot3', output='screen',
            parameters=[{'use_sim_time': True, 'robot_description': robot_desc}]),
        Node(package='gazebo_ros', executable='spawn_entity.py',
            arguments=['-entity', 'robot3', '-file',
                os.path.join(turtlebot3_gazebo, 'models', 'turtlebot3_burger', 'model.sdf'),
                '-x', '-3.0', '-y', '0.0', '-z', '0.01',
                '-robot_namespace', 'robot3'],
            output='screen'),
    ])
