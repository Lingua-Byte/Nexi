---
name: raiz-novo-conceito
description: Acrescentar ou consertar um conceito brasileiro na base do RAIZ (CONCEITOS em linguas/linguistica.js) — gíria, regionalismo, expressão idiomática ou palavra “intraduzível” que o tradutor erra ao pé da letra (dar um bolo, cair a ficha, tô duro, saudade, cafuné). Use quando o autor disser que uma frase saiu traduzida errado, literal demais, ou pedir para o app entender uma expressão.
---

# Novo conceito no RAIZ

O tradutor neural vê palavras; o RAIZ ensina **sentido**. Antes de traduzir, cada expressão brasileira é
reescrita num português “neutro” que o tradutor acerta, mantendo pessoa e tempo do verbo. Isso vale para as
8 línguas de uma vez. Responda ao autor em português do Brasil, simples.

## 1. Ver como está hoje

```bash
node .claude/skills/raiz-novo-conceito/conferir.js "Ela me deu um bolo ontem" "A gente vai dar um rolê"
```

Mostra a reescrita e os conceitos achados — sem navegador, sem tradutor. Se nenhum conceito pegou, a frase
vai literal para o tradutor (provável causa do erro).

## 2. Escrever o conceito

No array `CONCEITOS` (topo de `linguas/linguistica.js`), perto de conceitos parecidos:

```js
{ id: 'role', tipo: 'fixa', pt: 'dar um rolê',
  re: /\b(dar|dei|deu|demos|deram|vou dar|vamos dar) um rol[eê]\b/gi,
  por: (m, v) => `${({ dar: 'passear', dei: 'passeei', deu: 'passeou', demos: 'passeamos', deram: 'passearam', 'vou dar': 'vou passear', 'vamos dar': 'vamos passear' })[v.toLowerCase()]}`,
  diz: '“Dar um rolê”: sair para passear, dar uma volta sem compromisso.' },
```

- `id` único e curto. `tipo`: `'fixa'` (expressão → equivalente), `'verbo'` (verbo + complemento → outro
  verbo conjugado), `'nome'` (palavra → descrição).
- `re`: sempre com `\b`, flags `gi`. Cubra os tempos que a pessoa fala de verdade (presente, passado, “vou + inf.”).
- `por`: **mesma pessoa e mesmo tempo** do original. Português que o tradutor entende, sem gíria.
- `diz`: explicação para o aluno, curta, com o exemplo entre aspas curvas.
- Português do Brasil falado: aceite variações de grafia (rolê/role, tá/está). Não “corrija” o regional.

## 3. Conferir

1. `conferir.js` com 3–5 frases reais usando a expressão em pessoas e tempos diferentes.
2. `conferir.js --todas` — o número de frases com conceito não pode cair, e não pode aparecer
   “⚠ ids repetidos”. Olhe se o conceito novo não pegou frases que não tinham nada a ver.
3. Se mexeu muito, rode a skill `raiz-testar-tradutor` (tradução real).
4. Se a expressão é comum, acrescente a frase em `tools/testes/frases.json` na categoria certa.

Depois: linha em `NEWS` e publicar (skill `raiz-publicar`).
