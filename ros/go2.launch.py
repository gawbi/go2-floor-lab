"""세 노드를 한 번에 켜기
ros2 launch ros/go2.launch.py delay_ms:=40.0"""
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument, ExecuteProcess)
from launch.substitutions import (
    LaunchConfiguration as Get)


def generate_launch_description():
    def node(file, *names):
        cmd = ['python3', f'ros/{file}', '--ros-args']
        for n in names:
            cmd += ['-p', [n, ':=', Get(n)]]
        return ExecuteProcess(cmd=cmd, output='screen')

    return LaunchDescription([
        DeclareLaunchArgument('speed',
                              default_value='0.5'),
        DeclareLaunchArgument('delay_ms',
                              default_value='0.0'),
        DeclareLaunchArgument('watchdog',
                              default_value='true'),
        node('go2_sim.py', 'watchdog'),
        node('go2_policy.py', 'speed', 'delay_ms'),
        node('go2_steer.py', 'speed'),
    ])
