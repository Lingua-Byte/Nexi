/* Confere, sem navegador e sem tradutor, como o RAIZ reescreve frases em português
   (português falado → sujeito oculto → conceitos) e quais conceitos achou.
   Uso: node .claude/skills/raiz-novo-conceito/conferir.js "Tô duro esse mês" "Ela me deu um bolo"
        node .claude/skills/raiz-novo-conceito/conferir.js --todas   (as 230 frases da bateria) */
const fs = require('fs'), vm = require('vm'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..', '..');
const c = { console }; vm.createContext(c);
// a mesma ordem do index.html: data.js (léxico de verbos do português) antes de linguistica.js
vm.runInContext(fs.readFileSync(path.join(ROOT, 'linguas/data.js'), 'utf8') + '\n' +
  fs.readFileSync(path.join(ROOT, 'linguas/linguistica.js'), 'utf8') +
  '\n;this.API = { conceitos, falado, frases, sujeitoOculto, CONCEITOS };', c);
const A = c.API;

let entradas = process.argv.slice(2);
if (entradas[0] === '--todas') {
  const corpus = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools/testes/frases.json'), 'utf8'));
  entradas = Object.values(corpus).flat();
}
if (!entradas.length) { console.error('uso: conferir.js "frase" ["frase"…] | --todas'); process.exit(2); }

const ids = new Map();
for (const c of A.CONCEITOS) ids.set(c.id, (ids.get(c.id) || 0) + 1);
const rep = [...ids].filter(([, n]) => n > 1).map(([id]) => id);
if (rep.length) console.log('⚠ ids repetidos em CONCEITOS:', rep.join(', '));

let usados = 0;
for (const pt of entradas) {
  const sents = A.sujeitoOculto(A.frases(pt).map(A.falado));
  const rw = sents.map(s => A.conceitos(s));
  const via = rw.map(x => x.rewritten).join(' ');
  const found = [...new Set(rw.flatMap(x => x.found.map(f => f.id)))];
  if (found.length) usados++;
  console.log(`${pt}\n  → ${via}${found.length ? `\n  conceitos: ${found.join(', ')}` : ''}`);
}
console.log(`\n${entradas.length} frases · ${usados} com conceito · ${A.CONCEITOS.length} conceitos na base`);
