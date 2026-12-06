---
name: blender-luz-camera
description: Luz e câmera no Blender por script — iluminação de três pontos, sol, céu/ambiente, fundo de estúdio sem horizonte, câmera que enquadra tudo sozinha, lente e ângulo. Use quando o render estiver escuro, sem graça, cortado ou mal enquadrado, ou quando montar qualquer cena para render.
---

# Luz e câmera

Leia `blender-atelie` primeiro.

## Montagem padrão de estúdio (comece por aqui)

```python
a.chao_infinito(cor=(0.85, 0.85, 0.83))   # fundo que vira curva: sem linha do horizonte
a.luz_tres_pontos(alvo=(0, 0, 0.05), distancia=1.5)   # força automática: 15 × 1,5² ≈ 34 W
a.ceu((0.02, 0.02, 0.025), forca=0.5)
a.enquadrar(direcao=(1, -1.3, 0.7), lente=85, objs=[produto])
```

**Passe `objs` sempre que houver chão, fundo ou mar**: sem isso o enquadramento tenta caber o fundo inteiro
e o objeto vira um pontinho. O mesmo vale para `a.girar_360(objs=[...])`.

## Força da luz depende do tamanho da cena

A energia da luz de área cai com a distância ao quadrado. Regra de partida (é o que `luz_tres_pontos`
usa quando não recebe `forca`): `forca ≈ 15 × distancia²` (produto pequeno a 1,5 m → ~34 W; sala a 5 m → ~375 W; medido no Blender 4.2).
Olhe o rascunho: escuro → dobre; estourado (branco sem detalhe) → divida por dois.

## Câmera

- `a.enquadrar(direcao, lente)` calcula a distância para caber tudo. `direcao=(1,-1,0.6)` = três-quartos
  de cima; `(0,-1,0)` = de frente; `(0,0,1)` = de cima (tipo foto de mesa).
- Lente: 24–35 mm cenário amplo; 50 mm natural; 85–135 mm produto (menos distorção).
- Câmera manual: `a.camera(local=(x,y,z), alvo=(x,y,z), lente=50)`.

## Humor da luz

| Humor | Como |
|---|---|
| Produto limpo | três pontos + chão infinito claro |
| Dramático | só a `Principal` forte e lateral, céu quase preto |
| Pôr do sol | `a.luz("SUN", forca=3, cor=(1, .55, .3))` baixo no horizonte + céu laranja fraco |
| Noite neon | céu azul-escuro fraco + objetos com emissão |

Sempre confira o rascunho: sombras duras demais → aumente `tamanho` da luz de área.
