"""Genera il modello MuJoCo (MJCF) della scimmietta bipede v3 con le proporzioni
della foto 20 (docs/concept/20-foto-ia-visiera-cammina.png).

Le misure vengono da tools/fattibilita.py (stessa fonte dello studio di
fattibilita'). Uso:
    python sim/scimmietta.py   # scrive sim/scimmietta_v3.xml (con vita) e sim/scimmietta_v3_senza_vita.xml
Convenzioni: x avanti, y sinistra, z alto; unita' SI.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import fattibilita as F  # noqa: E402

D = F.DIM
STS = dict(force=30 * 0.0981, kp=18.0)   # Feetech STS3215 12 V, stallo 2,94 N.m
SCS = dict(force=2.3 * 0.0981, kp=1.5)   # Feetech SCS0009 6 V, stallo 0,23 N.m

ANKLE_Z = F.L_FOOT_H
KNEE_Z = ANKLE_Z + F.L_SHIN
HIP_Z = KNEE_Z + F.L_THIGH
HIP_Y = F.HIP_HALF_WIDTH
PELVIS_Z = HIP_Z + 0.02
TORSO_H = D["busto_alt"]
TORSO_BOTTOM = PELVIS_Z + 0.005
TORSO_TOP = TORSO_BOTTOM + TORSO_H
SHOULDER_Z = TORSO_TOP - 0.025
SHOULDER_Y = D["spalle_larg"] / 2 - 0.022
HEAD_H, HEAD_W = D["testa_alt"], D["testa_larg"]
NECK_Z = TORSO_TOP + 0.008
HEAD_C = HEAD_H / 2 + 0.006   # centro testa sopra il collo

# Masse (kg), coerenti con tools/fattibilita.py
M = dict(
    pelvis=0.09, torso_frame=0.52, battery=0.16, tail=0.06,
    neck_yaw=0.07, neck_pitch=0.115, head=0.26, ear=0.02,
    hip_yaw=0.07, hip_roll=0.07, thigh=0.10, shin=0.075, foot=0.06,
    sh_pitch=0.07, upper_arm=0.08, forearm=0.07, hand=0.085,
)

# limiti dei giunti (gradi)
LIM = dict(
    hip_yaw=(-30, 30), hip_roll=(-30, 30), hip_pitch=(-100, 50), knee=(-5, 130), ankle=(-60, 60),
    sh_pitch=(-180, 60), sh_roll=(-10, 100), elbow=(-5, 130), wrist=(-90, 90), grip=(0, 60),
    neck_yaw=(-80, 80), neck_pitch=(-35, 35), neck_roll=(-25, 25), ear=(-40, 40), tail=(-45, 45),
)

JOINTS = []  # (nome, tipo servo)


# Molla di compensazione in vita (N.m/rad, riposo a busto dritto): con il busto
# piegato di 60 gradi per raccogliere da terra la gravita' chiede circa 1,36 N.m,
# sopra la nominale dello STS3215. Una molla torsionale da 1,25 N.m/rad ne
# compensa quasi tutta (vedi docs/FATTIBILITA.md, sezione 3).
WAIST_SPRING = 1.25


def j(name, axis, lim, servo, stiffness=0.0):
    JOINTS.append((name, servo, lim))
    extra = f' stiffness="{stiffness}" springref="0"' if stiffness else ""
    return (f'<joint name="{name}" axis="{axis}" range="{lim[0]} {lim[1]}" '
            f'class="{servo}"{extra}/>')


def leg(side):
    s = 1 if side == "sx" else -1
    y = s * HIP_Y
    n = side
    return f'''
      <body name="anca_yaw_{n}" pos="0 {y:.4f} {HIP_Z - PELVIS_Z:.4f}">
        {j(f"anca_imbardata_{n}", "0 0 1", LIM["hip_yaw"], "sts")}
        <geom type="box" size="0.018 0.014 0.012" pos="0 0 0.012" mass="{M['hip_yaw']}" material="scuro"/>
        <body name="anca_roll_{n}">
          {j(f"anca_rollio_{n}", "1 0 0", LIM["hip_roll"], "sts")}
          <geom type="box" size="0.02 0.015 0.012" mass="{M['hip_roll']}" material="scuro"/>
          <body name="coscia_{n}">
            {j(f"anca_beccheggio_{n}", "0 1 0", LIM["hip_pitch"], "sts")}
            <geom type="capsule" fromto="0 0 0 0 0 {-F.L_THIGH:.4f}" size="0.019" mass="{M['thigh']}" material="caramello"/>
            <body name="stinco_{n}" pos="0 0 {-F.L_THIGH:.4f}">
              {j(f"ginocchio_{n}", "0 1 0", LIM["knee"], "sts")}
              <geom type="capsule" fromto="0 0 0 0 0 {-F.L_SHIN:.4f}" size="0.017" mass="{M['shin']}" material="caramello"/>
              <body name="piede_{n}" pos="0 0 {-F.L_SHIN:.4f}">
                {j(f"caviglia_{n}", "0 1 0", LIM["ankle"], "sts")}
                <geom name="piede_{n}" type="box" size="{F.FOOT_LEN/2:.4f} {F.FOOT_W/2:.4f} 0.006"
                      pos="0.012 0 {-ANKLE_Z + 0.006:.4f}" mass="{M['foot']}" material="crema" friction="1.0 0.02 0.002"/>
                <site name="pianta_{n}" pos="0.012 0 {-ANKLE_Z:.4f}" size="0.005"/>
              </body>
            </body>
          </body>
        </body>
      </body>'''


def arm(side):
    s = 1 if side == "sx" else -1
    n = side
    return f'''
        <body name="spalla_{n}" pos="0 {s * SHOULDER_Y:.4f} {SHOULDER_Z - TORSO_BOTTOM:.4f}">
          {j(f"spalla_beccheggio_{n}", "0 1 0", LIM["sh_pitch"], "sts")}
          <geom type="sphere" size="0.022" mass="{M['sh_pitch']}" material="caramello"/>
          <body name="braccio_{n}">
            {j(f"spalla_rollio_{n}", f"{s} 0 0", LIM["sh_roll"], "sts")}
            <geom type="capsule" fromto="0 0 0 0 0 {-F.L_UPPER_ARM:.4f}" size="0.016" mass="{M['upper_arm']}" material="caramello"/>
            <body name="avambraccio_{n}" pos="0 0 {-F.L_UPPER_ARM:.4f}">
              {j(f"gomito_{n}", "0 -1 0", LIM["elbow"], "sts")}
              <geom type="capsule" fromto="0 0 0 0 0 {-F.L_FOREARM:.4f}" size="0.015" mass="{M['forearm']}" material="caramello"/>
              <body name="mano_{n}" pos="0 0 {-F.L_FOREARM:.4f}">
                {j(f"polso_{n}", "0 0 1", LIM["wrist"], "scs")}
                <geom type="cylinder" fromto="0 0 0 0 0 -0.02" size="0.017" mass="{M['hand'] - 0.02}" material="scuro"/>
                <geom type="capsule" fromto="0.008 0 -0.02 0.008 0 {-F.L_HAND:.4f}" size="0.006" mass="0.01" material="scuro"/>
                <body name="dito_{n}" pos="-0.008 0 -0.02">
                  {j(f"pinza_{n}", "0 1 0", LIM["grip"], "sts")}
                  <geom type="capsule" fromto="0 0 0 0 0 {-(F.L_HAND - 0.02):.4f}" size="0.006" mass="0.01" material="scuro"/>
                </body>
                <site name="presa_{n}" pos="0 0 {-F.L_HAND:.4f}" size="0.006"/>
              </body>
            </body>
          </body>
        </body>'''


def build(waist=True):
    """waist=True (default) include il giunto in vita (beccheggio del busto),
    necessario per raccogliere oggetti piatti da terra (vedi sim/README.md)."""
    JOINTS.clear()
    legs = leg("sx") + leg("dx")
    arms = arm("sx") + arm("dx")
    head = f'''
        <body name="collo_yaw" pos="0 0 {NECK_Z - TORSO_BOTTOM:.4f}">
          {j("collo_imbardata", "0 0 1", LIM["neck_yaw"], "sts")}
          <geom type="cylinder" size="0.022 0.008" mass="{M['neck_yaw']}" material="alluminio"/>
          <body name="collo_pitch">
            {j("collo_beccheggio", "0 1 0", LIM["neck_pitch"], "sts")}
            {j("collo_rollio", "1 0 0", LIM["neck_roll"], "sts")}
            <geom type="box" size="0.015 0.02 0.01" pos="0 0 0.01" mass="{M['neck_pitch']}" material="scuro"/>
            <body name="testa" pos="0 0 {HEAD_C:.4f}">
              <geom type="ellipsoid" size="{HEAD_H/2:.4f} {HEAD_W/2:.4f} {HEAD_H/2:.4f}" mass="{M['head']}" material="caramello"/>
              <geom type="ellipsoid" size="0.01 {HEAD_W*0.33:.4f} {HEAD_H*0.16:.4f}" pos="{HEAD_H/2 - 0.004:.4f} 0 0.008" mass="0.001" material="visiera"/>
              <geom type="cylinder" fromto="0 0 {HEAD_H/2 - 0.005:.4f} 0 0 {HEAD_H/2 + 0.012:.4f}" size="0.003" mass="0.001" material="scuro"/>
              <site name="camera" pos="{HEAD_H/2:.4f} 0 0.008" size="0.004"/>
              <body name="orecchio_sx" pos="0 {HEAD_W/2:.4f} 0.005">
                {j("orecchio_sx", "0 0 1", LIM["ear"], "scs")}
                <geom type="cylinder" fromto="0 0 0 0 0.012 0" size="0.028" mass="{M['ear']}" material="caramello"/>
              </body>
              <body name="orecchio_dx" pos="0 {-HEAD_W/2:.4f} 0.005">
                {j("orecchio_dx", "0 0 1", LIM["ear"], "scs")}
                <geom type="cylinder" fromto="0 0 0 0 -0.012 0" size="0.028" mass="{M['ear']}" material="caramello"/>
              </body>
            </body>
          </body>
        </body>'''
    xml = f'''<mujoco model="scimmietta_v3">
  <compiler angle="degree" autolimits="true"/>
  <option timestep="0.002" integrator="implicitfast"/>
  <visual><global offwidth="1280" offheight="720"/></visual>
  <default>
    <geom contype="1" conaffinity="0" condim="3" friction="0.8 0.02 0.002"/>
    <joint damping="0.3" armature="0.01" frictionloss="0.03"/>
    <default class="sts">
      <joint/>
      <position kp="{STS['kp']}" forcerange="{-STS['force']:.3f} {STS['force']:.3f}" kv="0.4"/>
    </default>
    <default class="scs">
      <joint armature="0.001" damping="0.02" frictionloss="0.005"/>
      <position kp="{SCS['kp']}" forcerange="{-SCS['force']:.3f} {SCS['force']:.3f}" kv="0.02"/>
    </default>
  </default>
  <asset>
    <texture name="griglia" type="2d" builtin="checker" rgb1="0.82 0.83 0.85" rgb2="0.76 0.77 0.8" width="300" height="300"/>
    <material name="pavimento" texture="griglia" texrepeat="8 8" reflectance="0.05"/>
    <material name="caramello" rgba="0.55 0.36 0.2 1"/>
    <material name="crema" rgba="0.92 0.86 0.72 1"/>
    <material name="scuro" rgba="0.12 0.12 0.13 1"/>
    <material name="alluminio" rgba="0.75 0.76 0.78 1" specular="0.8"/>
    <material name="visiera" rgba="0.02 0.02 0.03 1" specular="1"/>
    <material name="rosso" rgba="0.8 0.05 0.03 1"/>
  </asset>
  <worldbody>
    <light pos="0.6 -0.6 1.5" dir="-0.4 0.4 -1" diffuse="0.8 0.8 0.8"/>
    <light pos="-0.6 0.6 1.2" dir="0.4 -0.4 -1" diffuse="0.3 0.3 0.3"/>
    <geom name="pavimento" type="plane" size="3 3 0.05" material="pavimento" contype="1" conaffinity="1"/>
    <body name="bacino" pos="0 0 {PELVIS_Z:.4f}">
      <freejoint name="radice"/>
      <site name="imu" pos="0 0 0" size="0.005"/>
      <geom type="box" size="0.03 {HIP_Y + 0.012:.4f} 0.012" mass="{M['pelvis']}" material="scuro"/>
      {legs}
      <body name="busto" pos="0 0 0.005">
        {j("vita_beccheggio", "0 1 0", (-10, 60), "sts", WAIST_SPRING) if waist else ""}
        <geom type="box" size="0.04 {D['busto_larg']/2 - 0.02:.4f} {TORSO_H/2:.4f}" pos="0 0 {TORSO_H/2:.4f}" mass="{M['torso_frame']}" material="crema"/>
        <geom name="batteria" type="box" size="0.02 0.03 0.03" pos="-0.02 0 0.03" mass="{M['battery']}" material="scuro"/>
        <geom type="cylinder" fromto="0.041 0 {TORSO_H*0.62:.4f} 0.048 0 {TORSO_H*0.62:.4f}" size="0.008" mass="0.001" material="rosso"/>
        <geom type="capsule" fromto="0.03 {D['busto_larg']/2 - 0.018:.4f} 0.01 0.03 {D['busto_larg']/2 - 0.018:.4f} {TORSO_H - 0.01:.4f}" size="0.003" mass="0.001" material="alluminio"/>
        <geom type="capsule" fromto="0.03 {-(D['busto_larg']/2 - 0.018):.4f} 0.01 0.03 {-(D['busto_larg']/2 - 0.018):.4f} {TORSO_H - 0.01:.4f}" size="0.003" mass="0.001" material="alluminio"/>
        <body name="coda" pos="-0.045 0 0.02">
          {j("coda", "0 0 1", LIM["tail"], "scs")}
          <geom type="capsule" fromto="0 0 0 -0.07 0 0.02" size="0.009" mass="{M['tail']*0.5:.3f}" material="caramello"/>
          <geom type="capsule" fromto="-0.07 0 0.02 -0.09 0 0.1" size="0.008" mass="{M['tail']*0.35:.3f}" material="caramello"/>
          <geom type="capsule" fromto="-0.09 0 0.1 -0.07 0 0.14" size="0.007" mass="{M['tail']*0.15:.3f}" material="caramello"/>
        </body>
        {arms}
        {head}
      </body>
    </body>
  </worldbody>
  <actuator>
'''
    for name, servo, lim in JOINTS:
        xml += f'    <position name="{name}" joint="{name}" class="{servo}" ctrlrange="{lim[0]} {lim[1]}"/>\n'
    xml += '''  </actuator>
  <sensor>
    <framequat name="imu_quat" objtype="site" objname="imu"/>
    <gyro name="imu_gyro" site="imu"/>
    <accelerometer name="imu_acc" site="imu"/>
  </sensor>
</mujoco>
'''
    return xml


if __name__ == "__main__":
    for waist, fname in ((True, "scimmietta_v3.xml"), (False, "scimmietta_v3_senza_vita.xml")):
        with open(os.path.join(os.path.dirname(__file__), fname), "w") as f:
            f.write(build(waist))
    out = os.path.join(os.path.dirname(__file__), "scimmietta_v3.xml")
    import mujoco
    m = mujoco.MjModel.from_xml_path(out)
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    print(f"Scritto {out}: {m.nbody} corpi, {m.njnt - 1} giunti, {m.nu} attuatori, massa {sum(m.body_mass):.3f} kg")
