"""ROS 2로 관절 명령 하나가 갔다 오는 시간
RMW_IMPLEMENTATION=rmw_cyclonedds_cpp \\
    python ros/ping.py   처럼 우체부를 바꿔볼 수 있어요"""
import multiprocessing as mp
import os
import time
import numpy as np
import rclpy
from sensor_msgs.msg import JointState
from go2_sim import SURE


def pong():
    """받은 걸 그대로 돌려보내는 쪽"""
    rclpy.init()
    n = rclpy.create_node('pong')
    out = n.create_publisher(JointState, '/pong', SURE)
    n.create_subscription(JointState, '/ping',
                          out.publish, SURE)
    try:
        rclpy.spin(n)
    except rclpy.executors.ExternalShutdownException:
        pass


def ping(times=500):
    rclpy.init()
    n = rclpy.create_node('ping')
    out = n.create_publisher(JointState, '/ping', SURE)
    got = []
    n.create_subscription(
        JointState, '/pong',
        lambda m: got.append(time.perf_counter()), SURE)
    msg = JointState(position=[0.] * 12,
                     velocity=[0.] * 12,
                     effort=[0.] * 12)
    time.sleep(1.5)
    T = []
    for _ in range(times):
        got.clear()
        t = time.perf_counter()
        out.publish(msg)
        while not got and time.perf_counter() - t < 1:
            rclpy.spin_once(n, timeout_sec=.1)
        if got:
            T.append(1000 * (got[0] - t))
        time.sleep(.004)
    return np.array(T[20:])


if __name__ == '__main__':
    p = mp.Process(target=pong, daemon=True)
    p.start()
    T = ping()
    name = os.environ.get('RMW_IMPLEMENTATION',
                          '기본 (fastrtps)')
    print(f'{name}: 보통 {np.median(T):.2f} ms, '
          f'느린 1% {np.quantile(T, .99):.2f} ms')
    p.terminate()
