from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='diff_drive_l298n',
            executable='motor_node',
            name='motor_node',
            output='screen',
        ),
        Node(
            package='diff_drive_l298n',
            executable='keyboard_teleop_node',
            name='keyboard_teleop_node',
            output='screen',
        ),
        Node(
            package='diff_drive_l298n',
            executable='route_executor',
            name='route_executor',
            output='screen',
        ),
    ])
