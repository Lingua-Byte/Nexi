---
name: raiz-celular
description: Testar o RAIZ como se fosse no celular — abre o app num Android e num iPhone simulados (tema claro e escuro), passa pelas telas principais, tira fotos e lista erros do console. Use depois de mexer em app.js, style.css, index.html ou data.js, antes de publicar, e quando o autor disser que algo está estranho na tela.
---

# Testar no celular (simulado)

O RAIZ é feito para o celular; teste sempre assim (CLAUDE.md). O Playwright já está instalado.

```bash
node .claude/skills/raiz-celular/celular.js /tmp/fotos-raiz en
node .claude/skills/raiz-celular/celular.js /tmp/fotos-raiz he '#/l/he/d'     # hebraico: direita→esquerda
```

- Telas padrão: início, página da língua, ciclo do dia (`/h`), pronomes (`/s/1`), ser & estar (`/s/2`),
  diário (`/d`). Rotas extras no fim do comando.
- Sai com código 1 se houver erro no console. `⚠ rolagem lateral` = algo mais largo que a tela.
- Com tradutor de verdade: `RAIZ_MODELOS=/tmp/raiz-modelos` (baixe com a skill `raiz-testar-tradutor`).

## Depois de rodar: olhe as fotos (ferramenta Read)

Pelo menos a tela que você mudou, nos dois aparelhos. Confira:
- texto cortado, botão saindo da tela, sobreposição;
- tema escuro (“papel noturno”) legível;
- a cor da língua aplicada; o visual de papel (Fraunces + JetBrains Mono, margem vermelha, carimbos) intacto;
- hebraico alinhado à direita.

Para interagir (escrever no diário, responder uma lição), copie o script e acrescente passos com
`p.fill`, `p.click`, `p.keyboard`. O progresso fica no `localStorage` do contexto; cada execução começa do zero.

Limite honesto: é um navegador simulado. Toque, teclado do celular, microfone e o APK de verdade não são testados aqui.
