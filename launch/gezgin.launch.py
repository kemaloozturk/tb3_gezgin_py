import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """tb3_gezgin_py gezgin dugumunu YAML parametre dosyasi ile baslatir."""
    default_params_file = os.path.join(
        get_package_share_directory('tb3_gezgin_py'),
        'config',
        'noktalar.yaml',
    )

    params_file_arg = DeclareLaunchArgument(
        'params_file',
        default_value=default_params_file,
        description='5 hedef noktanin okunacagi YAML parametre dosyasi',
    )

    gezgin_node = Node(
        package='tb3_gezgin_py',
        executable='gezgin',
        name='gezgin',
        output='screen',
        parameters=[LaunchConfiguration('params_file')],
    )

    return LaunchDescription([
        params_file_arg,
        gezgin_node,
    ])
