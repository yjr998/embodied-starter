# embodied-starter

MuJoCo 仿真 + ROS2 的最小可运行集合。每个脚本都能单独跑，用来验证「Python → MuJoCo → 物理引擎」和「rclpy → ROS2 话题 → 差速运动」这两条链路。

## 环境

- Ubuntu 22.04（WSL2）
- Python 3.10
- MuJoCo 3.17.0
- ROS2 Humble（turtlesim）
- mujoco-menagerie（UR5e 模型，按需下载）

## 快速开始

```bash
pip install -r requirements.txt

python3 info.py     # 读模型：刚体数 / 关节数 / 质量
python3 fall.py     # 看方块从 2 米落下、砸地、弹跳、静止

# ROS2 部分（另开一个终端先跑 turtlesim）
ros2 run turtlesim turtlesim_node
python3 square.py   # 往 /turtle1/cmd_vel 发 Twist，让乌龟画 2×2 仿真单位正方形

# 机械臂 UR5e（首次运行自动下载约 30 MB 模型）
python3 ur5e_arm.py # 伸出 → 预抓取位 → 收回
```

> `square.py` 需要系统已装 ROS2 Humble（`source /opt/ros/humble/setup.bash`）。

## 脚本

| 脚本 | 做什么 | 验证了什么 |
|---|---|---|
| `info.py` | 加载 MJCF 模型，打印 `nbody` / `njnt` / `body_mass` | 「半边长 → 体积 → 质量」的自动计算 |
| `fall.py` | 红色方块从 2 米落下，砸地面弹跳后静止 | `freejoint` 赋予自由度、`plane` 提供碰撞面、重力积分 |
| `square.py` | 往 `/turtle1/cmd_vel` 发 Twist，让乌龟走 2×2 仿真单位正方形 | ROS2 节点 / 话题 / Twist 消息；开环时间控制（实测闭合偏差约 1.5e-5 仿真单位） |
| `ur5e_arm.py` | UR5e 机械臂 6 关节：伸出 → 预抓取位 → 收回（线性插值 400 步/段） | 位置伺服 `data.ctrl`、关键帧 home、轨迹插值 |

## 演示

[▶ 点击查看演示视频](media/fall.mp4)

方块中心最终停在 `z = 0.100` —— 正好是它的半边长（方块中心离地 = 半边长）。

![turtlesim 画方](media/square.png)

[▶ 点击查看 UR5e 机械臂演示视频](media/ur5e.mp4)

## 模型

```xml
<mujoco>
  <worldbody>
    <geom name="floor" type="plane" size="5 5 0.1" rgba="0.9 0.9 0.9 1"/>
    <body name="box" pos="0 0 2">
      <freejoint/>
      <geom type="box" size="0.1 0.1 0.1" rgba="0.8 0.2 0.2 1"/>
    </body>
  </worldbody>
</mujoco>
```

三个容易踩的点：

1. **`size` 是半边长** —— `0.1` 意味着边长 0.2 米，体积 `0.2³ = 0.008 m³`
2. **质量是算出来的** —— 默认密度 1000 kg/m³，`0.008 × 1000 = 8 kg`（不是 1 kg）
3. **没有 `plane` 就没有地面** —— 方块会一路掉到负无穷，`qpos[2]` 永远不收敛

## 边界与已知限制

- **turtlesim 的长度单位是无量纲仿真单位，不是米**：`square.py` 为开环时间控制（无位姿反馈），2×2 正方形与闭合偏差均以仿真单位计。
- **UR5e 演示没有物体与夹爪闭环**：「抓取」仅指预抓取位，不是自主抓取；轨迹为关节空间线性插值。
- **WSLg 下请加载 `ur5e.xml` 而非 `scene.xml`**：后者的大尺寸天空盒纹理会导致 WSLg 虚拟 GPU 崩溃（D3D12 设备移除）。
- 模型文件由 `mujoco-menagerie` 按需下载，不随本仓库分发。

## 模型许可

UR5e 模型来自 [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie)，许可证为 BSD-3-Clause（Copyright 2018 ROS Industrial Consortium）。

## 目录

```
.
├── info.py           读模型
├── fall.py           落体 + 碰撞
├── square.py         ROS2 节点：发 Twist 让乌龟画方
├── ur5e_arm.py       UR5e 机械臂：伸出 → 预抓取位 → 收回
├── media/
│   ├── fall.mp4      演示录像
│   ├── square.png    turtlesim 画方
│   └── ur5e.mp4      UR5e 三段动作
├── requirements.txt
└── README.md
```

## 路线

- [x] MuJoCo 装好，读模型、看落体
- [x] ROS2 Humble + turtlesim（节点 / 话题 / 消息）
- [x] 机械臂关节控制（伸出 → 预抓取位 → 收回）
- [ ] LangGraph + MuJoCo 任务规划闭环
