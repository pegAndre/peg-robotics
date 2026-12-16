"""Modello MuJoCo "da animazione" della scimmietta v3 (proporzioni della foto 20).

Serve allo studio dei movimenti: le mosse sono animazioni a keyframe con IK,
non una simulazione dinamica. Lo scheletro (lunghezze, posizione e asse dei
giunti, nomi, limiti, masse) e' lo stesso del modello di simulazione
`sim/scimmietta_v3.xml` (thread piano/fattibilita', misure in
`tools/fattibilita.py`, 46 cm), cosi' le traiettorie delle mosse si possono usare
come riferimento per il training. Cambia solo la "pelle": gusci arrotondati,
visiera con occhi luminosi, dita, coda segmentata, LED.
`python movimenti/verifica_allineamento.py` controlla che i due modelli coincidano.

Uso:
    python movimenti/modello.py        # scrive movimenti/scimmietta_anim.xml

Convenzioni (come sim/): x avanti, y sinistra, z su; angoli dei giunti in gradi nel MJCF.
  anca_beccheggio negativo = coscia in avanti; ginocchio positivo = piegato;
  caviglia = -(anca + ginocchio) per piede piatto; vita_beccheggio positivo = busto in avanti;
  spalla_beccheggio negativo = braccio in avanti (-180 = braccio in alto);
  spalla_rollio positivo = braccio verso l'esterno; gomito positivo = piegato;
  pinza 0 = chiusa, 60 = aperta; collo_beccheggio positivo = guarda in basso;
  collo_imbardata positivo = guarda a sinistra; collo_rollio positivo = testa inclinata a destra;
  orecchio_sx positivo = indietro, orecchio_dx positivo = avanti (asse z non specchiato);
  coda positivo = verso sinistra.
"""
import os
from pathlib import Path

# ---------------------------------------------------------------- scheletro (da tools/fattibilita.py)
K = 0.46 / 690                      # metri per pixel della foto 20 (altezza 46 cm)
PX = dict(testa_alt=203, testa_larg=245, busto_alt=205, busto_larg=180, spalle_larg=325,
          coscia=85, stinco=95, caviglia_da_terra=50, piede_lung=140, piede_larg=90,
          anche_distanza=115, braccio=95, avambraccio=80, mano=80)
D = {k: v * K for k, v in PX.items()}

ANKLE_Z = D["caviglia_da_terra"]
L_SHIN, L_THIGH = D["stinco"], D["coscia"]
HIP_Z = ANKLE_Z + L_SHIN + L_THIGH
HIP_Y = D["anche_distanza"] / 2
PELVIS_Z = HIP_Z + 0.02
TORSO_H = D["busto_alt"]
TORSO_OFF = 0.005                    # busto sopra il bacino
SHOULDER_Z = TORSO_OFF + TORSO_H - 0.025   # rispetto al busto
SHOULDER_Y = D["spalle_larg"] / 2 - 0.022
NECK_Z = TORSO_H + 0.008             # base del collo rispetto al busto
HEAD_H, HEAD_W = D["testa_alt"], D["testa_larg"]
HEAD_C = HEAD_H / 2 + 0.006
L_UA, L_FA, L_HAND = D["braccio"], D["avambraccio"], D["mano"]
FOOT_L, FOOT_W = D["piede_lung"], D["piede_larg"]
FOOT_X = 0.012                       # centro del piede davanti alla caviglia

# molla torsionale di compensazione in vita (N.m/rad, riposo a busto dritto), come sim/scimmietta.py:
# scarica il servo della vita quando il busto e' piegato per raccogliere da terra
MOLLA_VITA = 1.25

# masse (kg) come sim/scimmietta.py
M = dict(pelvis=0.09, torso_frame=0.52, battery=0.16, tail=0.06,
         neck_yaw=0.07, neck_pitch=0.115, head=0.26, ear=0.02,
         hip_yaw=0.07, hip_roll=0.07, thigh=0.10, shin=0.075, foot=0.06,
         sh_pitch=0.07, upper_arm=0.08, forearm=0.07, hand=0.085)

# limiti (gradi) come sim/scimmietta.py; vita come indicato dal thread di simulazione
LIM = dict(hip_yaw=(-30, 30), hip_roll=(-30, 30), hip_pitch=(-100, 50), knee=(-5, 130), ankle=(-60, 60),
           sh_pitch=(-180, 60), sh_roll=(-10, 100), elbow=(-5, 130), wrist=(-90, 90), grip=(0, 60),
           neck_yaw=(-80, 80), neck_pitch=(-35, 35), neck_roll=(-25, 25), ear=(-40, 40), tail=(-45, 45),
           waist=(-10, 60))

# i 27 giunti motorizzati (26 + vita) con il servo previsto
GIUNTI = {}

COL = dict(caramello="0.36 0.20 0.10 1", crema="0.86 0.78 0.62 1", scuro="0.07 0.07 0.08 1",
           alluminio="0.78 0.79 0.81 1", gomma="0.03 0.03 0.03 1", rosso="0.75 0.06 0.04 1",
           giallo="0.90 0.70 0.10 1")

_meshes = {}


def f(v):
    return " ".join(f"{x:.4f}" for x in v)


def rbox(size, e):
    key = tuple(round(s, 4) for s in size) + (e,)
    if key not in _meshes:
        _meshes[key] = f"rb{len(_meshes)}"
    return _meshes[key]


def RB(pos, size, mat, e=0.25, extra=""):
    """Guscio arrotondato (supersfera) con semiassi size."""
    return f'<geom type="mesh" mesh="{rbox(size, e)}" pos="{f(pos)}" material="{mat}" {extra}/>'


def G(**kw):
    return "<geom " + " ".join(f'{k}="{v}"' for k, v in kw.items()) + "/>"


def I(pos, mass, r=0.02):
    i = 0.4 * mass * r * r
    return f'<inertial pos="{f(pos)}" mass="{mass:.4g}" diaginertia="{i:.2e} {i:.2e} {i:.2e}"/>'


def J(name, axis, lim, servo, molla=0.0):
    """giunto motorizzato; molla = rigidezza (N.m/rad) di una molla con riposo a 0 gradi"""
    GIUNTI[name] = servo
    extra = f' stiffness="{molla}" springref="0"' if molla else ""
    return f'<joint name="{name}" axis="{axis}" range="{lim[0]} {lim[1]}"{extra}/>'


def Jp(name, axis, lim):
    """giunto passivo, solo per l'animazione (dita, segmenti della coda)"""
    return f'<joint name="{name}" axis="{axis}" range="{lim[0]} {lim[1]}"/>'


CY = 'quat="0.7071 0.7071 0 0"'   # cilindro con asse y
CX = 'quat="0.7071 0 0.7071 0"'   # cilindro con asse x


def gamba(n, s):
    return f'''
      <body name="anca_yaw_{n}" pos="0 {s*HIP_Y:.4f} {HIP_Z-PELVIS_Z:.4f}">
        {J(f"anca_imbardata_{n}", "0 0 1", LIM["hip_yaw"], "STS3215")}
        {I((0, 0, 0.012), M['hip_yaw'])}
        {RB((0, 0, 0.013), (0.019, 0.015, 0.011), 'scuro')}
        <body name="anca_roll_{n}">
          {J(f"anca_rollio_{n}", "1 0 0", LIM["hip_roll"], "STS3215")}
          {I((0, 0, 0), M['hip_roll'])}
          {G(type='cylinder', size='0.0135 0.019', quat='0.7071 0 0.7071 0', material='scuro')}
          <body name="coscia_{n}">
            {J(f"anca_beccheggio_{n}", "0 1 0", LIM["hip_pitch"], "STS3215")}
            {I((0, 0, -L_THIGH/2), M['thigh'])}
            {G(type='cylinder', size='0.0145 0.0215', material='scuro', quat='0.7071 0.7071 0 0')}
            {RB((0.002, 0, -L_THIGH*0.52), (0.022, 0.0225, L_THIGH*0.46), 'caramello')}
            <body name="stinco_{n}" pos="0 0 {-L_THIGH:.4f}">
              {J(f"ginocchio_{n}", "0 1 0", LIM["knee"], "STS3215")}
              {I((0, 0, -L_SHIN/2), M['shin'])}
              {G(type='cylinder', size='0.015 0.0225', material='scuro', quat='0.7071 0.7071 0 0')}
              {RB((-0.001, 0, -L_SHIN*0.5), (0.0195, 0.021, L_SHIN*0.40), 'caramello')}
              {RB((0.018, 0, -L_SHIN*0.12), (0.006, 0.015, 0.011), 'crema')}
              <body name="piede_{n}" pos="0 0 {-L_SHIN:.4f}">
                {J(f"caviglia_{n}", "0 1 0", LIM["ankle"], "STS3215")}
                {I((FOOT_X, 0, -ANKLE_Z+0.008), M['foot'])}
                {G(type='cylinder', size='0.0125 0.0205', material='scuro', quat='0.7071 0.7071 0 0')}
                {RB((FOOT_X, 0, -ANKLE_Z+0.017), (FOOT_L/2-0.003, FOOT_W/2-0.003, 0.0125), 'crema', e=0.4)}
                {RB((FOOT_X+0.003, 0, -ANKLE_Z+0.0045), (FOOT_L/2, FOOT_W/2, 0.0047), 'gomma', e=0.3)}
                <site name="pianta_{n}" pos="{FOOT_X} 0 {-ANKLE_Z:.4f}" size="0.004"/>
              </body>
            </body>
          </body>
        </body>
      </body>'''


def braccio(n, s):
    dita = []
    # dita rispetto al perno della pinza, che sta in (-0.008, 0, -0.02) come in sim/
    for k, (x, y, ax) in enumerate([(0.017, 0.0, "0 -1 0"), (0.0, 0.0075, "0 1 0"), (0.0, -0.0075, "0 1 0")]):
        dita.append(f'''
                <body name="dito{k}_{n}" pos="{x} {y} 0.004">
                  {Jp(f"dito{k}_{n}", ax, (-40, 60))}
                  {I((0, 0, -0.015), 1e-4, r=0.01)}
                  {G(type='capsule', fromto='0 0 0 0 0 -0.016', size='0.0062', material='crema')}
                  {G(type='capsule', fromto='0 0 -0.017 0 0 -0.033', size='0.0058', material='gomma')}
                </body>''')
    return f'''
        <body name="spalla_{n}" pos="0 {s*SHOULDER_Y:.4f} {SHOULDER_Z-TORSO_OFF:.4f}">
          {J(f"spalla_beccheggio_{n}", "0 1 0", LIM["sh_pitch"], "STS3215")}
          {I((0, 0, 0), M['sh_pitch'])}
          {G(type='cylinder', size='0.016 0.012', pos=f'0 {-s*0.012:.4f} 0', material='scuro', quat='0.7071 0.7071 0 0')}
          <body name="braccio_{n}">
            {J(f"spalla_rollio_{n}", f"{s} 0 0", LIM["sh_roll"], "STS3215")}
            {I((0, 0, -L_UA/2), M['upper_arm'])}
            {G(type='ellipsoid', size='0.024 0.022 0.024', pos=f'0 {s*0.002:.4f} -0.004', material='caramello')}
            {RB((0, 0, -L_UA*0.55), (0.018, 0.017, L_UA*0.36), 'caramello')}
            <body name="avambraccio_{n}" pos="0 0 {-L_UA:.4f}">
              {J(f"gomito_{n}", "0 -1 0", LIM["elbow"], "STS3215")}
              {I((0, 0, -L_FA/2), M['forearm'])}
              {G(type='cylinder', size='0.0125 0.0185', material='scuro', quat='0.7071 0.7071 0 0')}
              {RB((0, 0, -L_FA*0.48), (0.019, 0.018, L_FA*0.36), 'caramello')}
              {G(type='cylinder', size='0.0175 0.003', pos=f'0 0 {-L_FA+0.004:.4f}', material='crema')}
              <body name="mano_{n}" pos="0 0 {-L_FA:.4f}">
                {J(f"polso_{n}", "0 0 1", LIM["wrist"], "SCS0009")}
                {I((0, 0, -0.015), M['hand'])}
                {G(type='cylinder', size='0.0165 0.0075', pos='0 0 -0.0075', material='crema')}
                {G(type='cylinder', size='0.012 0.003', pos='0 0 -0.0165', material='scuro')}
                {G(type='cylinder', size='0.0035 0.0035', pos='0.0 0.0 -0.02', material='scuro')}
                <site name="presa_{n}" pos="0 0 {-L_HAND:.4f}" size="0.004"/>
                <body name="pinza_{n}" pos="-0.008 0 -0.02">
                  {J(f"pinza_{n}", "0 1 0", LIM["grip"], "STS3215")}
                  {I((0, 0, -0.02), 1e-4, r=0.01)}
                  {''.join(dita)}
                </body>
              </body>
            </body>
          </body>
        </body>'''


def coda():
    # linea media della coda (piano x-z del busto): scende dietro il bacino, risale e si arriccia
    pts = [(0, 0), (-0.028, -0.018), (-0.058, -0.016), (-0.082, 0.004), (-0.096, 0.036), (-0.100, 0.074),
           (-0.096, 0.112), (-0.082, 0.142), (-0.060, 0.158), (-0.038, 0.152)]
    out, close = [], []
    for i in range(1, len(pts)):
        dx, dz = pts[i][0] - pts[i-1][0], pts[i][1] - pts[i-1][1]
        r = 0.0105 - 0.0005 * i
        if i == 1:
            out.append('<body name="coda" pos="-0.045 0 0.02">')
            out.append(J("coda", "0 0 1", LIM["tail"], "SCS0009"))
            out.append(I((-0.06, 0, 0.05), M["tail"], r=0.05))
        else:
            px, pz = pts[i-1][0] - pts[i-2][0], pts[i-1][1] - pts[i-2][1]
            out.append(f'<body name="coda{i}" pos="{px:.4f} 0 {pz:.4f}">')
            out.append(Jp(f"coda_seg{i}", "0 0 1", (-30, 30)))
            out.append(I((0, 0, 0), 1e-4, r=0.01))
        out.append(G(type="capsule", fromto=f"0 0 0 {dx*0.86:.4f} 0 {dz*0.86:.4f}", size=f"{r:.4f}", material="caramello"))
        out.append(G(type="cylinder", fromto=f"{dx*0.86:.4f} 0 {dz*0.86:.4f} {dx:.4f} 0 {dz:.4f}", size=f"{r*0.72:.4f}", material="scuro"))
        close.append("</body>")
    out.append(f'<geom name="led_coda" type="sphere" size="0.0095" pos="{dx:.4f} 0 {dz:.4f}" material="led_coda"/>')
    return "\n".join(out + close)


def orecchio(n, s):
    return f'''
              <body name="orecchio_{n}" pos="0 {s*HEAD_W/2:.4f} 0.005">
                {J(f"orecchio_{n}", "0 0 1", LIM["ear"], "SCS0009")}
                {I((0, s*0.006, 0), M['ear'])}
                {G(type='cylinder', size='0.032 0.0105', pos=f'0 {s*0.002:.4f} 0', material='caramello', quat='0.7071 0.7071 0 0')}
                {G(type='cylinder', size='0.0235 0.0025', pos=f'0 {s*0.0115:.4f} 0', material='crema', quat='0.7071 0.7071 0 0')}
                {G(type='cylinder', size='0.017 0.0012', pos=f'0 {s*0.0142:.4f} 0', material='griglia', quat='0.7071 0.7071 0 0')}
              </body>'''


# geometria della faccia (rispetto al centro della testa)
HA, HB, HC = 0.064, HEAD_W / 2, HEAD_H / 2          # semiassi guscio
VIS_C, VIS = (0.030, 0, 0.012), (0.044, 0.062, 0.030)   # visiera
EYE_Y, EYE_Z = 0.029, 0.012


def eye_x(y):
    import math
    return VIS_C[0] + VIS[0] * math.sqrt(max(0.0, 1 - (y / VIS[1]) ** 2)) + 0.0004


def testa():
    import math
    ex = eye_x(EYE_Y)
    yaw = math.atan2((EYE_Y / VIS[1] ** 2), ((ex - VIS_C[0]) / VIS[0] ** 2))
    return f'''
        <body name="collo_yaw" pos="0 0 {NECK_Z:.4f}">
          {J("collo_imbardata", "0 0 1", LIM["neck_yaw"], "STS3215")}
          {I((0, 0, 0), M['neck_yaw'])}
          {G(type='cylinder', size='0.020 0.008', material='alluminio')}
          <body name="collo_pitch">
            {J("collo_beccheggio", "0 1 0", LIM["neck_pitch"], "STS3215")}
            {J("collo_rollio", "1 0 0", LIM["neck_roll"], "STS3215")}
            {I((0, 0, 0.01), M['neck_pitch'])}
            {G(type='box', size='0.013 0.018 0.012', pos='0 0 0.012', material='scuro')}
            <body name="testa" pos="0 0 {HEAD_C:.4f}">
              {I((0, 0, 0), M['head'], r=0.06)}
              <site name="camera" pos="{VIS_C[0]+VIS[0]:.4f} 0 {EYE_Z:.4f}" size="0.003"/>
              {G(type='ellipsoid', size=f'{HA} {HB:.4f} {HC:.4f}', material='caramello')}
              {G(type='ellipsoid', size=f'0.050 {HB*0.84:.4f} {HC*0.86:.4f}', pos=f'0.022 0 -0.006', material='crema')}
              {G(type='ellipsoid', size=f'{VIS[0]} {VIS[1]} {VIS[2]}', pos=f(VIS_C), material='visiera')}
              {G(type='ellipsoid', size='0.030 0.044 0.026', pos='0.046 0 -0.036', material='crema')}
              {G(type='ellipsoid', size='0.0022 0.0065 0.0017', pos='0.0757 0 -0.031', material='scuro')}
              {G(type='cylinder', size='0.0068 0.0028', pos=f'{eye_x(0)+0.002:.4f} 0 {EYE_Z}', material='alluminio', quat='0.7071 0 0.7071 0')}
              {G(type='cylinder', size='0.0046 0.0032', pos=f'{eye_x(0)+0.0026:.4f} 0 {EYE_Z}', material='lente', quat='0.7071 0 0.7071 0')}
              {G(name='occhio_sx', type='ellipsoid', size='0.0022 0.0095 0.0155', pos=f'{ex:.4f} {EYE_Y} {EYE_Z}', euler=f'0 0 {yaw:.4f}', material='occhi')}
              {G(name='occhio_dx', type='ellipsoid', size='0.0022 0.0095 0.0155', pos=f'{ex:.4f} {-EYE_Y} {EYE_Z}', euler=f'0 0 {-yaw:.4f}', material='occhi')}
              {G(type='cylinder', size='0.0028 0.010', pos=f'-0.010 0 {HC+0.006:.4f}', material='scuro')}
              {G(name='led_antenna', type='sphere', size='0.0062', pos=f'-0.010 0 {HC+0.019:.4f}', material='led_antenna')}
              {orecchio("sx", 1)}
              {orecchio("dx", -1)}
            </body>
          </body>
        </body>'''


def busto():
    barre = "".join(
        G(type="capsule", fromto=f"{x} {y} 0.022 {x} {y} {TORSO_H-0.022:.4f}", size="0.0034", material="alluminio")
        for x in (0.030, -0.030) for y in (0.047, -0.047))
    return f'''
      <body name="busto" pos="0 0 {TORSO_OFF}">
        {J("vita_beccheggio", "0 1 0", LIM["waist"], "STS3215", molla=MOLLA_VITA)}
        <inertial pos="-0.004 0 {TORSO_H/2-0.01:.4f}" mass="{M['torso_frame']+M['battery']:.3f}" diaginertia="8e-4 7e-4 5e-4"/>
        {RB((0, 0, TORSO_H/2), (0.032, 0.046, TORSO_H/2-0.004), 'scuro')}
        {RB((0.012, 0, TORSO_H/2-0.004), (0.026, 0.041, TORSO_H/2-0.012), 'crema', e=0.3)}
        {RB((-0.016, 0, TORSO_H/2), (0.022, 0.043, TORSO_H/2-0.010), 'caramello', e=0.3)}
        {barre}
        {G(type='cylinder', size='0.0115 0.0015', pos=f'0.0385 0.010 {TORSO_H*0.66:.4f}', material='giallo', quat='0.7071 0 0.7071 0')}
        {G(type='cylinder', size='0.0080 0.0045', pos=f'0.0415 0.010 {TORSO_H*0.66:.4f}', material='rosso', quat='0.7071 0 0.7071 0')}
        {G(type='box', size='0.004 0.012 0.007', pos='0.039 -0.022 0.030', material='scuro')}
        {RB((0, 0, TORSO_H-0.004), (0.026, 0.040, 0.008), 'scuro')}
        <site name="imu_busto" pos="0 0 0.04" size="0.003"/>
        {coda()}
        {braccio("sx", 1)}
        {braccio("dx", -1)}
        {testa()}
      </body>'''


def mjcf():
    GIUNTI.clear()
    _meshes.clear()
    legs = gamba("sx", 1) + gamba("dx", -1)
    torso = busto()
    world = f'''
  <worldbody>
    <light name="sole" pos="0.6 -0.5 1.6" dir="-0.4 0.35 -1" directional="true" castshadow="true" diffuse="0.72 0.70 0.67" specular="0.25 0.25 0.25"/>
    <light name="riempimento" pos="-1 1 1.5" dir="0.5 -0.5 -0.7" directional="true" castshadow="false" diffuse="0.22 0.24 0.27" specular="0 0 0"/>
    <geom name="pavimento" type="plane" size="8 8 0.05" material="pavimento"/>
    <body name="bacino" pos="0 0 {PELVIS_Z:.4f}">
      <freejoint name="radice"/>
      {I((0, 0, 0), M['pelvis'])}
      <site name="imu" pos="0 0 0" size="0.004"/>
      {RB((0, 0, -0.004), (0.028, HIP_Y+0.014, 0.017), 'scuro')}
      {RB((0.006, 0, 0.002), (0.024, 0.036, 0.012), 'caramello', e=0.3)}
      {legs}
      {torso}
    </body>
    <body name="oggetto" mocap="true" pos="0 0 -1">
      {G(type='cylinder', size='0.012 0.0018', material='alluminio')}
      {G(type='box', size='0.016 0.0055 0.0016', pos='0.024 0 0', material='alluminio')}
      {G(type='box', size='0.012 0.008 0.0035', pos='-0.017 0 0.0015', material='rosso')}
    </body>
    <body name="cesta" mocap="true" pos="0 0 -1">
      {G(type='box', size='0.075 0.075 0.004', pos='0 0 0.004', material='vimini')}
      {G(type='box', size='0.075 0.004 0.04', pos='0 0.073 0.04', material='vimini')}
      {G(type='box', size='0.075 0.004 0.04', pos='0 -0.073 0.04', material='vimini')}
      {G(type='box', size='0.004 0.075 0.04', pos='0.073 0 0.04', material='vimini')}
      {G(type='box', size='0.004 0.075 0.04', pos='-0.073 0 0.04', material='vimini')}
    </body>
    <body name="base_ricarica" mocap="true" pos="0 0 -1">
      {G(type='cylinder', size='0.12 0.008', pos='0 0 0.008', material='crema')}
      {G(type='cylinder', size='0.10 0.0015', pos='0 0 0.0165', material='scuro')}
      {G(name='led_base', type='box', size='0.004 0.05 0.003', pos='0.105 0 0.012', material='led_base')}
    </body>
    <body name="fornello" mocap="true" pos="0 0 -1">
      {G(type='box', size='0.25 0.3 0.42', pos='0 0 0.42', material='mobile')}
      {G(type='box', size='0.2 0.22 0.004', pos='0 0 0.844', material='scuro')}
      {G(type='cylinder', size='0.016 0.012', pos='0.252 0.12 0.74', quat='0.7071 0 0.7071 0', material='alluminio')}
      {G(type='cylinder', size='0.016 0.012', pos='0.252 -0.12 0.74', quat='0.7071 0 0.7071 0', material='alluminio')}
    </body>
    <body name="porta" mocap="true" pos="0 0 -1">
      {G(type='box', size='0.04 0.75 1.05', pos='0.04 0 1.05', material='mobile')}
      {G(type='box', size='0.02 0.42 1.0', pos='-0.005 0 1.0', material='legno_porta')}
      {G(type='cylinder', size='0.012 0.03', pos='-0.04 -0.33 0.98', quat='0.7071 0 0.7071 0', material='alluminio')}
      {G(type='box', size='0.006 0.04 0.012', pos='-0.034 -0.33 0.62', material='scuro')}
    </body>
    <body name="divano" mocap="true" pos="0 0 -1">
      {G(type='box', size='0.35 0.9 0.2', pos='0 0 0.2', material='tessuto')}
      {G(type='box', size='0.1 0.9 0.25', pos='-0.25 0 0.45', material='tessuto')}
    </body>
  </worldbody>'''
    meshes = "\n".join(
        f'    <mesh name="{n}" builtin="supersphere" params="28 {k[3]} {k[3]}" scale="{k[0]} {k[1]} {k[2]}"/>'
        for k, n in _meshes.items())
    return f'''<mujoco model="scimmietta_v3_animazione">
  <!-- Generato da movimenti/modello.py: non modificare a mano. -->
  <compiler angle="degree" autolimits="true"/>
  <option timestep="0.002"/>
  <default>
    <geom contype="0" conaffinity="0" mass="0"/>
  </default>
  <visual>
    <global offwidth="1920" offheight="1080"/>
    <quality shadowsize="4096" offsamples="8"/>
    <headlight ambient="0.34 0.34 0.36" diffuse="0.22 0.22 0.22" specular="0.05 0.05 0.05"/>
    <map znear="0.01" zfar="30" shadowclip="1.2"/>
  </visual>
  <asset>
    <texture name="cielo" type="skybox" builtin="gradient" rgb1="0.88 0.89 0.91" rgb2="0.60 0.62 0.66" width="256" height="256"/>
    <texture name="legno" type="2d" builtin="checker" rgb1="0.78 0.70 0.60" rgb2="0.75 0.67 0.57" width="512" height="512" mark="edge" markrgb="0.66 0.58 0.48"/>
    <material name="pavimento" texture="legno" texrepeat="3 3" texuniform="true" reflectance="0.05"/>
    <material name="caramello" rgba="{COL['caramello']}" specular="0.25" shininess="0.35"/>
    <material name="crema" rgba="{COL['crema']}" specular="0.25" shininess="0.35"/>
    <material name="scuro" rgba="{COL['scuro']}" specular="0.4" shininess="0.5"/>
    <material name="gomma" rgba="{COL['gomma']}" specular="0.05" shininess="0.1"/>
    <material name="alluminio" rgba="{COL['alluminio']}" specular="0.9" shininess="0.9" reflectance="0.1"/>
    <material name="rosso" rgba="{COL['rosso']}" specular="0.6" shininess="0.8"/>
    <material name="giallo" rgba="{COL['giallo']}" specular="0.5" shininess="0.6"/>
    <material name="visiera" rgba="0.012 0.012 0.016 1" specular="1" shininess="1" reflectance="0.2"/>
    <material name="lente" rgba="0.05 0.08 0.12 1" specular="1" shininess="1"/>
    <material name="griglia" rgba="0.22 0.22 0.23 1" specular="0.3"/>
    <material name="vimini" rgba="0.62 0.45 0.25 1" specular="0.1"/>
    <material name="mobile" rgba="0.93 0.93 0.91 1" specular="0.3"/>
    <material name="tessuto" rgba="0.38 0.45 0.52 1" specular="0.05"/>
    <material name="legno_porta" rgba="0.55 0.38 0.24 1" specular="0.2"/>
    <material name="occhi" rgba="0.35 0.75 1.0 1" emission="0.75"/>
    <material name="led_coda" rgba="1.0 0.85 0.55 1" emission="1"/>
    <material name="led_antenna" rgba="1.0 0.90 0.65 1" emission="1"/>
    <material name="led_base" rgba="0.3 0.9 0.5 1" emission="0.8"/>
{meshes}
  </asset>{world}
</mujoco>
'''


def build(path=None):
    path = Path(path or Path(__file__).with_name("scimmietta_anim.xml"))
    testo = mjcf()
    if not path.exists() or path.read_text() != testo:
        # scrittura atomica: piu' render in parallelo possono chiamare build()
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(testo)
        os.replace(tmp, path)
    return path


if __name__ == "__main__":
    p = build()
    import mujoco
    m = mujoco.MjModel.from_xml_path(str(p))
    print(f"{p.name}: {len(GIUNTI)} giunti motorizzati "
          f"({sum(v == 'STS3215' for v in GIUNTI.values())} STS3215, {sum(v == 'SCS0009' for v in GIUNTI.values())} SCS0009), "
          f"massa {sum(m.body_mass):.3f} kg")
