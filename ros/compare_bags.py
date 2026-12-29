"""녹화를 새 정책에게 다시 들려주고, 대답을 옛날과 비교하기
실행: python ros/compare_bags.py 옛가방 새가방"""
import sys
import numpy as np
import rosbag2_py as bag
from rclpy.serialization import deserialize_message
from sensor_msgs.msg import JointState


def answers(path):
    """보낸 시각표 -> 관절 명령 12개"""
    r = bag.SequentialReader()
    r.open(bag.StorageOptions(uri=path),
           bag.ConverterOptions('', ''))
    out = {}
    while r.has_next():
        topic, raw, _ = r.read_next()
        if topic == '/joint_targets':
            m = deserialize_message(raw, JointState)
            s = m.header.stamp
            out[s.sec, s.nanosec] = np.array(m.position)
    return out


if __name__ == '__main__':
    old, new = (answers(p) for p in sys.argv[1:3])
    both = sorted(old.keys() & new.keys())
    gap = np.array([np.abs(old[k] - new[k]).max() for k in both])
    print(f'옛날 대답 {len(old)}번, 새 대답 {len(new)}번, '
          f'겹치는 것 {len(both)}번')
    gap = np.degrees(gap)            # 첫 1초는 기억을 맞추는 시간
    print(f'차이: 첫 1초 {gap[:50].max():.2f}도, '
          f'그다음 제일 클 때 {gap[50:].max():.2f}도')
