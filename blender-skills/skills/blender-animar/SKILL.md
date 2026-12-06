---
name: blender-animar
description: Animação no Blender por script — quadros-chave de posição, rotação e escala, giro 360° de vitrine, movimento constante ou suave, quadros PNG e vídeo MP4. Use quando a pessoa pedir animação, vídeo, turntable, objeto girando, quicando ou se movendo.
---

# Animar

Leia `blender-atelie` primeiro.

```python
a.quadros(1, 96, fps=24)                       # 4 segundos
a.chave(bola, "location", 1,  (0, 0, 1))
a.chave(bola, "location", 24, (0, 0, 0.1))
a.chave(bola, "rotation_euler", 1, (0, 0, 0))  # rotação em graus
a.linear()   # as próximas chaves terão velocidade constante
a.suave()    # volta ao padrão (acelera e freia)
a.girar_360(120)                               # vitrine: câmera dá a volta em 5 s
```

## Conferir antes de renderizar tudo

Renderizar 120 quadros demora. Antes:
1. Renderize 3 quadros soltos (início, meio, fim): `bpy.context.scene.frame_set(n)` e `a.rascunho(f"render/q{n}.png")`.
2. Olhe os três com Read. O movimento está onde deveria?
3. Só então: `a.render_animacao("render/quadros")` (PNGs) ou `a.render_animacao("render/video", video=True)` (MP4).

Prefira PNGs numerados: se travar no quadro 80, não se perde o resto. Para juntar em vídeo depois:
`ffmpeg -framerate 24 -i render/quadros/q_%04d.png -pix_fmt yuv420p video.mp4` (se o ffmpeg existir).

## Movimento que parece vivo

- Quicar: desça rápido (linear), suba devagar (suave); achate a bola (escala z 0,8) no quadro do contato.
- Nada para de repente: deixe 4–6 quadros de “assentamento” no fim.
- Giro de vitrine deve ser **linear**, senão ele freia a cada volta (o `girar_360` já faz isso).
