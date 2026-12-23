import time

import rclpy
from geometry_msgs.msg import Twist


def main():
    rclpy.init()
    node = rclpy.create_node('square_drawer')
    pub = node.create_publisher(Twist, '/turtle1/cmd_vel', 10)

    forward = Twist()
    forward.linear.x = 2.0          # 直走：2 仿真单位/秒（turtlesim 单位不是米）

    turn = Twist()
    turn.angular.z = 1.5708         # 左转：1.57 弧度/秒（= 90°/秒）

    for side in range(4):        # 空 ①：正方形有几条边？
        for _ in range(10):         # 直走 1 秒（10 拍 × 0.1 秒）
            pub.publish(forward)
            time.sleep(0.1)
        for _ in range(10):         # 转 1 秒 → 刚好 90°
            pub.publish(turn)       # 空 ②：该发哪条消息？
            time.sleep(0.1)

    pub.publish(Twist())               # 空 ③：停下来要发什么？

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()