"""Receita: foto de produto em estúdio — uma caneca de cerâmica.
Rodar: bash scripts/blender.sh exemplos/caneca.py   (gera render/caneca_rascunho.png e render/caneca.png)"""
import atelie as a

# ——— ajuste aqui ———
COR = a.hex_rgb("#FF5A36")      # cor da caneca
FUNDO = a.hex_rgb("#F2EDE4")    # creme
RAIO, ALTURA, PAREDE = 0.045, 0.10, 0.004
FINAL = False                   # True = render final em alta

a.limpar()

corpo = a.cilindro("Caneca", (0, 0, ALTURA / 2), raio=RAIO, altura=ALTURA)
miolo = a.cilindro("Miolo", (0, 0, ALTURA / 2 + 0.008), raio=RAIO - PAREDE, altura=ALTURA)
a.booleano(corpo, miolo, "DIFFERENCE")
a.modificador(corpo, "BEVEL", width=0.0015, segments=3)

alca = a.toro("Alca", (RAIO + 0.012, 0, ALTURA * 0.52), rot=(90, 0, 0), raio=0.024, espessura=0.006)
caneca = a.juntar([corpo, alca], nome="Caneca")
a.suavizar(caneca, angulo=40)
a.pintar(caneca, a.material("Ceramica", COR, rugosidade=0.18))

a.chao_infinito(FUNDO, tamanho=3)
a.luz_tres_pontos(alvo=(0, 0, ALTURA / 2), distancia=0.8)
a.ceu((0.6, 0.6, 0.62), forca=0.3)
a.enquadrar(direcao=(0.9, -1.4, 0.55), lente=85, folga=1.4, objs=[caneca])  # sem objs, o fundo de 3 m entraria na conta

if FINAL:
    a.render("render/caneca.png", resolucao=(1600, 1600), amostras=128)
else:
    a.rascunho("render/caneca_rascunho.png")
a.salvar("render/caneca.blend")
