# Ateliê — o Claude Code no Blender

Minha versão da ideia do vídeo *“Claude Code Can Now Drive Blender with 94 Free Skills”*.
Em vez de 94 skills soltas, **9 skills que fecham o ciclo**: o Claude escreve o script da cena,
roda o Blender sem janela, **olha o render que ele mesmo gerou** e corrige até ficar bom.
Tudo em português, sem servidor, sem chave, sem add-on: só o Blender e um script.

```
pedido → script da cena → Blender (sem janela) → rascunho.png → o Claude olha → corrige → render final + .blend
```

## O que tem aqui

| Pasta | O quê |
|---|---|
| `skills/` | 9 skills: `blender-atelie` (base), `modelar`, `materiais`, `luz-camera`, `render`, `animar`, `exportar`, `inspecionar`, `receitas` |
| `scripts/blender.sh` | roda um script dentro do Blender sem janela; acha o Blender sozinho (Linux, macOS, Windows/Git Bash) |
| `scripts/atelie.py` | ~40 funções curtas em português: `cubo`, `booleano`, `material`, `luz_tres_pontos`, `enquadrar`, `rascunho`, `girar_360`, `exportar`, `inspecionar`… |
| `exemplos/` | cenas completas: caneca de produto, logo 3D com fundo transparente, ilha low-poly |
| `ROTEIRO.md` | roteiro de um vídeo curto (Shorts/Reels) apresentando o pacote |

## Instalar

Precisa do **Blender 4.2 LTS ou mais novo** ([blender.org](https://www.blender.org/download/)) e do Claude Code.

**Como plugin** (recomendado — as skills acham os scripts sozinhas):

```bash
claude --plugin-dir /caminho/para/blender-skills
```

**Ou copiando as skills** para usar em qualquer projeto:

```bash
cp -r blender-skills/skills/* ~/.claude/skills/
# deixe a pasta blender-skills/ no lugar: as skills usam scripts/blender.sh e scripts/atelie.py
```

Se o Blender não estiver no PATH: `export BLENDER=/caminho/do/blender`.

## Experimentar

```bash
bash scripts/blender.sh exemplos/caneca.py      # → render/caneca_rascunho.png + render/caneca.blend
```

Ou peça ao Claude Code, em português mesmo:

- “Faz um render de produto de uma garrafa térmica verde, fundo creme.”
- “Escreve ‘RAIZ’ em 3D azul com fundo transparente, 1600×900.”
- “Abre `projeto.blend` e me diz o que tem na cena.”
- “Faz a câmera girar em volta da caneca, 5 segundos, e exporta um .glb para o site.”

## Diferenças em relação ao pacote do vídeo

- **Fecha o ciclo visual**: toda skill termina em “renderize um rascunho e olhe a imagem”. O Claude não
  declara que ficou bom sem ver.
- **Sem servidor MCP obrigatório**: roda o Blender em modo `--background`. Se você tiver um MCP do Blender
  conectado (para ver ao vivo na janela), o mesmo código funciona.
- **Reproduzível**: cada cena é um script; refazer é rodar de novo. `--factory-startup` garante o mesmo
  resultado em qualquer máquina.
- **Medidas reais e cor de verdade**: metros, e `hex_rgb()` converte a cor da sua marca para o espaço
  linear do Blender (o erro mais comum de cor).

## Estado (honesto)

Testado no **Blender 4.2.9 LTS**: a cena da caneca e o jogo `jogos/broto/` (personagem com esqueleto e
5 animações, ilha com ~600 peças, exportação glTF) foram feitos com estas funções. Os testes acharam e corrigiram
dois problemas: a luz automática forte demais (agora 15 × distância²) e o enquadramento que deixava o objeto
pequeno (agora mede onde os cantos caem na imagem). Ainda não testado em Blender 5.x.

Licença: MIT.
