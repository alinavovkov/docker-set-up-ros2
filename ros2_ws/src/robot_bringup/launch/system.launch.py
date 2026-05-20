from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    """
    Запуск всієї системи робота - запускає всі вузли одночасно
    
    Вузли:
    - motor_node: керування моторами через L298N
    - camera_node: обробка відео з арuco маркерами
    - keyboard_teleop_node: телеоперування за допомогою клавіатури
    """
    
    # Отримати директорію пакета diff_drive_l298n
    diff_drive_share_dir = get_package_share_directory('diff_drive_l298n')
    
    # Запуск вузла motor_node
    motor_node = Node(
        package='diff_drive_l298n',
        executable='motor_node',
        name='motor_node',
        output='screen',
        parameters=[]
    )
    
    # Запуск вузла camera_node
    camera_node = Node(
        package='camera_driver',
        executable='camera_node',
        name='camera_node',
        output='screen',
        parameters=[]
    )
    
    # Запуск вузла keyboard_teleop_node
    keyboard_teleop_node = Node(
        package='diff_drive_l298n',
        executable='keyboard_teleop_node',
        name='keyboard_teleop_node',
        output='screen',
        parameters=[]
    )
    
    return LaunchDescription([
        motor_node,
        camera_node,
        keyboard_teleop_node,
    ])
