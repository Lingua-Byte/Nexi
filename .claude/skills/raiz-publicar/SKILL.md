---
name: raiz-publicar
description: Publicar uma mudança do RAIZ — conferir que o NEXI não foi tocado, acrescentar a linha de novidade em NEWS, commit, push no main e acompanhar o workflow de deploy (site, APK e modelos) até o fim. Use quando terminar uma mudança pedida pelo autor no app RAIZ.
---

# Publicar o RAIZ

O autor autorizou publicar direto no `main` a cada mudança **pedida no RAIZ** (CLAUDE.md). Mudanças que não são
do app (ferramentas, outros projetos) não entram nessa autorização: pergunte antes.

## Checklist

1. **NEXI intocado**: `git diff --name-only origin/main` não pode listar `index.html` nem
   `manifest.webmanifest` da raiz.
2. **Testes**: `raiz-celular` sem erro. Mexeu no tradutor ou na base? `raiz-testar-tradutor`.
3. **NEWS**: uma linha nova no **topo** do array `NEWS` em `linguas/app.js`, em português simples, do ponto de
   vista de quem usa (é o que aparece no aviso “Atualizado ✓”). Suba a versão (`2.5` → `2.6`) se for novidade
   visível; correção pequena pode repetir a versão.
4. **CLAUDE.md**: se mudou o que o app faz, atualize a seção “O que o app faz hoje”.
5. **Commit** em português, dizendo o que mudou para o aluno.
6. **Push**: `git push origin HEAD:main` (tente de novo até 4 vezes se a rede falhar).

## Acompanhar o deploy

```bash
gh api "repos/lingua-byte/nexi/actions/runs?branch=main&per_page=1" --jq '.workflow_runs[0] | {id, status, conclusion, html_url}'
gh api "repos/lingua-byte/nexi/actions/runs/<id>/jobs" --jq '.jobs[].steps[] | select(.conclusion=="failure") | .name'
```

Espere `status: completed`. O passo do APK tem `continue-on-error`: o site publica mesmo se o APK falhar —
nesse caso, avise o autor que o APK não foi atualizado. Ao fim, diga o link
https://lingua-byte.github.io/Nexi/linguas/ e que o app instalado se atualiza sozinho.
