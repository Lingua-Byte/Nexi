---
name: blender-modelar
description: Modelar no Blender por script — formas básicas, modificadores (chanfro, subdivisão, espessura, repetição), booleanos para furar ou juntar, texto 3D, agrupar peças. Use quando a pessoa pedir para criar um objeto, móvel, peça, cenário ou forma em 3D.
---

# Modelar

Leia a skill `blender-atelie` primeiro (como rodar e o ciclo de conferir o render).

## Pense antes em peças simples

Decomponha o objeto em formas básicas com medidas reais (metros). Ex.: **caneca** = cilindro (corpo,
r 0,045, h 0,1) − cilindro menor (miolo) + toro (alça, girado 90°). Escreva as medidas como variáveis no
topo do script — assim dá para ajustar depois.

## Funções do `atelie`

```python
a.cubo(nome, local, escala, rot, tamanho)      # rot em graus
a.esfera(nome, local, raio=..., segmentos=64)
a.cilindro(nome, local, raio=..., altura=..., lados=64)
a.toro(nome, local, rot, raio=..., espessura=...)
a.plano(nome, local, tamanho=...)
a.texto("RAIZ", tamanho=1, espessura=0.1)       # texto 3D, em pé por padrão
a.modificador(obj, "BEVEL", width=0.01, segments=3)   # quinas arredondadas (realismo!)
a.modificador(obj, "SUBSURF", levels=2, render_levels=2)  # superfície lisa
a.modificador(obj, "SOLIDIFY", thickness=0.004)       # dá espessura a superfícies
a.modificador(obj, "ARRAY", count=6, relative_offset_displace=(1.1, 0, 0))
a.booleano(corpo, miolo, "DIFFERENCE")          # furar; UNION junta; INTERSECT cruza
a.suavizar(obj, angulo=30)                      # sombreamento suave mantendo quinas
a.juntar([obj1, obj2], nome="Cadeira")
a.pai(filho, mae)                               # mover a mãe move o filho
```

Qualquer coisa fora disso: use `bpy` direto (ex.: `bmesh` para editar vértices). O `atelie` não esconde o Blender.

## Dicas que evitam erro

- Quinas perfeitas parecem falsas: um `BEVEL` pequeno (1–2% do tamanho) muda tudo no render.
- Booleano falha com malhas abertas ou faces sobrepostas exatamente: o cortador deve **passar** do objeto
  (ex.: miolo um pouco mais alto que o corpo, deslocado para cima).
- Escala não aplicada distorce chanfros e espessuras. Prefira passar o tamanho real na criação
  (`raio`, `altura`, `tamanho`) a escalar depois.
- Repetições regulares (degraus, cerca, teclas): `ARRAY` em vez de laço `for` com cópias.
- Depois de modelar, faça `a.enquadrar()` + `a.rascunho()` e **olhe** a imagem.
