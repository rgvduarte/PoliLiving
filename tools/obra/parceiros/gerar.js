/* Passa a secção "Parceiros." da landing para parceiros.js: a mesma lista, com as classes desta folha e as ligações em separador novo.
     node gerar.js <docs/index.html>               reescreve a linha LISTA de parceiros.js
     node gerar.js <docs/index.html> --verificar   só compara; sai com erro se a landing mudou, incluindo as larguras e os acertos de altura */
const fs = require('fs'), path = require('path');
const [landing, modo] = process.argv.slice(2), alvo = path.join(__dirname, 'parceiros.js');
const pagina = fs.readFileSync(landing, 'utf8');
const dl = (pagina.match(/<dl class="entidades">([\s\S]*?)<\/dl>/) || [])[1];
if (!dl) throw new Error('Não encontrei a lista das entidades em ' + landing);

const lista = dl.trim().split('\n').map(l => l.trim()).join('')
  .replace(/<div><dt>/g, '<div class="pc-grupo"><dt class="pc-marcas">')
  .replace(/<dd>/g, '<dd class="pc-papel">')
  .replace(/<(a|span) class="ent(?: ent-\w+)?"([^>]*)>(<span class="sr">[^<]*)<\/span><svg class="logo-(\w+)"/g, (_, etiqueta, resto, nome, id) =>
    `<${etiqueta} class="pc-marca pc-${id}"${resto}${etiqueta === 'a' ? ' target="_blank" rel="noopener" draggable="false"' : ''}>${nome}${etiqueta === 'a' ? ' (abre em separador novo)' : ''}</span><svg focusable="false"`);
if (/class="(ent|logo-)|'/.test(lista)) throw new Error('A lista da landing mudou de forma: rever gerar.js');

/* As medidas vivem em parceiros.css: aqui só se confirma que são as da landing */
const css = fs.readFileSync(path.join(__dirname, 'parceiros.css'), 'utf8'), falhas = [];
for (const [, id] of lista.matchAll(/pc-marca pc-(\w+)/g)) {
  const l = pagina.match(new RegExp(`\\.logo-${id}\\{width:(\\d+)px`))[1], y = (pagina.match(new RegExp(`\\.ent-${id}\\{transform:translateY\\((\\d+%)\\)`)) || [])[1];
  if (!css.includes(`.pc-${id}{--l:${l}px${y ? `;transform:translateY(${y})` : ''}}`)) falhas.push(`${id}: na landing ${l}px${y ? ', ' + y : ''}`);
}
const js = fs.readFileSync(alvo, 'utf8'), novo = js.replace(/var LISTA = '.*';/, () => `var LISTA = '${lista}';`);
if (modo === '--verificar') { if (novo !== js) falhas.push('a lista de parceiros.js não é a da landing'); }
else fs.writeFileSync(alvo, novo);
if (falhas.length) { console.error('DIFERENTE DA LANDING\n' + falhas.join('\n')); process.exit(1); }
console.log('igual à landing');
