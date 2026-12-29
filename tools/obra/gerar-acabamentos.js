/* As folhas de acabamentos (moodboards) em A3 ao baixo, no mesmo papel das plantas: imagem do edifício, amostras e cartucho.
   Só imagens nossas, as finais da apresentação: sem marcas e sem fotografias de fabricantes. Os materiais são os do mapa de acabamentos,
   já com as decisões do cliente de 25 e 26 dez 2026 (base de duche ao nível do pavimento, cerâmico só no duche).

     node tools/obra/gerar-acabamentos.js [--ver <pasta>]      precisa do Playwright (NODE_PATH)

   Escreve docs/obra-pombal-7f3k/acabamentos/PoliLiving-acabamentos.pdf (a pasta da página sai de POLI_PAGINA; com POLI_GENERICO=1 o cartucho
   não tem o local). Com --ver deixa também uma imagem por folha. */
'use strict';
const fs = require('fs'), path = require('path');
const { CSS, CORPO } = require('./folha-plantas.js');
const RAIZ = path.resolve(__dirname, '../..'), DOCS = path.join(RAIZ, 'docs'), OBRA = process.env.POLI_PAGINA || path.join(DOCS, 'obra-pombal-7f3k');
/* Apresentação genérica (POLI_GENERICO=1): o cartucho fica sem a linha do local */
const LOCAL = process.env.POLI_GENERICO === '1' ? '' : 'Pombal';
const ALVO = path.join(OBRA, 'acabamentos/PoliLiving-acabamentos.pdf');
const ver = process.argv.includes('--ver') ? process.argv[process.argv.indexOf('--ver') + 1] : '';

/* Recorte: [imagem, x0, y0, largura], em píxeis das imagens de 2880 x 1620. A altura sai da caixa onde a imagem entra */
const FOLHAS = [
  { titulo: 'Exterior', resumo: 'Cinco materiais, iguais nos quatro pisos.', desenho: 'Acabamentos do exterior',
    imagens: [{ l: 312, r: ['capa', 0, 0, 2880] }],
    amostras: [
      ['Paredes laterais', 'Betão pré-fabricado cinzento', ['materiais-exterior', 60, 500, 830], 'Juntas verticais à vista'],
      ['Fachada', 'Tinta acrílica branca mate', ['materiais-exterior', 980, 60, 900], 'Duas demãos sobre primário'],
      ['Varandas', 'Postes e rede em alumínio natural', ['materiais-exterior', 1990, 120, 860], 'Postes de 65 x 65 mm, do pavimento à cobertura'],
      ['Portas de sacada', 'Alumínio com corte térmico e vidro duplo', ['materiais-exterior', 2010, 900, 780], '0,90 m de largura, cor a confirmar'],
      ['Pavimento da varanda', 'Betonilha com pintura epóxi antiderrapante', ['materiais-exterior', 990, 880, 880], 'Estável aos raios UV, produto a confirmar']],
    notas: ['O acabamento das paredes laterais e a cor das portas de sacada confirmam-se com a arquitetura.', 'Isolamento e vidro conforme o projeto térmico.'] },
  { titulo: 'Paleta interior', resumo: 'Poucos materiais, claros e laváveis, iguais nas dezasseis casas.', desenho: 'Paleta de materiais interiores',
    imagens: [{ l: 312, r: ['materiais-interior', 520, 330, 1840] }],
    amostras: [
      ['Pavimento', 'Grés porcelânico mate 60 x 60, cinza claro', ['materiais-interior', 775, 482, 300], '8,5 mm, antiderrapante R10'],
      ['Duche', 'Cerâmico branco mate 30 x 60', ['materiais-interior', 1290, 480, 310], '7 mm, retificado, junta fina'],
      ['Bancada', 'Laminado compacto cor cimento, 12 mm', ['materiais-interior', 1760, 478, 300], 'Resistente à água, ao calor e a riscos'],
      ['Portas e móveis', 'Branco liso', ['materiais-interior', 810, 828, 330], 'Portas lacadas, ferragens em aço inox'],
      ['Paredes e tetos', 'Tinta branca mate lavável', ['materiais-interior', 1260, 850, 300], 'Duas demãos sobre primário'],
      ['Torneiras', 'Cromado', ['materiais-interior', 1790, 800, 430], 'Monocomando, com limitador de caudal']],
    notas: ['Os mesmos materiais em todas as casas, para repor e reparar com facilidade.', 'As cores confirmam-se com amostra física.'] },
  { titulo: 'Sala e quartos', resumo: 'Um só pavimento em toda a casa, paredes e tetos brancos.', desenho: 'Acabamentos da sala e dos quartos',
    imagens: [{ l: 182, r: ['sala', 350, 0, 1680] }, { l: 126, r: ['quarto', 1290, 0, 1163] }],
    amostras: [
      ['Pavimento', 'Grés porcelânico mate 60 x 60, cinza claro', ['materiais-interior', 775, 482, 300], '8,5 mm, antiderrapante R10'],
      ['Paredes e tetos', 'Tinta branca mate lavável', ['materiais-interior', 1260, 850, 300], 'Duas demãos sobre primário'],
      ['Rodapé', 'Branco, com 10 cm', ['sala', 2020, 1130, 420], 'Resistente à humidade, sem pintura'],
      ['Portas interiores', 'Lisas, lacadas a branco', ['materiais-interior', 810, 828, 330], 'Ferragens em aço inox'],
      ['Porta de sacada', 'Alumínio com corte térmico e vidro duplo', ['quarto', 1960, 560, 520], '0,90 m de largura, cor a confirmar'],
      ['Aparelhagem elétrica', 'Efapel Logus 90, branco mate', ['cozinha', 1550, 655, 300], 'Tomadas e interruptores da mesma série em toda a casa']],
    notas: ['Ar condicionado na sala e pré-instalação nos quartos.'] },
  { titulo: 'Cozinha', resumo: 'Frentes lisas, bancada resistente e o grés do pavimento na parede de trabalho.', desenho: 'Acabamentos da cozinha',
    imagens: [{ l: 312, r: ['cozinha', 0, 0, 2880] }],
    amostras: [
      ['Móveis', 'Frentes lisas em cinza claro, altas e baixas iguais', ['cozinha', 1300, 1130, 620], 'Módulo do lava-louça em material hidrófugo'],
      ['Bancada', 'Laminado compacto cor cimento, 12 mm', ['materiais-interior', 1760, 478, 300], 'Resistente à água, ao calor e a riscos'],
      ['Parede da bancada', 'O mesmo grés do pavimento, 60 x 60', ['cozinha', 1990, 590, 800], 'Uma fiada, entre a bancada e os móveis altos'],
      ['Placa', 'Indução', ['cozinha', 1680, 940, 760], 'Edifício todo elétrico, sem gás'],
      ['Pavimento', 'Grés porcelânico mate 60 x 60, cinza claro', ['materiais-interior', 775, 482, 300], '8,5 mm, antiderrapante R10']],
    notas: ['Rodapé cortado do próprio pavimento.', 'Placa de indução, forno e máquina de lavar louça incluídos. Ver a folha de equipamentos.'] },
  { titulo: 'Casa de banho', resumo: 'Cerâmico só no duche, tinta lavável nas outras paredes, pavimento sem degraus.', desenho: 'Acabamentos da casa de banho',
    imagens: [{ l: 312, r: ['banho', 0, 0, 2880] }],
    amostras: [
      ['Paredes do duche', 'Cerâmico branco mate 30 x 60', ['materiais-interior', 1290, 480, 310], 'Retificado, junta fina, impermeabilização por baixo'],
      ['Outras paredes', 'Tinta branca mate lavável', ['materiais-interior', 1260, 850, 300], 'Primário e antifungos incorporados'],
      ['Base de duche', 'Resina branca, ao nível do pavimento', ['banho', 770, 1130, 400], 'Antiderrapante, classe C3'],
      ['Resguardo do duche', 'Vidro temperado 6 mm, perfis de alumínio', ['banho', 600, 60, 560], 'Porta de correr, acesso frontal, dentro do nicho'],
      ['Louças', 'Cerâmica branca, lavatório suspenso', ['banho', 1610, 640, 900], 'Sanita compacta, descarga dupla'],
      ['Torneiras', 'Cromadas, com limitador de caudal', ['banho', 2110, 800, 440], 'Monocomando no lavatório'],
      ['Pavimento', 'Grés porcelânico mate 60 x 60, cinza claro', ['materiais-interior', 775, 482, 300], '8,5 mm, antiderrapante R10']],
    notas: ['Rodapé cortado do próprio pavimento.', 'Espaço livre ao centro para rodar com 1,50 m.'] },
];
{
  const m = /[\u2013\u2014]|--|!/.exec(JSON.stringify(FOLHAS));
  if (m) throw new Error('Carácter fora das regras de escrita');
}

const X0 = 16, LARGO = CORPO - 2 * X0, TOPO = 44, FUNDO = 284, VAO = 4, LEGENDA = 16;
const EXTRA = `
.img,.am img{position:absolute;display:block}
.img{object-fit:cover}
.am{position:absolute}
.am img{position:static;width:100%}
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
  const paginas = [];
  for (const [k, f] of FOLHAS.entries()) {
    const n = f.amostras.length, la = (LARGO - VAO * (n - 1)) / n, aa = 42.5, ya = FUNDO - LEGENDA - aa, ai = ya - 6 - TOPO;
    let x = X0, corpo = '';
    for (const i of f.imagens) { corpo += `<img class="img" alt="" style="left:${x}mm;top:${TOPO}mm;width:${i.l}mm;height:${ai}mm" src="${await corte(i.r, i.l, ai)}">`; x += i.l + VAO; }
    for (const [j, [onde, material, r]] of f.amostras.entries())
      corpo += `<div class="am" style="left:${X0 + j * (la + VAO)}mm;top:${ya}mm;width:${la}mm"><img alt="" style="height:${aa}mm" src="${await corte(r, la, aa)}"><p><b><i>${j + 1}</i>${onde}</b>${material}</p></div>`;
    const campo = (q, v) => `<div><dt>${q}</dt><dd>${v}</dd></div>`;
    paginas.push(`<section class="folha"><div class="titulo"><h1>${f.titulo}</h1><p class="resumo">${f.resumo}</p></div>${corpo}
<aside class="cart"><p class="marca"><b>Poli</b><span>Living</span></p><p class="numero"><b>0${k + 1}</b> de 0${FOLHAS.length}</p>
<h2>Características</h2><table class="lista">${f.amostras.map(([o, , , m], j) => `<tr><td><i>${j + 1}</i>${o}</td><td>${m}</td></tr>`).join('')}</table>
<h2>Notas</h2><div class="notas">${f.notas.concat('Produtos a confirmar no projeto de execução, com o mesmo padrão.').map(t => `<p>${t}</p>`).join('')}</div>
<dl class="campos">${campo('Projeto', 'Habitação acessível')}${LOCAL ? campo('Local', LOCAL) : ''}${campo('Folha', f.desenho)}${campo('Data', 'dezembro de 2026')}</dl>
<p class="fecho">Acabamentos de referência. ${k > 1 ? 'Mobiliário indicativo.' : 'Imagens de simulação.'}</p></aside></section>`);
  }
  const inteiro = h => h.replace(/(\d) x (\d+)( mm)?/g, (_, a, c, u) => `${a}\u00a0x\u00a0${c}${u ? '\u00a0mm' : ''}`).replace(/(\d) (mm|m|cm)\b/g, '$1\u00a0$2');
  await p.setContent(`<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><title>PoliLiving. Acabamentos</title><style>${letra}\n${CSS}${EXTRA}</style></head><body>${inteiro(paginas.join('\n'))}</body></html>`, { waitUntil: 'load' });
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
