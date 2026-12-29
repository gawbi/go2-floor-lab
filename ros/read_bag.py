"""녹화한 가방을 열어 언제, 왜 넘어졌는지 찾기
실행: python ros/read_bag.py 가방_폴더"""
import sys
import numpy as np
import rosbag2_py as bag
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

r = bag.SequentialReader()
r.open(bag.StorageOptions(uri=sys.argv[1]),
       bag.ConverterOptions('', ''))
kind = {t.name: get_message(t.type)
        for t in r.get_all_topics_and_types()}

pose, late, t0 = [], [], None
while r.has_next():
    topic, raw, t = r.read_next()
    msg = deserialize_message(raw, kind[topic])
    s = msg.header.stamp
    sent = s.sec + s.nanosec / 1e9
    if topic == '/odom':
        q = msg.pose.pose.orientation
        up = 1 - 2 * (q.x ** 2 + q.y ** 2)
        tilt = np.degrees(np.arccos(up))
        pose.append((sent, msg.pose.pose.position.z,
                     tilt))
    if topic == '/joint_targets':
        t0 = t0 or sent           # 첫 명령부터 0초
        late.append((sent, 1000 * (t / 1e9 - sent)))

pose, late = np.array(pose), np.array(late)
print('초   몸높이  기울기  명령 늦음')
for s in range(int(pose[-1, 0] - t0) + 1):
    a = pose[(pose[:, 0] >= t0 + s) &
             (pose[:, 0] < t0 + s + 1)]
    b = late[(late[:, 0] >= t0 + s) &
             (late[:, 0] < t0 + s + 1)]
    if len(a) and len(b):
        print(f'{s}   {a[:, 1].mean():.2f} m  '
              f'{a[:, 2].max():4.0f}도  '
              f'{np.median(b[:, 1]):.0f} ms')
fell = pose[pose[:, 2] > 60]
if len(fell):
    print(f'{fell[0, 0] - t0:.1f}초에 넘어짐')
