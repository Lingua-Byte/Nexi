---
name: raiz-testar-tradutor
description: Rodar a bateria de 230 frases do tradutor do RAIZ (tools/testes) com os modelos reais da Mozilla, comparar com o resultado anterior e atualizar o relatório. Use depois de qualquer mudança em motor.js, na base de conceitos, no português falado, no sujeito oculto, na ponte ou nos consertos — ou quando o autor perguntar se a tradução melhorou ou piorou.
---

# Testar o tradutor do RAIZ

O CLAUDE.md manda rodar a bateria a cada mudança no tradutor ou na base. O resultado de referência está em
`tools/testes/resultados/2-depois.json` (≈91% boas em inglês).

## 1. Modelos (uma vez por sessão, ~200 MB para en+es)

Fora do repositório (os modelos não vão para o git):

```bash
python3 tools/fetch_models.py /tmp/raiz-modelos pt-en en-pt en-es es-en
```

Outra língua: acrescente `en-fr fr-en`, `en-de de-en` etc.

## 2. Rodar

```bash
node tools/testes/rodar.js /tmp/raiz-modelos /tmp/raiz-novo.json en,es
```

Leva poucos minutos. Cada linha traz a frase, a reescrita (`via`), os conceitos, as traduções e `flags`
(sobrou português, não traduziu, repetição, tamanho estranho).

## 3. Comparar com a referência

```bash
node -e '
const a=require("./tools/testes/resultados/2-depois.json"), b=require("/tmp/raiz-novo.json");
const A=Object.fromEntries((a.results||a).map(r=>[r.pt,r]));
let mud=0; for (const r of (b.results||b)) { const o=A[r.pt]; if(!o) continue;
  for (const l of ["en","es"]) if (o[l]!==r[l]) { mud++; console.log(`[${l}] ${r.pt}\n  antes: ${o[l]}\n  agora: ${r[l]}`); } }
console.log(mud+" traduções mudaram");'
```

Leia **cada** tradução que mudou e julgue pelo sentido e naturalidade (não pela palavra igual). Separe:
melhorou / piorou / tanto faz. Uma mudança que piora frases de outra categoria precisa ser desfeita ou restrita.

## 4. Relatar

- Para o autor: quantas mudaram, quantas melhoraram, quantas pioraram, com 2–3 exemplos de cada, em linguagem simples.
- Se a mudança ficar: salve o resultado em `tools/testes/resultados/` (próximo número) e atualize a tabela e o
  texto de `tools/testes/RELATORIO.md`.
- Não declare porcentagem sem ter julgado frase a frase.
