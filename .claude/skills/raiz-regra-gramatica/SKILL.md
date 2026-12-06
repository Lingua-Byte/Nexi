---
name: raiz-regra-gramatica
description: Melhorar a correção e a tradução do RAIZ por regras — terminações verbais por pessoa (TERM em linguistica.js, “yo toma” → “yo tomo”), a ponte do inglês (PONTE em motor.js, “have breakfast”, “walked in the park”) e os consertos de tropeços do modelo (CONSERTO em motor.js). Use quando o diário não corrigir um erro de gramática, corrigir errado, ou quando uma língua errar sempre a mesma construção.
---

# Regras de gramática e de ponte

Três camadas, cada uma num lugar. Escolha a certa antes de mexer:

| Sintoma | Camada | Onde |
|---|---|---|
| A pessoa escreve “yo toma” e o diário não aponta | `TERM` (terminação por pessoa) | `linguas/linguistica.js` |
| pt → língua sai com conceito errado vindo do inglês (“tengo un café”, “j'ai un petit-déjeuner”) | `PONTE` (antes de sair do inglês) | `linguas/motor.js` |
| O modelo de uma língua erra sempre a mesma coisa na saída | `CONSERTO[língua]` | `linguas/motor.js` |
| Expressão brasileira traduzida ao pé da letra | não é aqui → skill `raiz-novo-conceito` | |

## TERM

Cada língua tem `pron` (pronome → pessoa), `classes` (família → terminação por pessoa), `pula` (palavras que
podem ficar entre pronome e verbo) e `nao` (palavras que parecem verbo mas não são). Falso positivo é pior que
falso negativo: na dúvida, ponha a palavra em `nao`. A explicação sai em português (`PESSOA_PT`).

Conferir sem navegador:

```bash
node -e '
const fs=require("fs"),vm=require("vm");const c={};vm.createContext(c);
vm.runInContext(fs.readFileSync("linguas/data.js","utf8")+fs.readFileSync("linguas/linguistica.js","utf8")+";this.f=confereTerminacao",c);
for (const [l,p,w] of [["es","yo","toma"],["es","nosotros","comen"],["fr","nous","mange"],["es","yo","mucho"]]) console.log(l,p,w,"→",c.f(l,p,w));'
```

Inclua sempre casos que **não** devem ser corrigidos (a última linha acima deve dar `null`).

## PONTE e CONSERTO

Formato `[regex, troca, línguas]` (sem a lista = todas). Regras de PONTE são **medidas por língua**: uma troca
que ajuda o francês pode piorar o espanhol. Por isso:
1. Escreva a regra restrita às línguas em que você viu o erro.
2. Rode a skill `raiz-testar-tradutor` nessas línguas e confira que nada piorou.
3. Comentário curto em português acima da regra dizendo o erro que ela conserta.

Depois: linha em `NEWS` e publicar (skill `raiz-publicar`).
