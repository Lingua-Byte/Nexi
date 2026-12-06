---
name: blender-materiais
description: Materiais no Blender por script — cor, plástico, metal, vidro, cerâmica, madeira e pedra procedurais, luz neon (emissão), cores a partir de hexadecimal. Use quando a pessoa pedir cor, acabamento, textura ou aparência de um objeto 3D.
---

# Materiais

Leia `blender-atelie` primeiro.

```python
m = a.material("Ceramica", cor=a.hex_rgb("#F2EDE4"), rugosidade=0.25)
a.pintar(obj, m)
```

## Receitas (Principled BSDF)

| Aparência | Parâmetros |
|---|---|
| Plástico fosco | `rugosidade=0.6` |
| Plástico brilhante | `rugosidade=0.15` |
| Cerâmica esmaltada | `rugosidade=0.1–0.25` |
| Metal escovado | `metal=1, rugosidade=0.35` |
| Cromo | `metal=1, rugosidade=0.05`, cor quase branca |
| Ouro | `metal=1, rugosidade=0.2, cor=(1.0, 0.77, 0.34)` |
| Vidro | `transmissao=1, rugosidade=0.02, ior=1.45` (use CYCLES) |
| Água | `transmissao=1, rugosidade=0, ior=1.33` |
| Neon / tela acesa | `emissao=(r,g,b), forca_emissao=5–20` |
| Pedra, concreto, couro | `a.textura_ruido(m, escala, cor_a, cor_b, relevo)` |

## Cuidado com cor

- O Blender trabalha em **linear**: `(0.5, 0.5, 0.5)` aparece mais claro que o cinza 50% de um site.
  Para cores de marca use sempre `a.hex_rgb("#RRGGBB")`.
- Nada no mundo real é 100% preto ou branco: use 0,02–0,9.
- Metal precisa de algo para refletir: sem luzes ou céu ele fica preto. Veja `blender-luz-camera`.
- Vidro e transmissão só ficam bons no CYCLES.

Para texturas de imagem (foto de madeira, logo), use `bpy` direto: `ShaderNodeTexImage` com
`bpy.data.images.load(caminho)` ligado em `Base Color`, e confira no render se a imagem não ficou esticada
(objeto sem UV → use `bpy.ops.uv.smart_project()` em modo de edição).
