"""Broto — personagem jogável (uma semente com um broto na cabeça).
Modela, monta o esqueleto, anima (Parado, Andar, Correr, Pular, Acenar) e exporta broto.glb.

Rodar: bash blender-skills/scripts/blender.sh jogos/broto/blender/personagem.py
Saída: jogos/broto/web/broto.glb, jogos/broto/render/broto_*.png, jogos/broto/render/broto.blend

Convenções: 1 unidade = 1 metro; o Broto olha para -Y no Blender (vira +Z no glTF/three.js).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

import atelie as a

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(AQUI, "..", "web")
RENDER = os.path.join(AQUI, "..", "render")
PREVIA = "--previa" in sys.argv   # só renderiza as fotos de conferência

# ——— cores (hex do jeito que se escolhe; o atelie converte para linear) ———
C = {
    "casca": a.hex_rgb("#C9824E"),     # semente
    "barriga": a.hex_rgb("#F3D9B1"),
    "folha": a.hex_rgb("#4FC46E"),
    "talo": a.hex_rgb("#3A9A55"),
    "pe": a.hex_rgb("#6B3E26"),
    "olho": a.hex_rgb("#FFFFFF"),
    "pupila": a.hex_rgb("#1B1410"),
    "bochecha": a.hex_rgb("#FF8C7A"),
}

a.limpar()
M = {k: a.material(k.title(), v, rugosidade=0.55) for k, v in C.items()}
M["olho"] = a.material("Olho", C["olho"], rugosidade=0.15)
M["pupila"] = a.material("Pupila", C["pupila"], rugosidade=0.1)
M["folha"] = a.material("Folha", C["folha"], rugosidade=0.45)


def parte(obj, mat, suave=True):
    a.pintar(obj, M[mat])
    if suave:
        a.suavizar(obj)
    return obj


def achatada(nome, local, escala, mat, rot=(0, 0, 0), seg=32):
    o = a.esfera(nome, local, raio=1, segmentos=seg, rot=rot)
    o.scale = escala
    return parte(o, mat)


# ——— modelo ———
corpo = achatada("Corpo", (0, 0, 0.62), (0.34, 0.31, 0.40), "casca", seg=48)
barriga = achatada("Barriga", (0, -0.13, 0.55), (0.25, 0.2, 0.27), "barriga")

olhos, pupilas, brilhos = [], [], []
for lado in (-1, 1):
    x = 0.115 * lado
    olhos.append(achatada(f"Olho{lado}", (x, -0.255, 0.76), (0.075, 0.05, 0.09), "olho"))
    pupilas.append(achatada(f"Pupila{lado}", (x * 0.97, -0.296, 0.75), (0.042, 0.022, 0.055), "pupila"))
    brilhos.append(achatada(f"Brilho{lado}", (x * 0.92 - 0.012, -0.312, 0.775), (0.014, 0.008, 0.016), "olho", seg=12))
    achatada(f"Bochecha{lado}", (0.19 * lado, -0.235, 0.64), (0.05, 0.02, 0.03), "bochecha", seg=16)

bracos, pernas = {}, {}
for lado, s in (("L", 1), ("R", -1)):
    # o braço pende do ombro (0,37; 0,6): o topo da peça fica no ponto de giro
    bracos[lado] = achatada(f"Braco.{lado}", (0.395 * s, -0.02, 0.475), (0.065, 0.065, 0.135), "casca", rot=(0, -12 * s, 0), seg=24)
    perna = a.cilindro(f"Perna.{lado}", (0.13 * s, 0, 0.17), raio=0.055, altura=0.2, lados=24)
    parte(perna, "pe")
    pe = achatada(f"Pe.{lado}", (0.13 * s, -0.04, 0.05), (0.09, 0.13, 0.06), "pe", seg=24)
    pernas[lado] = a.juntar([perna, pe], nome=f"Perna.{lado}")

talo = a.cilindro("Talo", (0, 0, 1.08), raio=0.022, altura=0.2, lados=12)
parte(talo, "talo")
folhas = [
    achatada("Folha.L", (0.11, 0, 1.2), (0.13, 0.05, 0.022), "folha", rot=(0, -28, 0)),
    achatada("Folha.R", (-0.09, 0.01, 1.17), (0.11, 0.045, 0.02), "folha", rot=(0, 32, 10)),
]

# ——— esqueleto ———
arm_dados = bpy.data.armatures.new("BrotoEsqueleto")
arm = bpy.data.objects.new("Broto", arm_dados)
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
ossos = {}


def osso(nome, cabeca, cauda, pai=None):
    b = arm_dados.edit_bones.new(nome)
    b.head, b.tail = Vector(cabeca), Vector(cauda)
    b.roll = 0
    if pai:
        b.parent = ossos[pai]
    ossos[nome] = b
    return b


osso("raiz", (0, 0, 0), (0, 0.25, 0))
osso("corpo", (0, 0, 0.3), (0, 0, 0.95), "raiz")
osso("broto", (0, 0, 0.98), (0, 0, 1.2), "corpo")
for lado, s in (("L", 1), ("R", -1)):
    osso(f"braco.{lado}", (0.37 * s, 0, 0.6), (0.42 * s, 0, 0.36), "corpo")   # ombro na superfície do corpo
    osso(f"perna.{lado}", (0.13 * s, 0, 0.3), (0.13 * s, 0, 0.04), "raiz")
bpy.ops.object.mode_set(mode="OBJECT")

# peças rígidas presas aos ossos (exporta limpo para glTF, sem pesos de pele)
presas = {
    "corpo": [corpo, barriga, *olhos, *pupilas, *brilhos] + [o for o in bpy.data.objects if o.name.startswith("Bochecha")],
    "broto": [talo, *folhas],
    "braco.L": [bracos["L"]], "braco.R": [bracos["R"]],
    "perna.L": [pernas["L"]], "perna.R": [pernas["R"]],
}
bpy.context.view_layer.update()
for nome_osso, objs in presas.items():
    for o in objs:
        mw = o.matrix_world.copy()
        o.parent = arm
        o.parent_type = "BONE"
        o.parent_bone = nome_osso
        bpy.context.view_layer.update()
        o.matrix_world = mw

for pb in arm.pose.bones:
    pb.rotation_mode = "XYZ"

# ——— animações ———
FPS = 24
bpy.context.scene.render.fps = FPS


def pose(quadro, **ossos_valores):
    """ossos_valores: nome_osso=(rot_graus_xyz) ou nome_osso={'r': (...), 'l': (...), 's': (...)}"""
    for nome, v in ossos_valores.items():
        pb = arm.pose.bones[nome.replace("_", ".")]
        if not isinstance(v, dict):
            v = {"r": v}
        if "r" in v:
            pb.rotation_euler = [math.radians(g) for g in v["r"]]
            pb.keyframe_insert("rotation_euler", frame=quadro)
        if "l" in v:
            pb.location = v["l"]
            pb.keyframe_insert("location", frame=quadro)
        if "s" in v:
            pb.scale = v["s"]
            pb.keyframe_insert("scale", frame=quadro)


def acao(nome, quadros, chaves):
    """Cria uma ação, grava as chaves e guarda numa faixa do NLA (o exportador leva todas)."""
    arm.animation_data_create()
    act = bpy.data.actions.new(nome)
    act.use_fake_user = True
    arm.animation_data.action = act
    for pb in arm.pose.bones:        # pose neutra
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    for q, valores in chaves:
        pose(q, **valores)
    act.frame_range = (1, quadros)
    trilha = arm.animation_data.nla_tracks.new()
    trilha.name = nome
    trilha.strips.new(nome, 1, act)
    trilha.mute = True
    arm.animation_data.action = None
    return act


def ciclo(n, f):
    """Gera chaves para um ciclo de n quadros: f(t) com t de 0 a 1 devolve o dicionário de pose."""
    passos = 8
    return [(1 + round(i * n / passos), f(i / passos)) for i in range(passos + 1)]


sen = lambda t, k=1: math.sin(2 * math.pi * t * k)
cos = lambda t, k=1: math.cos(2 * math.pi * t * k)

# Parado: respira, o broto balança
acao("Parado", 49, ciclo(48, lambda t: {
    "corpo": {"r": (0, 0, 0), "s": (1 + 0.015 * sen(t), 1 + 0.015 * sen(t), 1 - 0.02 * sen(t))},
    "broto": (6 * sen(t), 0, 4 * cos(t)),
    "braco_L": (0, 4 * sen(t), 0), "braco_R": (0, -4 * sen(t), 0),
}))

# Andar: passos alternados, sobe e desce duas vezes por ciclo, gingado
acao("Andar", 25, ciclo(24, lambda t: {
    "raiz": {"l": (0, 0, 0)},
    "corpo": {"r": (4, 0, 5 * sen(t)), "l": (0, 0.03 * abs(sen(t)), 0)},
    "perna_L": (32 * sen(t), 0, 0), "perna_R": (-32 * sen(t), 0, 0),
    "braco_L": (-28 * sen(t), 0, 0), "braco_R": (28 * sen(t), 0, 0),
    "broto": (-10 * cos(t, 2), 0, 6 * sen(t)),
}))

# Correr: inclina para a frente, passos maiores, braços abertos
acao("Correr", 17, ciclo(16, lambda t: {
    "corpo": {"r": (14, 0, 7 * sen(t)), "l": (0, 0.06 * abs(sen(t)), 0)},
    "perna_L": (50 * sen(t), 0, 0), "perna_R": (-50 * sen(t), 0, 0),
    "braco_L": (-55 * sen(t), 0, -20), "braco_R": (55 * sen(t), 0, 20),
    "broto": (-22 - 8 * cos(t, 2), 0, 0),
}))

# Pular: agacha, estica no ar, encolhe as pernas, aterrissa
acao("Pular", 21, [
    (1, {"corpo": {"s": (1, 1, 1), "l": (0, 0, 0)}, "perna_L": (0, 0, 0), "perna_R": (0, 0, 0), "braco_L": (0, 0, 0), "braco_R": (0, 0, 0), "broto": (0, 0, 0)}),
    (4, {"corpo": {"s": (1.12, 1.12, 0.82), "l": (0, -0.06, 0)}, "perna_L": (0, 0, 0), "perna_R": (0, 0, 0), "braco_L": (0, 0, -25), "braco_R": (0, 0, 25), "broto": (20, 0, 0)}),
    (8, {"corpo": {"s": (0.92, 0.92, 1.14), "l": (0, 0.04, 0)}, "perna_L": (-20, 0, 0), "perna_R": (-20, 0, 0), "braco_L": (0, 0, -155), "braco_R": (0, 0, 155), "broto": (-25, 0, 0)}),
    (14, {"corpo": {"s": (1, 1, 1), "l": (0, 0.02, 0)}, "perna_L": (-35, 0, 0), "perna_R": (-35, 0, 0), "braco_L": (0, 0, -125), "braco_R": (0, 0, 125), "broto": (10, 0, 0)}),
    (18, {"corpo": {"s": (1.1, 1.1, 0.86), "l": (0, -0.04, 0)}, "perna_L": (0, 0, 0), "perna_R": (0, 0, 0), "braco_L": (0, 0, -30), "braco_R": (0, 0, 30), "broto": (25, 0, 0)}),
    (21, {"corpo": {"s": (1, 1, 1), "l": (0, 0, 0)}, "perna_L": (0, 0, 0), "perna_R": (0, 0, 0), "braco_L": (0, 0, 0), "braco_R": (0, 0, 0), "broto": (0, 0, 0)}),
])

# Acenar: levanta o braço direito e balança
chaves_acenar = [(1, {"braco_R": (0, 0, 0), "corpo": (0, 0, 0), "broto": (0, 0, 0)})]
for i, q in enumerate(range(6, 34, 4)):
    chaves_acenar.append((q, {"braco_R": (0, 0, 165 + (18 if i % 2 else -18)), "corpo": (0, 0, 6), "broto": (0, 0, 8 if i % 2 else -8)}))
chaves_acenar.append((40, {"braco_R": (0, 0, 0), "corpo": (0, 0, 0), "broto": (0, 0, 0)}))
acao("Acenar", 40, chaves_acenar)

# ——— conferência: fotos de poses ———
os.makedirs(RENDER, exist_ok=True)
a.chao_infinito(a.hex_rgb("#EDE6D8"), tamanho=12)
a.luz_tres_pontos(alvo=(0, 0, 0.6), distancia=3, forca=120)
a.ceu((0.75, 0.8, 0.9), forca=0.35)
a.configurar_render("CYCLES", (900, 900), amostras=24)
pecas = [o for o in bpy.data.objects if o.parent == arm]


def foto(nome, acao_nome=None, quadro=1, direcao=(0.55, -1, 0.35)):
    arm.animation_data.action = bpy.data.actions[acao_nome] if acao_nome else None
    if not acao_nome:
        for pb in arm.pose.bones:
            pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.scene.frame_set(quadro)
    bpy.context.view_layer.update()
    a.enquadrar(direcao=direcao, lente=70, folga=1.35, objs=pecas)
    a.render(os.path.join(RENDER, f"broto_{nome}.png"))


foto("frente", direcao=(0.35, -1, 0.25))
foto("andar", "Andar", 7)
foto("correr", "Correr", 5, direcao=(1, -0.4, 0.2))
foto("pular", "Pular", 8)
foto("acenar", "Acenar", 14)
arm.animation_data.action = None
a.salvar(os.path.join(RENDER, "broto.blend"))

if not PREVIA:
    # exporta só o personagem (sem chão nem luzes), com todas as ações
    for o in bpy.data.objects:
        o.select_set(o == arm or o in pecas)
    os.makedirs(WEB, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(os.path.join(WEB, "broto.glb")),
        export_format="GLB", use_selection=True, export_animations=True,
        export_animation_mode="ACTIONS", export_nla_strips=True,
        export_force_sampling=True, export_apply=True, export_yup=True,
    )
    print("[broto] exportado:", os.path.abspath(os.path.join(WEB, "broto.glb")))
    a.glb_para_json(os.path.abspath(os.path.join(WEB, "broto.glb")))   # para hospedagem que só aceita JSON
