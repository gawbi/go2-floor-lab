"""줄이 길면 얼마나 옛날 소식을 볼까? 진짜 ROS 2로 재기.
실행: python ros/old_news.py"""
import multiprocessing as mp
import time
import numpy as np
import rclpy
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import Float64


def promise(depth):
    return QoSProfile(
        depth=depth,
        reliability=ReliabilityPolicy.BEST_EFFORT)


def camera(depth):
    """1초에 30번, 보낸 시각을 보내요"""
    rclpy.init()
    n = rclpy.create_node('camera')
    out = n.create_publisher(Float64, '/photo',
                             promise(depth))
    while True:
        out.publish(Float64(data=time.time()))
        time.sleep(1 / 30)


def slow_brain(depth, seconds=8):
    """한 장 보는 데 50 ms 걸리는 정책"""
    rclpy.init()
    n = rclpy.create_node('brain')
    age = []

    def look(m):
        age.append(1000 * (time.time() - m.data))
        time.sleep(0.050)            # 생각하는 중

    n.create_subscription(Float64, '/photo', look,
                          promise(depth))
    end = time.time() + seconds
    while time.time() < end:
        rclpy.spin_once(n, timeout_sec=0.1)
    return np.array(age[40:])        # 줄이 찬 뒤부터


def job(depth, box):
    box.put(slow_brain(depth))


if __name__ == '__main__':
    for depth in (10, 5, 1):
        cam = mp.Process(target=camera, args=(depth,),
                         daemon=True)
        cam.start()
        box = mp.Queue()
        p = mp.Process(target=job, args=(depth, box))
        p.start()
        a = box.get()
        p.join()
        cam.kill()
        print(f'줄 {depth:2d}개: 보는 사진의 나이 '
              f'보통 {np.median(a):.0f} ms '
              f'(식 {1000 * depth / 30:.0f} ms)')
