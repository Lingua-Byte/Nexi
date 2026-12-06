---
name: blender-atelie
description: Base para controlar o Blender pelo Claude Code. Use sempre que a pessoa pedir algo em 3D, Blender, cena, modelo, render, animação ou arquivo .blend/.glb/.fbx/.stl — antes das outras skills blender-*. Explica como rodar o Blender sem janela, o módulo `atelie` e o ciclo escrever → rodar → olhar o render → corrigir.
---

# Ateliê — o Claude Code no Blender

Você controla o Blender escrevendo **scripts Python** (API `bpy`) e rodando o Blender **sem janela**.
O módulo `atelie` (em `scripts/atelie.py` deste pacote) tem funções curtas em português para o
que mais se faz: limpar a cena, criar formas, materiais, luzes, câmera, render, animação e exportação.

## Onde estão as coisas

- Rodador: `${CLAUDE_PLUGIN_ROOT}/scripts/blender.sh` (instalado como plugin). Se o pacote foi copiado
  para `.claude/skills/`, o rodador está em `blender-skills/scripts/blender.sh` dentro do repositório.
- Funções: `${CLAUDE_PLUGIN_ROOT}/scripts/atelie.py`. **Leia o arquivo uma vez** antes de começar: as
  docstrings dizem os parâmetros.
- Exemplos completos: `${CLAUDE_PLUGIN_ROOT}/exemplos/`.

## Antes de tudo

1. Confira se o Blender existe: `blender --version` (ou deixe o `blender.sh` procurar).
   Se não achar, peça à pessoa o caminho e use `BLENDER=/caminho/blender`. Não instale nada sem perguntar.
2. Versão mínima: 4.2 LTS. Em versões mais novas a API muda um pouco; o `atelie` já trata as
   diferenças conhecidas (EEVEE Next, Principled BSDF 4.x, exportadores novos).

## O ciclo (o que faz a diferença)

1. **Escreva** um script de cena num arquivo (ex.: `cenas/caneca.py`). Comece com:
   ```python
   import atelie as a
   a.limpar()
   ```
2. **Rode**: `bash <rodador> cenas/caneca.py`. Erro no Python faz o comando falhar com o traceback: leia e corrija.
3. **Rascunho**: termine o script com `a.rascunho("render/rascunho.png")` (640×360, poucas amostras).
4. **Olhe a imagem** com a ferramenta Read. Pergunte-se: o objeto aparece inteiro? está escuro demais,
   estourado, torto, flutuando acima do chão? as cores batem com o pedido?
5. **Corrija e repita** até ficar bom. Só então faça o render final (`a.render(...)` com mais resolução e
   amostras) e salve o `.blend` (`a.salvar(...)`) para a pessoa abrir no Blender.

Nunca diga que ficou bom sem ter olhado o render.

## Regras práticas

- Unidade = metro. Uma caneca tem ~0,1 m; uma cadeira ~0,9 m; uma pessoa ~1,7 m. Objetos apoiados no chão
  têm a base em z = 0 (o centro de um cubo de 1 m fica em z = 0,5).
- Cores do Blender são **lineares**. Para uma cor de site (#FF5A36) use `a.hex_rgb("#FF5A36")`.
- `CYCLES` em CPU funciona em qualquer máquina (padrão). `EEVEE` é mais rápido, mas precisa de placa de vídeo.
- Um script = uma cena reproduzível. Prefira refazer a cena do zero a remendar um `.blend` às cegas.
- Para mexer num `.blend` existente: `bash <rodador> script.py arquivo.blend`, e comece pela skill
  `blender-inspecionar`.

## Modo ao vivo (opcional)

Se houver uma ferramenta MCP do Blender conectada (ex.: `execute_blender_code` do projeto blender-mcp), a
pessoa vê as mudanças na janela aberta. O mesmo código serve: rode `import sys; sys.path.insert(0, "<pasta scripts>")`
e depois `import atelie as a`. Não chame `a.limpar()` no modo ao vivo sem perguntar — apaga a cena aberta.

## Mapa das skills

| Skill | Para quê |
|---|---|
| `blender-modelar` | formas, modificadores, booleanos, texto 3D |
| `blender-materiais` | cor, metal, vidro, emissão, texturas procedurais |
| `blender-luz-camera` | iluminação de estúdio, céu, enquadramento |
| `blender-render` | rascunho, render final, transparência, conferir o resultado |
| `blender-animar` | chaves, giro 360°, vídeo |
| `blender-exportar` | glTF/GLB, FBX, OBJ, STL, USD |
| `blender-inspecionar` | entender um `.blend` que já existe |
| `blender-receitas` | cenas prontas: produto, logo 3D, low-poly, impressão 3D |
