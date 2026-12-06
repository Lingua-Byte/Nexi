---
name: blender-render
description: Renderizar no Blender por script e conferir o resultado — rascunho rápido, render final, fundo transparente (PNG para sites e apresentações), escolha entre Cycles, EEVEE e Workbench, e a lista do que olhar na imagem. Use para gerar qualquer imagem de uma cena 3D.
---

# Render

Leia `blender-atelie` primeiro.

```python
a.rascunho("render/rascunho.png")                      # 640×360, 12 amostras — para conferir
a.render("render/final.png", resolucao=(1920, 1080), amostras=128)
a.render("render/logo.png", resolucao=(2000, 2000), transparente=True)   # PNG com fundo transparente
a.render("render/rapido.png", motor="WORKBENCH")       # cinza instantâneo, só forma
```

## Motor

- **CYCLES (padrão)**: realista, roda em CPU em qualquer máquina. 64–128 amostras com redução de ruído bastam.
  `gpu=True` só se a pessoa disser que tem placa compatível.
- **EEVEE**: rápido, mas sem janela precisa de OpenGL/GPU; em servidor costuma falhar → volte para CYCLES.
- **WORKBENCH**: para conferir forma e enquadramento em segundos.

## Depois de renderizar: olhe a imagem (ferramenta Read)

Confira, nesta ordem:
1. **Enquadramento** — tudo aparece? sobra demais? objeto no centro ou na regra dos terços?
2. **Exposição** — escuro/estourado? (ajuste luzes, não a exposição da câmera)
3. **Contato** — o objeto encosta no chão? sombra embaixo dele? (flutuar é o erro mais comum)
4. **Escala** — os tamanhos fazem sentido entre si?
5. **Material** — as cores batem com o pedido? metal refletindo algo? vidro transparente?
6. **Ruído** — granulado → mais amostras.

Escreva para a pessoa o que você viu e o que mudou. Mostre o PNG final (envie o arquivo se a ferramenta existir).

## Tempo

Render final em CPU pode levar minutos. Use timeout longo no comando e faça só depois do rascunho aprovado.
