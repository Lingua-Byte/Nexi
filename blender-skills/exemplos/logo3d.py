"""Receita: palavra/logo em 3D com fundo transparente (para site, vídeo ou apresentação).
Rodar: bash scripts/blender.sh exemplos/logo3d.py"""
import atelie as a

PALAVRA = "RAIZ"
COR = a.hex_rgb("#2B59FF")

a.limpar()
t = a.texto(PALAVRA, tamanho=1, espessura=0.18, rot=(90, 0, 0))
t.data.bevel_depth = 0.02          # quina arredondada nas letras
t.data.bevel_resolution = 3
t.data.materials.append(a.material("Letra", COR, rugosidade=0.3))
# sombra no chão invisível: o PNG fica transparente, mas as letras "assentam"
chao = a.plano("ChaoSombra", (0, 0, 0), tamanho=20)
chao.is_shadow_catcher = True

a.luz_tres_pontos(alvo=(0, 0, 0.35), distancia=4)
a.ceu((1, 1, 1), forca=0.4)
a.enquadrar(direcao=(0.35, -1, 0.25), lente=70, folga=1.1, objs=[t])
a.render("render/logo3d.png", resolucao=(1600, 900), amostras=64, transparente=True)
a.salvar("render/logo3d.blend")
