---
name: blender-exportar
description: Exportar modelos do Blender por script para glTF/GLB (web, three.js, Godot), FBX (Unity, Unreal), OBJ, STL (impressão 3D) e USD/USDZ (Apple, realidade aumentada), conferindo tamanho, escala e contagem de polígonos. Use quando a pessoa quiser levar o modelo para outro programa, site, jogo ou impressora.
---

# Exportar

Leia `blender-atelie` primeiro.

```python
a.exportar("saida/caneca.glb")    # o formato vem da extensão
a.exportar("saida/caneca.fbx")
a.exportar("saida/caneca.stl")
a.exportar("saida/caneca.usdz")
```

## Qual formato

| Destino | Formato | Observação |
|---|---|---|
| Site (three.js, model-viewer), Godot | `.glb` | leva materiais e animação num arquivo só |
| Unity, Unreal | `.fbx` | `apply_unit_scale` já ligado |
| Impressão 3D | `.stl` | só forma; aplique modificadores e confira se é sólido |
| iPhone/AR Quick Look | `.usdz` | |
| Troca genérica | `.obj` | sem animação |

## Antes de exportar

1. Rode `a.inspecionar()` e confira **dimensões** (em metros) e **faces**. Para web, mire < 100 mil faces;
   acima disso use um modificador `DECIMATE` (`ratio=0.5`).
2. Cortadores de booleano escondidos também exportam: apague-os (`bpy.data.objects.remove(obj)`) ou
   use `so_selecionados=True`.
3. Materiais procedurais (ruído, etc.) **não viajam** para glTF/FBX: só cor, metal, rugosidade e
   texturas de imagem. Avise a pessoa.
4. Impressão 3D: espessura mínima ~1–2 mm, malha fechada; em milímetros o fatiador espera a peça
   em mm — confirme a escala com a pessoa.

Depois de exportar, diga o caminho, o tamanho do arquivo (`ls -lh`) e o que não foi junto.
