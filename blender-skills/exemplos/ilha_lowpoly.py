"""Receita: cenário low-poly — uma ilhinha com árvores, pedras e água.
Rodar: bash scripts/blender.sh exemplos/ilha_lowpoly.py"""
import random
import atelie as a

SEMENTE = 7          # mude para outra ilha
ARVORES = 9
random.seed(SEMENTE)

a.limpar()
grama = a.material("Grama", a.hex_rgb("#7BC96F"), rugosidade=0.9)
terra = a.material("Terra", a.hex_rgb("#8A5A3B"), rugosidade=0.9)
folha = a.material("Folha", a.hex_rgb("#2F8F4E"), rugosidade=0.8)
tronco = a.material("Tronco", a.hex_rgb("#5B3A29"), rugosidade=0.9)
pedra = a.material("Pedra", a.hex_rgb("#9AA0A6"), rugosidade=0.7)
agua = a.material("Agua", a.hex_rgb("#3FA7D6"), rugosidade=0.1, transmissao=0.6, ior=1.33)

# ilha: cilindro facetado (poucos lados = visual low-poly) + base de terra
topo = a.cilindro("Ilha", (0, 0, 0.15), raio=2, altura=0.3, lados=12)
a.pintar(topo, grama)
base = a.cilindro("Base", (0, 0, -0.45), raio=1.6, altura=0.9, lados=12)
base.scale = (1, 1, 1)
a.pintar(base, terra)

for i in range(ARVORES):
    x, y = random.uniform(-1.4, 1.4), random.uniform(-1.4, 1.4)
    if x * x + y * y > 1.6 ** 2:
        continue
    h = random.uniform(0.5, 0.9)
    tr = a.cilindro(f"Tronco{i}", (x, y, 0.3 + h * 0.25), raio=0.05, altura=h * 0.5, lados=6)
    a.pintar(tr, tronco)
    copa = a.esfera(f"Copa{i}", (x, y, 0.3 + h * 0.65), raio=h * 0.35, segmentos=6)
    a.pintar(copa, folha)

for i in range(5):
    x, y = random.uniform(-1.6, 1.6), random.uniform(-1.6, 1.6)
    if x * x + y * y > 1.8 ** 2:
        continue
    p = a.esfera(f"Pedra{i}", (x, y, 0.3), raio=random.uniform(0.08, 0.18), segmentos=5)
    p.scale = (1, 1, 0.6)
    a.pintar(p, pedra)

mar = a.plano("Mar", (0, 0, 0.05), tamanho=12)
a.pintar(mar, agua)

a.luz("SUN", local=(5, -3, 6), forca=3.5, cor=(1, .93, .82))
a.ceu(a.hex_rgb("#BFE3F5"), forca=0.8)
a.enquadrar(direcao=(1, -1.2, 0.9), lente=40, folga=1.05, objs=[topo, base])
a.rascunho("render/ilha_rascunho.png")
a.salvar("render/ilha.blend")
