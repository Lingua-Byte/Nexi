---
name: blender-receitas
description: Cenas prontas para adaptar no Blender — foto de produto em estúdio, logo ou palavra em 3D, cenário low-poly, peça para impressão 3D e vitrine girando. Use quando a pessoa pedir um resultado completo ("faz um render do meu produto", "logo 3D", "uma ilha low-poly") e quiser algo bonito rápido.
---

# Receitas

Leia `blender-atelie` primeiro. Cada receita tem um exemplo completo em `${CLAUDE_PLUGIN_ROOT}/exemplos/`.
Copie o exemplo para a pasta do projeto, adapte as variáveis do topo e siga o ciclo (rascunho → olhar → corrigir).

| Receita | Exemplo | O que muda |
|---|---|---|
| Produto em estúdio | `exemplos/caneca.py` | forma, cor da marca, ângulo |
| Logo / palavra 3D | `exemplos/logo3d.py` | texto, cores, fundo transparente |
| Cenário low-poly | `exemplos/ilha_lowpoly.py` | semente, cores, quantidade de árvores |
| Vitrine girando | junte qualquer cena + `a.girar_360()` | duração |
| Impressão 3D | qualquer forma + `a.exportar("x.stl")` | espessura, escala em mm |

## Quando a pessoa tem uma referência

Se ela mandar uma imagem de referência, olhe a imagem e descreva o que vai reproduzir (formas, cores,
luz, ângulo) **antes** de modelar. Depois compare o seu rascunho com a referência e diga o que ainda difere.

## Cores a partir de uma marca

Use os hexadecimais do site/identidade da pessoa com `a.hex_rgb`. Uma cor forte no objeto, fundo neutro
(cinza-claro ou creme) e luz quente funcionam para quase tudo.
