"""카메라를 켜니 로봇이 비틀거려요. 왜? 진짜 ROS 2로 재기.
실행: python ros/two_jobs.py"""
import multiprocessing as mp
import threading
import time
import numpy as np
import rclpy
from rclpy.callback_groups import (
    MutuallyExclusiveCallbackGroup as Lane)
from rclpy.executors import (MultiThreadedExecutor,
                             SingleThreadedExecutor)
from std_msgs.msg import Float64
from old_news import promise


def talker(topic, hz):
    rclpy.init()
    n = rclpy.create_node('talk_' + topic)
    out = n.create_publisher(Float64, topic, promise(1))
    while True:
        out.publish(Float64(data=time.time()))
        time.sleep(1 / hz)


def brain(jobs, lanes, box, seconds=10):
    """jobs에 적힌 채널을 한 노드에서 같이 듣기"""
    rclpy.init()
    n = rclpy.create_node('brain_' + '_'.join(jobs))
    heard = []

    def joint(m):
        heard.append(time.time())    # 관절 소식 들은 시각

    def photo(m):
        time.sleep(0.060)            # 사진 보는 데 60 ms

    for name in jobs:
        n.create_subscription(
            Float64, name, dict(joint=joint, photo=photo)[name],
            promise(1), callback_group=Lane() if lanes else None)
    ex = (MultiThreadedExecutor(3) if lanes
          else SingleThreadedExecutor())
    ex.add_node(n)
    threading.Thread(target=ex.spin, daemon=True).start()
    time.sleep(seconds)
    if box:
        box.put(1000 * np.diff(heard[100:]))  # 소식 사이의 틈


def run(name, nodes, lanes=False):
    box = mp.Queue()
    team = [mp.Process(target=talker, args=t) for t in
            (('joint', 100), ('photo', 10))]
    team += [mp.Process(target=brain, args=(
        jobs, lanes, box if 'joint' in jobs else None))
        for jobs in nodes]
    for q in team:
        q.start()
    t = box.get()
    for q in team:
        q.kill()
    print(f'{name}: 보통 {np.median(t):4.1f} ms, 제일 길 때 '
          f'{t.max():5.1f} ms, 30 ms 넘은 적 {(t > 30).sum()}번')


if __name__ == '__main__':
    run('관절만 듣기         ', [['joint']])
    run('사진도 듣기, 한 줄  ', [['joint', 'photo']])
    run('사진도 듣기, 두 줄  ', [['joint', 'photo']], True)
    run('노드를 둘로 나누기  ', [['joint'], ['photo']])
