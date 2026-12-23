import mujoco

# 一个最小模型：世界里一个边长 0.2 米的红色方块，放在 2 米高
XML = """
<mujoco>
  <worldbody>
    <body name="box" pos="0 0 2">
      <freejoint/>
      <geom type="box" size="0.1 0.1 0.1" rgba="0.8 0.2 0.2 1"/>
    </body>
  </worldbody>
</mujoco>
"""

model = mujoco.MjModel.from_xml_string(XML)

print("刚体数 nbody :", model.nbody)      # 世界本身 + 方块 = 2
print("关节数 njnt  :", model.njnt)       # 一个自由关节（能往任意方向动）= 1
print("质量 body_mass:", model.body_mass) # [0. 8.] 方块质量 8 kg：半边长 0.1 → 边长 0.2 → 体积 0.008 m³ × 密度 1000
