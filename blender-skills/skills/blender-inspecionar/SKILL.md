---
name: blender-inspecionar
description: Entender um arquivo .blend existente sem abrir a janela — lista objetos, tamanhos, materiais, modificadores, luzes, câmera, animação e configurações de render, e faz uma imagem de prévia. Use quando a pessoa entregar um .blend, pedir para mudar algo num projeto existente ou perguntar o que tem na cena.
---

# Inspecionar um .blend

Leia `blender-atelie` primeiro.

1. Crie `inspecionar.py`:
   ```python
   import atelie as a
   a.inspecionar("render/cena.json")
   a.rascunho("render/previa.png")
   ```
2. Rode com o arquivo: `bash <rodador> inspecionar.py projeto.blend`.
3. Leia o JSON e **olhe a prévia**. Resuma para a pessoa em linguagem simples:
   o que há na cena, tamanhos, o que está escondido, se tem animação, que motor de render usa.

## Mudar um projeto existente

- Faça um script que abre, muda e **salva com outro nome** (`a.salvar("projeto_v2.blend")`).
  Não sobrescreva o original sem a pessoa pedir.
- Ache objetos pelo nome: `bpy.data.objects["Cadeira"]`. Nome não existe? Volte ao JSON.
- Rode `inspecionar` de novo depois da mudança e compare.
- Add-ons do projeto não carregam (o rodador usa `--factory-startup`); se algo depender de add-on, avise.
