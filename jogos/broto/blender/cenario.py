"""Cenário do jogo do Broto: uma ilha flutuante com árvores, pedras, flores, cogumelos e tocos.
Exporta cenario.glb com:
  - objetos "Obst_*": obstáculos (o jogo lê o raio em `raio`, propriedade extra do glTF)
  - "Toco_*": plataformas onde dá para subir (o jogo lê `raio` e `altura`)
  - vazios "Semente_*": onde nascem as sementes a coletar
  - "Semente": o modelo da semente (o jogo copia para cada ponto)

Rodar: bash blender-skills/scripts/blender.sh jogos/broto/blender/cenario.py
"""
import math
import os
import random

import bpy
from mathutils import Vector

import atelie as a

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(AQUI, "..", "web")
RENDER = os.path.join(AQUI, "..", "render")
RAIO_ILHA = 14
random.seed(11)

a.limpar()
mat = lambda n, h, r=0.7, **k: a.material(n, a.hex_rgb(h), rugosidade=r, **k)
M = {
    "grama": mat("Grama", "#7CCB5B", 0.9),
    "grama2": mat("GramaEscura", "#5DB04A", 0.9),
    "terra": mat("Terra", "#9B6A43", 0.95),
    "terra2": mat("TerraFunda", "#6E4A31", 0.95),
    "tronco": mat("Tronco", "#7A4B2E", 0.9),
    "copa": mat("Copa", "#3FAE5A", 0.8),
    "copa2": mat("CopaClara", "#63C96A", 0.8),
    "copa3": mat("CopaOutono", "#F2A541", 0.8),
    "pedra": mat("Pedra", "#A7ADB4", 0.75),
    "toco": mat("Toco", "#B07A4F", 0.85),
    "anel": mat("AnelToco", "#E6C08F", 0.85),
    "chapeu": mat("Chapeu", "#E8504A", 0.5),
    "pinta": mat("Pinta", "#FFF6E8", 0.5),
    "pe_cog": mat("PeCogumelo", "#F4E9D8", 0.7),
    "semente": mat("Semente", "#FFC83D", 0.3, emissao=a.hex_rgb("#FFB000"), forca_emissao=0.6),
    "broto": mat("BrotoSemente", "#4FC46E", 0.45),
}
for cor in ("#FF7AA8", "#FFFFFF", "#FFD23F", "#9B7BFF", "#FF8C42"):
    M["flor" + cor] = mat("Flor" + cor[1:], cor, 0.6)


def suave(o, m):
    a.pintar(o, M[m])
    a.suavizar(o)
    return o


def extra(o, **kw):
    for k, v in kw.items():
        o[k] = v
    return o


livres = []   # pontos já ocupados (x, y, raio) para não empilhar coisas


def lugar(raio, minimo=2.0, maximo=RAIO_ILHA - 1.2, tentativas=200):
    for _ in range(tentativas):
        ang, d = random.uniform(0, 2 * math.pi), math.sqrt(random.uniform(minimo ** 2, maximo ** 2))
        x, y = d * math.cos(ang), d * math.sin(ang)
        if all((x - px) ** 2 + (y - py) ** 2 > (raio + pr + 0.6) ** 2 for px, py, pr in livres):
            livres.append((x, y, raio))
            return x, y
    return None


# ——— a ilha ———
topo = a.cilindro("Ilha", (0, 0, -0.25), raio=RAIO_ILHA, altura=0.5, lados=96)
a.modificador(topo, "BEVEL", width=0.25, segments=4)
suave(topo, "grama")
borda = a.cilindro("Barranco", (0, 0, -0.9), raio=RAIO_ILHA - 0.15, altura=0.9, lados=96)
suave(borda, "terra")
fundo = bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=RAIO_ILHA - 0.2, radius2=1.5, depth=7, location=(0, 0, -4.8), rotation=(math.pi, 0, 0))
fundo = bpy.context.active_object
fundo.name = "Raiz"
a.modificador(fundo, "DISPLACE", strength=0.6, texture=bpy.data.textures.new("Ruido", "CLOUDS"))
suave(fundo, "terra2")
# manchas de grama mais escura (dão textura ao chão)
for i in range(26):
    p = lugar(0.1, 1.0)
    if not p:
        continue
    livres.pop()
    # círculo plano (sem volume) e cada um numa altura: discos sobrepostos na mesma altura ficam pretos
    bpy.ops.mesh.primitive_circle_add(vertices=24, radius=random.uniform(0.8, 1.8), fill_type="NGON", location=(p[0], p[1], 0.004 + i * 0.0004))
    m = bpy.context.active_object
    m.name = f"Mancha{i}"
    m.scale.y = random.uniform(0.6, 1)
    m.rotation_euler.z = random.uniform(0, 3)
    a.pintar(m, M["grama2"])   # disco fino: sombreamento reto (o suave fica preto)

# ——— árvores ———
for i in range(9):
    p = lugar(0.9, 3.5)
    if not p:
        continue
    x, y = p
    h = random.uniform(1.8, 2.6)
    tr = a.cilindro(f"Obst_Arvore{i}", (x, y, h / 2), raio=0.22, altura=h, lados=16)
    suave(tr, "tronco")
    extra(tr, raio=0.45, copa=h + 0.5)   # copa: altura do centro da copa (a câmera desvia dela)
    tom = random.choice(["copa", "copa", "copa2", "copa3"])
    for j, (dx, dy, dz, r) in enumerate([(0, 0, h + 0.5, 1.05), (0.55, 0.2, h + 0.15, 0.75), (-0.5, -0.25, h + 0.25, 0.8), (0.1, -0.5, h + 0.9, 0.6)]):
        c = a.esfera(f"Copa{i}_{j}", (x + dx, y + dy, dz), raio=r, segmentos=24)
        suave(c, tom)

# ——— pedras ———
for i in range(10):
    r = random.uniform(0.35, 0.9)
    p = lugar(r, 2.5)
    if not p:
        continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(p[0], p[1], r * 0.35))
    o = bpy.context.active_object
    o.name = f"Obst_Pedra{i}"
    o.scale = (random.uniform(0.9, 1.3), random.uniform(0.8, 1.1), random.uniform(0.55, 0.8))
    o.rotation_euler = (random.uniform(0, .4), random.uniform(0, .4), random.uniform(0, 3))
    a.pintar(o, M["pedra"])   # facetada de propósito
    extra(o, raio=r * 1.05)

# ——— tocos (plataformas para pular) ———
for i, (h, r) in enumerate([(0.45, 0.7), (0.8, 0.6), (1.2, 0.55), (0.6, 0.65), (1.0, 0.6)]):
    p = lugar(r, 3, RAIO_ILHA - 2.5)
    if not p:
        continue
    t = a.cilindro(f"Toco_{i}", (p[0], p[1], h / 2), raio=r, altura=h, lados=24)
    a.modificador(t, "BEVEL", width=0.04, segments=2)
    suave(t, "toco")
    anel = a.cilindro(f"TocoTampa{i}", (p[0], p[1], h + 0.005), raio=r - 0.04, altura=0.01, lados=24)
    a.pintar(anel, M["anel"])
    extra(t, raio=r, altura=h)

# ——— cogumelos ———
for i in range(7):
    p = lugar(0.35, 2)
    if not p:
        continue
    x, y = p
    s = random.uniform(0.7, 1.3)
    pe = a.cilindro(f"Obst_Cogumelo{i}", (x, y, 0.2 * s), raio=0.09 * s, altura=0.4 * s, lados=12)
    suave(pe, "pe_cog")
    extra(pe, raio=0.3 * s)
    ch = a.esfera(f"Chapeu{i}", (x, y, 0.42 * s), raio=0.3 * s, segmentos=20)
    ch.scale.z = 0.6
    suave(ch, "chapeu")
    for k in range(4):
        ang = k * 1.6 + i
        pt = a.esfera(f"Pinta{i}_{k}", (x + 0.2 * s * math.cos(ang), y + 0.2 * s * math.sin(ang), 0.5 * s), raio=0.045 * s, segmentos=8)
        suave(pt, "pinta")

# ——— flores (sem colisão) ———
cores = [k for k in M if k.startswith("flor")]
for i in range(60):
    p = lugar(0.05, 1.2)
    if not p:
        continue
    livres.pop()
    x, y = p
    cor = random.choice(cores)
    haste = a.cilindro(f"Haste{i}", (x, y, 0.09), raio=0.012, altura=0.18, lados=6)
    suave(haste, "broto")
    for k in range(5):
        ang = k * 2 * math.pi / 5
        pet = a.esfera(f"Petala{i}_{k}", (x + 0.05 * math.cos(ang), y + 0.05 * math.sin(ang), 0.19), raio=0.045, segmentos=8)
        pet.scale.z = 0.4
        suave(pet, cor)
    miolo = a.esfera(f"Miolo{i}", (x, y, 0.2), raio=0.03, segmentos=8)
    suave(miolo, "flor#FFD23F" if cor != "flor#FFD23F" else "flor#FF8C42")

# ——— pontos das sementes (alguns no alto: precisa pular ou subir num toco) ———
pontos = []
for i in range(9):
    p = lugar(0.3, 1.5)
    if p:
        livres.pop()
        pontos.append((p[0], p[1], random.choice([0.5, 0.5, 0.6, 1.4])))
for nome, o in [(o.name, o) for o in bpy.data.objects if o.name.startswith("Toco_")]:
    pontos.append((o.location.x, o.location.y, o["altura"] + 0.55))
for i, (x, y, z) in enumerate(pontos):
    e = bpy.data.objects.new(f"Semente_{i}", None)
    bpy.context.collection.objects.link(e)
    e.location = (x, y, z)

# ——— modelo da semente (fica escondido na origem; o jogo copia) ———
sem = a.esfera("Semente", (0, 0, 0), raio=0.16, segmentos=24)
sem.scale = (0.8, 0.8, 1.15)
suave(sem, "semente")
fol = a.esfera("SementeFolha", (0.06, 0, 0.2), raio=0.09, segmentos=12, rot=(0, -35, 0))
fol.scale = (1, 0.4, 0.2)
suave(fol, "broto")
a.pai(fol, sem)
sem.location = (0, 0, -50)

# ——— prévia ———
os.makedirs(RENDER, exist_ok=True)
a.luz("SUN", local=(8, -6, 10), forca=3.2, cor=(1, .95, .85))
a.ceu(a.hex_rgb("#BFE6FF"), forca=0.9)
a.configurar_render("CYCLES", (1280, 720), amostras=24)
a.enquadrar(direcao=(1, -1.1, 0.45), lente=35, folga=1.05, objs=[topo, borda])
a.render(os.path.join(RENDER, "cenario.png"))
a.salvar(os.path.join(RENDER, "cenario.blend"))

# ——— juntar o enfeite num objeto só (centenas de peças viram ~20 desenhos por quadro no celular) ———
jogo = ("Obst_", "Toco_", "Semente")
enfeite = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith(jogo) and o.parent is None]
for o in enfeite:
    for m in list(o.modifiers):
        a.aplicar(o, m)
a.juntar(enfeite, nome="Ilha")

# ——— exportar (sem câmera e luz: o jogo tem as suas) ———
for o in bpy.data.objects:
    o.select_set(o.type in {"MESH", "EMPTY"})
os.makedirs(WEB, exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=os.path.abspath(os.path.join(WEB, "cenario.glb")), export_format="GLB",
    use_selection=True, export_extras=True, export_apply=True, export_yup=True,
)
print("[cenario] exportado; sementes:", len(pontos))
a.glb_para_json(os.path.abspath(os.path.join(WEB, "cenario.glb")))   # para hospedagem que só aceita JSON
