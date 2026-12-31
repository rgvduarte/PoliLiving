/* As folhas de equipamentos em A3 ao baixo, no mesmo papel das plantas e dos acabamentos: imagem, amostras e cartucho.
   Só imagens nossas, as finais da apresentação, e pictogramas simples onde não há imagem do equipamento: sem modelos; a única marca é a linha
   das máquinas de lavar louça e roupa (Candy, Hisense ou Jocel, a definir; indicação do cliente de 27 dez 2026)
   e sem fotografias de fabricantes. Os equipamentos são os que o cliente confirmou a 26 dez 2026 (sem solar térmico, só fotovoltaico;
   só o que está confirmado entra). Sem potências, capacidades nem valores.

     node tools/obra/gerar-equipamentos.js [--ver <pasta>]      precisa do Playwright (NODE_PATH)

   Escreve docs/obra-pombal-7f3k/acabamentos/PoliLiving-equipamentos.pdf (a pasta da página sai de POLI_PAGINA; com POLI_GENERICO=1 o cartucho
   não tem o local). Com --ver deixa também uma imagem por folha. */
'use strict';
const fs = require('fs'), path = require('path');
const { CSS, CORPO } = require('./folha-plantas.js');
const RAIZ = path.resolve(__dirname, '../..'), DOCS = path.join(RAIZ, 'docs'), OBRA = process.env.POLI_PAGINA || path.join(DOCS, 'obra-pombal-7f3k');
/* Apresentação genérica (POLI_GENERICO=1): o cartucho fica sem a linha do local */
const LOCAL = process.env.POLI_GENERICO === '1' ? '' : 'Pombal';
const ALVO = path.join(OBRA, 'acabamentos/PoliLiving-equipamentos.pdf');
const ver = process.argv.includes('--ver') ? process.argv[process.argv.indexOf('--ver') + 1] : '';

/* Pictogramas: traço fino na cor do texto, sem sombras nem gradientes. Caixa de 48 x 48 */
const PICTO = {
  termoacumulador: '<rect x="15" y="5" width="18" height="30" rx="9"/><path d="M20 35v8M28 35v8M15 20h18"/><circle cx="24" cy="27" r="2"/>',
  eletrico: '<path d="M26 5L15 26h8l-2 17 12-22h-8z"/>',
  forno: '<rect x="8" y="8" width="32" height="32"/><path d="M8 16h32M14 24h20"/><circle cx="14" cy="12" r="1.3"/><circle cx="20" cy="12" r="1.3"/><circle cx="34" cy="12" r="1.3"/><rect x="12" y="20" width="24" height="16"/>',
  louca: '<rect x="8" y="8" width="32" height="32"/><path d="M8 15h32M14 11.5h12M12 34h24"/><circle cx="17" cy="26" r="3.2"/><circle cx="24" cy="26" r="3.2"/><circle cx="31" cy="26" r="3.2"/>',
  roupa: '<rect x="8" y="8" width="32" height="32"/><path d="M8 16h32M29 12h6"/><circle cx="13" cy="12" r="1.3"/><circle cx="24" cy="28" r="8.5"/><circle cx="24" cy="28" r="5"/>',
  elevador: '<rect x="11" y="14" width="26" height="30"/><path d="M24 14v30M17 11V4M14 7l3-3 3 3M31 4v7M28 8l3 3 3-3"/>',
  rede: '<rect x="10" y="6" width="28" height="9"/><rect x="10" y="17" width="28" height="9"/><circle cx="15" cy="10.5" r="1.2"/><circle cx="15" cy="21.5" r="1.2"/><path d="M24 26v8M12 34h24M12 34v4M24 34v4M36 34v4"/><rect x="9" y="38" width="6" height="5"/><rect x="21" y="38" width="6" height="5"/><rect x="33" y="38" width="6" height="5"/>',
};

/* Recorte: [imagem, x0, y0, largura], em píxeis das imagens de 2880 x 1620, ou o nome de um pictograma */
const FOLHAS = [
  { titulo: 'Climatização e água quente', resumo: 'Ar condicionado na sala, água quente elétrica, sem gás em todo o edifício.', desenho: 'Equipamentos de climatização e água quente',
    imagens: [{ l: 182, r: ['sala', 350, 0, 1680] }, { l: 126, r: ['quarto', 1290, 0, 1163] }],
    amostras: [
      ['Ar condicionado', 'Na sala. Aquece e arrefece a divisão principal da casa', ['sala', 1140, 260, 600], 'Filtros a limpar com regularidade'],
      ['Pré-instalação nos quartos', 'Ligações preparadas para montar uma unidade mais tarde', ['quarto', 1100, 60, 1200], 'A unidade dos quartos não está incluída; a montagem futura não precisa de obras'],
      ['Água quente', 'Termoacumulador elétrico', 'termoacumulador', 'Manutenção simples; substitui-se sem obras'],
      ['Sem gás', 'Edifício todo elétrico: sem rede de gás, sem garrafas e sem exaustão de fumos', 'eletrico', 'Sem inspeções periódicas de gás nem fugas de gás']],
    notas: ['O consumo elétrico de cada casa fica visível na plataforma.', 'A energia dos painéis fotovoltaicos reparte-se pelas casas através da plataforma.'] },
  { titulo: 'Cozinha e roupa', resumo: 'Cozinha equipada e máquina de lavar roupa em todas as casas.', desenho: 'Equipamentos da cozinha e da roupa',
    imagens: [{ l: 312, r: ['cozinha', 0, 0, 2880] }],
    amostras: [
      ['Placa de indução', 'Encastrada na bancada', ['cozinha', 1680, 940, 760], 'Superfície lisa, fácil de limpar; pede tachos próprios para indução'],
      ['Forno', 'Elétrico, encastrado nos móveis da cozinha', 'forno', 'Medida normalizada: substitui-se sem mexer nos móveis'],
      ['Máquina de lavar louça', 'Na cozinha, ligada à água e ao esgoto', 'louca', 'Linha Candy, Hisense ou Jocel, a definir; filtro a limpar com regularidade'],
      ['Máquina de lavar roupa', 'No lugar previsto na planta, com água, esgoto e tomada', 'roupa', 'Linha Candy, Hisense ou Jocel, a definir; ligações acessíveis, para trocar a máquina sem obras'],
      ['Móveis e bancada', 'Frentes lisas em cinza claro e bancada em laminado compacto cor cimento', ['cozinha', 1300, 1130, 620], 'Como na folha de acabamentos; módulo do lava-louça em material hidrófugo']],
    notas: ['Todos os aparelhos são elétricos.', 'Entregues instalados, com os móveis e a bancada da folha de acabamentos.'] },
  { titulo: 'Energia, plataforma e elevador', resumo: 'Painéis na cobertura, a energia repartida pelas casas e o edifício gerido pela plataforma.', desenho: 'Equipamentos de energia, plataforma e elevador',
    imagens: [{ l: 312, r: ['cobertura', 0, 0, 2880] }],
    amostras: [
      ['Painéis fotovoltaicos', 'Na cobertura do edifício', ['cobertura', 500, 150, 1400], 'Limpeza periódica; sem partes móveis'],
      ['Energia repartida', 'A produção reparte-se pelas casas através da plataforma', ['plataforma-energia', 1330, 1030, 780], 'Produção e partilha visíveis na plataforma, casa a casa'],
      ['Plataforma', 'Instalada com o edifício: estados, alertas e manutenção', ['plataforma', 1640, 300, 1000], 'Gestão incluída: pela Câmara, no portal, ou pela nossa equipa; só a ligação à internet fica a cargo do condomínio'],
      ['Infraestrutura', 'Sensores por cabo, rede própria e servidor no edifício', 'rede', 'Sensores de ligar e usar, substituíveis um a um; os dados ficam no edifício. Pouca manutenção: uma avaria é a troca de uma peça'],
      ['Elevador', 'Plataforma elevatória de 450 kg, 6 pessoas, serve os quatro pisos', 'elevador', 'Manutenção trimestral por contrato']],
    notas: ['O modelo de inteligência artificial corre no servidor local.', 'Os sensores ligam-se por cabo de rede e ficam a funcionar ao ligar.'] },
];
{
  const m = /[\u2013\u2014]|--|!|€|kW|litro/.exec(JSON.stringify(FOLHAS));
  if (m) throw new Error('Carácter fora das regras de escrita: ' + m[0]);
}

const X0 = 16, LARGO = CORPO - 2 * X0, TOPO = 44, FUNDO = 284, VAO = 4, LEGENDA = 16;
const EXTRA = `
.img,.am img{position:absolute;display:block}
.img{object-fit:cover}
.am{position:absolute}
.am img{position:static;width:100%}
.am .pic{display:flex;align-items:center;justify-content:center;width:100%;background:var(--concrete-100);color:var(--steel)}
.am .pic svg{display:block;width:22mm;height:22mm;fill:none;stroke:currentColor;stroke-width:1;stroke-linecap:round;stroke-linejoin:round}
.am p{margin-top:2mm;font-size:2.9mm;line-height:1.3}
.am b{display:block;color:var(--ink);font-size:3.1mm;font-weight:600}
.am i,.lista i{display:inline-block;min-width:4mm;color:var(--muted);font-style:normal;font-weight:400}
.lista td:last-child{padding-left:2mm;text-align:left;white-space:normal;color:var(--steel);font-size:2.8mm}
.lista td:first-child{width:21mm;font-size:2.8mm}
`;
(async () => {
  const { chromium } = require('playwright'), b = await chromium.launch(), p = await b.newPage();
  const letra = [400, 600, 700].map(w => `@font-face{font-family:"Aileron";font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(DOCS, 'fonts', `Aileron-${w}.woff2`)).toString('base64')}) format("woff2")}`).join('\n');
  /* Cada recorte passa a JPEG à medida, para o PDF ficar leve: 200 pontos por polegada no máximo */
  const lidas = {};
  const corte = async ([nome, x, y, w], larg, alt) => {
    if (!lidas[nome]) lidas[nome] = 'data:image/webp;base64,' + fs.readFileSync(path.join(OBRA, 'media', nome + '-g.webp')).toString('base64');
    return p.evaluate(async ([src, x, y, w, larg, alt, nome]) => {
      const i = new Image(); i.src = src; await i.decode();
      const h = w * alt / larg; if (x + w > i.width + 1 || y + h > i.height + 1) throw new Error(`recorte fora da imagem: ${nome} ${x + w} x ${Math.round(y + h)}`);
      const s = Math.min(1, larg / 25.4 * 200 / w), c = document.createElement('canvas'); c.width = Math.round(w * s); c.height = Math.round(h * s);
      const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(i, x, y, w, h, 0, 0, c.width, c.height);
      return c.toDataURL('image/jpeg', .9);
    }, [lidas[nome], x, y, w, larg, alt, nome]);
  };
  /* Amostra: recorte de uma imagem nossa ou, quando não há imagem do equipamento, um pictograma */
  const amostra = async (r, larg, alt) => typeof r === 'string'
    ? `<div class="pic" style="height:${alt}mm"><svg viewBox="0 0 48 48" aria-hidden="true">${PICTO[r]}</svg></div>`
    : `<img alt="" style="height:${alt}mm" src="${await corte(r, larg, alt)}">`;
  const paginas = [];
  for (const [k, f] of FOLHAS.entries()) {
    const n = f.amostras.length, la = (LARGO - VAO * (n - 1)) / n, aa = 42.5, ya = FUNDO - LEGENDA - aa, ai = ya - 6 - TOPO;
    let x = X0, corpo = '';
    for (const i of f.imagens) { corpo += `<img class="img" alt="" style="left:${x}mm;top:${TOPO}mm;width:${i.l}mm;height:${ai}mm" src="${await corte(i.r, i.l, ai)}">`; x += i.l + VAO; }
    for (const [j, [onde, material, r]] of f.amostras.entries())
      corpo += `<div class="am" style="left:${X0 + j * (la + VAO)}mm;top:${ya}mm;width:${la}mm">${await amostra(r, la, aa)}<p><b><i>${j + 1}</i>${onde}</b>${material}</p></div>`;
    const campo = (q, v) => `<div><dt>${q}</dt><dd>${v}</dd></div>`;
    paginas.push(`<section class="folha"><div class="titulo"><h1>${f.titulo}</h1><p class="resumo">${f.resumo}</p></div>${corpo}
<aside class="cart"><p class="marca"><b>Poli</b><span>Living</span></p><p class="numero"><b>0${k + 1}</b> de 0${FOLHAS.length}</p>
<h2>Para a gestão</h2><table class="lista">${f.amostras.map(([o, , , m], j) => `<tr><td><i>${j + 1}</i>${o}</td><td>${m}</td></tr>`).join('')}</table>
<h2>Notas</h2><div class="notas">${f.notas.concat('As máquinas de lavar louça e roupa são da linha Candy, Hisense ou Jocel, a definir. Os outros equipamentos não têm marca nem modelo definidos nesta fase.').map(t => `<p>${t}</p>`).join('')}</div>
<dl class="campos">${campo('Projeto', 'Habitação acessível')}${LOCAL ? campo('Local', LOCAL) : ''}${campo('Folha', f.desenho)}${campo('Data', 'dezembro de 2026')}</dl>
<p class="fecho">Equipamentos incluídos. ${k === 0 ? 'Mobiliário indicativo.' : 'Imagens de simulação.'}</p></aside></section>`);
  }
  const inteiro = h => h.replace(/(\d) x (\d+)( mm)?/g, (_, a, c, u) => `${a}\u00a0x\u00a0${c}${u ? '\u00a0mm' : ''}`).replace(/(\d) (mm|m|cm)\b/g, '$1\u00a0$2');
  await p.setContent(`<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><title>PoliLiving. Equipamentos</title><style>${letra}\n${CSS}${EXTRA}</style></head><body>${inteiro(paginas.join('\n'))}</body></html>`, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  const mal = await p.evaluate(() => [...document.querySelectorAll('.folha')].flatMap((f, k) => { const q = f.getBoundingClientRect(), c = f.querySelector('.campos').getBoundingClientRect(), n = f.querySelector('.notas').getBoundingClientRect();
    return [...f.querySelectorAll('.am')].filter(a => a.getBoundingClientRect().bottom > q.bottom - 20).map(a => `folha ${k + 1}: legenda comprida, ${a.textContent}`).concat(n.bottom > c.top - 4 ? [`folha ${k + 1}: cartucho cheio`] : []); }));
  if (mal.length) throw new Error(mal.join('; '));
  fs.mkdirSync(path.dirname(ALVO), { recursive: true });
  await p.pdf({ path: ALVO, width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true, tagged: true });
  if (ver) { fs.mkdirSync(ver, { recursive: true }); await p.setViewportSize({ width: 1588, height: 1123 }); for (const [k, e] of (await p.$$('.folha')).entries()) await e.screenshot({ path: path.join(ver, `folha-${k + 1}.png`) }); }
  await b.close();
  console.log(path.relative(RAIZ, ALVO), Math.round(fs.statSync(ALVO).size / 1024) + ' kB');
})().catch(e => { console.error(e.message); process.exit(1); });
