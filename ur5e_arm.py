import time                 # time.sleep：让程序歇一会儿（用来控制动画的速度）

import mujoco               # MuJoCo 本体
import mujoco.viewer        # 3D 窗口（launch_passive / sync 在这里）
import mujoco_menagerie     # 找 UR5e 模型路径的包
import numpy as np          # 数组（算插值要用）

SCENE = mujoco_menagerie.get("universal_robots_ur5e").path() / "ur5e.xml"
#       ↑ 找模型目录                       ↑ 只要机械臂那个 ur5e.xml（不要 scene.xml）

model = mujoco.MjModel.from_xml_path(str(SCENE))   # 读模型 → 6 个关节 + 6 个位置伺服
data = mujoco.MjData(model)                        # data：存「当前状态」—— qpos / ctrl / ...
mujoco.mj_resetDataKeyframe(model, data, 0)        # 回到第 0 个 keyframe = home 姿态


def move_to(target, steps=400):
    """把 6 个目标角（data.ctrl）从现在的值，分 400 小步慢慢挪到 target。"""
    start = data.ctrl.copy()          # ① 记下「出发时」的 6 个目标角
                                      #   必须 .copy()！不复制的话，下面一改 data.ctrl，start 也跟着变
    for i in range(steps):            # ② 走 400 小步
        k = (i + 1) / steps           # ③ 这一步的进度 0 → 1
                                      #   （为什么 i+1：i 从 0 到 399，i+1 才能让最后一步刚好 = 1）
        data.ctrl[:] = start + (target - start) * k
                                      # ④ 线性插值：起点 +（终点 − 起点）× 进度
                                      #   data.ctrl[:] 是「原地」改这 6 个数；写成 data.ctrl = ...
                                      #   是给属性换绑一个新数组，mujoco 就不认了
        mujoco.mj_step(model, data)   # ⑤ 物理往前走一小步（默认 0.002 秒）
        viewer.sync()                 # ⑥ 把新画面刷出来（passive 模式要自己调）
        time.sleep(0.003)             # ⑦ 歇 3 毫秒：400 步 × 3ms ≈ 1.2 秒 → 看着是「慢慢走」
                                      #   不 sleep 的话 400 步一瞬间跑完，就像瞬移


# 三个姿态：每个都是 6 个数 = 6 个关节的目标角
HOME = model.key_qpos[0].copy()     # 模型自带的 home（就是上面那个 keyframe）
REACH = np.array([-1.5708, -0.6, 1.0, -1.9, -1.5708, 0.0])   # 伸出
GRASP = np.array([-1.5708, -0.2, 0.8, -2.2, -1.5708, 0.0])   # 预抓取位（无物体/夹爪闭环）

# with 上下文管理器：进入这一行 = 开窗口；离开这个块（缩进结束）= 自动关窗口
with mujoco.viewer.launch_passive(model, data) as viewer:
    # ↑ viewer 到这儿才被创建。
    #   但 move_to 里用 viewer 没问题 —— Python 的函数是「调用时」才去找名字，
    #   真调 move_to(REACH) 时 viewer 已经存在了（所以顺序不能反）
    move_to(REACH)      # ① 伸出
    move_to(GRASP)      # ② 预抓取位
    move_to(HOME)       # ③ 收回

    while viewer.is_running():      # 让窗口一直开着，等你关掉（也给你录屏留时间）
        mujoco.mj_step(model, data) # 继续推物理（这时已经回到 HOME 了）
        viewer.sync()
        time.sleep(0.01)            # 10ms 一步，省点 CPU
