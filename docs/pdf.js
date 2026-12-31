/* PoliLiving, relatórios em PDF gerados no navegador, sem bibliotecas.
   Folha A4 com o modelo das folhas PoliLiving: logótipo em vetor, linha de cabeçalho, título, parágrafos e rodapé.
   Fontes incorporadas: Aileron 400 e 700 (OFL, subconjunto latino) e DejaVu Sans para o cirílico (fonts/pdf/).
   Texto codificado por glifo (Identity-H) com ToUnicode, para copiar e pesquisar. Recursos em tools/plataforma/gera-pdf-recursos.py. */
(function () {
  'use strict';
  const MM = 72 / 25.4, A4 = [210 * MM, 297 * MM];
  const INK = '0.078 0.078 0.078', MUTED = '0.416 0.408 0.400', STEEL = '0.298 0.294 0.294', LARANJA = '0.804 0.314 0.055', TURQUESA = '0.169 0.506 0.424', TRILHO = '0.914 0.902 0.882', LINHA = '0.906';
  const LANG = {pt: 'pt-PT', en: 'en', fr: 'fr', uk: 'uk'};
  const enc = new TextEncoder();
  const cache = {};

  function recurso(url) {
    if (!cache[url]) cache[url] = fetch(url).then(r => { if (!r.ok) throw new Error(url); return url.endsWith('.json') ? r.json() : r.arrayBuffer(); });
    return cache[url];
  }

  /* Lê de um TrueType o que o PDF precisa: unidades por em, caixa, métricas, avanços e o mapa Unicode para glifo */
  function fonte(buf) {
    const dv = new DataView(buf), tabs = {};
    for (let i = 0, n = dv.getUint16(4); i < n; i++) {
      const o = 12 + i * 16;
      tabs[String.fromCharCode(dv.getUint8(o), dv.getUint8(o + 1), dv.getUint8(o + 2), dv.getUint8(o + 3))] = {off: dv.getUint32(o + 8), len: dv.getUint32(o + 12)};
    }
    const head = tabs.head.off, upem = dv.getUint16(head + 18);
    const bbox = [dv.getInt16(head + 36), dv.getInt16(head + 38), dv.getInt16(head + 40), dv.getInt16(head + 42)];
    const hhea = tabs.hhea.off, asc = dv.getInt16(hhea + 4), desc = dv.getInt16(hhea + 6), nhm = dv.getUint16(hhea + 34);
    const nglyphs = dv.getUint16(tabs.maxp.off + 4), hmtx = tabs.hmtx.off;
    const adv = g => dv.getUint16(hmtx + Math.min(g, nhm - 1) * 4);
    const cm = tabs.cmap.off; let best = -1, score = -1;
    for (let i = 0, n = dv.getUint16(cm + 2); i < n; i++) {
      const pid = dv.getUint16(cm + 4 + i * 8), eid = dv.getUint16(cm + 6 + i * 8), off = cm + dv.getUint32(cm + 8 + i * 8), fmt = dv.getUint16(off);
      const s = fmt === 12 ? 3 : pid === 3 && eid === 1 ? 2 : pid === 0 ? 1 : 0;
      if ((fmt === 4 || fmt === 12) && s > score) { best = off; score = s; }
    }
    const map = new Map();
    if (dv.getUint16(best) === 4) {
      const segX2 = dv.getUint16(best + 6), endP = best + 14, startP = endP + segX2 + 2, deltaP = startP + segX2, rangeP = deltaP + segX2;
      for (let s = 0; s < segX2 / 2; s++) {
        const end = dv.getUint16(endP + s * 2), start = dv.getUint16(startP + s * 2), delta = dv.getInt16(deltaP + s * 2), ro = dv.getUint16(rangeP + s * 2);
        for (let c = start; c <= end && c !== 0xFFFF; c++) {
          let g;
          if (ro === 0) g = (c + delta) & 0xFFFF;
          else { g = dv.getUint16(rangeP + s * 2 + ro + (c - start) * 2); if (g) g = (g + delta) & 0xFFFF; }
          if (g) map.set(c, g);
        }
      }
    } else {
      for (let i = 0, n = dv.getUint32(best + 12); i < n; i++) {
        const p = best + 16 + i * 12, sc = dv.getUint32(p), ec = dv.getUint32(p + 4), sg = dv.getUint32(p + 8);
        for (let c = sc; c <= ec; c++) map.set(c, sg + c - sc);
      }
    }
    const os2 = tabs['OS/2'], capHeight = os2 && os2.len >= 90 ? dv.getInt16(os2.off + 88) : 0;
    return {buf, upem, bbox, asc, desc, nglyphs, adv, map, capHeight: capHeight || Math.round(upem * 0.7)};
  }

  /* Divide um texto em sequências de glifos da mesma fonte, com a largura em em */
  function forma(texto, fontes) {
    const runs = []; let w = 0;
    for (const ch of texto) {
      let cp = ch.codePointAt(0), f = fontes.find(x => x.map.has(cp));
      if (!f && cp === 0x202F) { cp = 0xA0; f = fontes.find(x => x.map.has(cp)); }
      if (!f) { f = fontes[0]; cp = f.map.has(0x3F) ? 0x3F : -1; }
      const g = cp < 0 ? 0 : f.map.get(cp), r = runs[runs.length - 1];
      if (r && r.f === f) r.g.push(g); else runs.push({f, g: [g]});
      w += f.adv(g) / f.upem;
    }
    return {runs, w};
  }

  function linhas(texto, fontes, tam, largura) {
    const out = []; let atual = [], w = 0;
    const esp = forma(' ', fontes).w * tam;
    for (const p of texto.split(' ')) {
      const pw = forma(p, fontes).w * tam;
      if (atual.length && w + esp + pw > largura) { out.push(atual.join(' ')); atual = []; w = 0; }
      w += (atual.length ? esp : 0) + pw; atual.push(p);
    }
    if (atual.length) out.push(atual.join(' '));
    return out;
  }

  const hex = gs => '<' + gs.map(g => g.toString(16).padStart(4, '0')).join('') + '>';
  const n3 = v => (Math.round(v * 1000) / 1000).toString();

  function texto(x, y, linha, fontes, tam, cor, ids, esp = 0) {
    const {runs} = forma(linha, fontes);
    return `BT ${cor} rg ${n3(esp)} Tc 1 0 0 1 ${n3(x)} ${n3(y)} Tm ` + runs.map(r => `/F${ids.get(r.f)} ${tam} Tf ${hex(r.g)} Tj`).join(' ') + ' ET\n';
  }
  const largura = (t, fontes, tam, esp = 0) => forma(t, fontes).w * tam + esp * Math.max(0, [...t].length - 1);

  /* Arco de circunferência em curvas de Bézier, do topo e no sentido dos ponteiros do relógio, como o anel da plataforma */
  function arco(cx, cy, r, frac) {
    const f = Math.max(0.002, Math.min(1, frac)), total = f * 2 * Math.PI, n = Math.ceil(total / (Math.PI / 2)), d = total / n;
    let a = Math.PI / 2, out = `${n3(cx + r * Math.cos(a))} ${n3(cy + r * Math.sin(a))} m`;
    const k = 4 / 3 * Math.tan(d / 4);
    for (let i = 0; i < n; i++) {
      const b = a - d, x0 = Math.cos(a), y0 = Math.sin(a), x3 = Math.cos(b), y3 = Math.sin(b);
      out += ` ${n3(cx + r * (x0 + k * y0))} ${n3(cy + r * (y0 - k * x0))} ${n3(cx + r * (x3 - k * y3))} ${n3(cy + r * (y3 + k * x3))} ${n3(cx + r * x3)} ${n3(cy + r * y3)} c`;
      a = b;
    }
    return out;
  }

  async function deflate(u8) {
    if (typeof CompressionStream === 'undefined') return null;
    try {
      const cs = new CompressionStream('deflate'), w = cs.writable.getWriter(); w.write(u8); w.close();
      return new Uint8Array(await new Response(cs.readable).arrayBuffer());
    } catch (e) { return null; }
  }

  function utf16(s) {
    let h = 'FEFF';
    for (let i = 0; i < s.length; i++) h += s.charCodeAt(i).toString(16).padStart(4, '0');
    return '<' + h + '>';
  }

  /* Objetos PDF: cada entrada é texto ou {dict, stream} */
  function Documento() {
    const objs = [];
    const add = o => objs.push(o);
    const build = async () => {
      const partes = [enc.encode('%PDF-1.7\n%\xE2\xE3\xCF\xD3\n')], offs = [];
      let pos = partes[0].length;
      for (let i = 0; i < objs.length; i++) {
        offs.push(pos);
        let o = objs[i], bytes;
        if (typeof o === 'string') bytes = enc.encode(`${i + 1} 0 obj\n${o}\nendobj\n`);
        else {
          let dados = o.stream, filtro = '';
          const z = o.raw ? null : await deflate(dados);
          if (z && z.length < dados.length) { dados = z; filtro = ' /Filter /FlateDecode'; }
          const cab = enc.encode(`${i + 1} 0 obj\n<< ${o.dict || ''} /Length ${dados.length}${filtro} >>\nstream\n`), fim = enc.encode('\nendstream\nendobj\n');
          bytes = new Uint8Array(cab.length + dados.length + fim.length); bytes.set(cab); bytes.set(dados, cab.length); bytes.set(fim, cab.length + dados.length);
        }
        partes.push(bytes); pos += bytes.length;
      }
      let xref = `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n`;
      for (const o of offs) xref += String(o).padStart(10, '0') + ' 00000 n \n';
      xref += `trailer\n<< /Size ${objs.length + 1} /Root 1 0 R /Info 2 0 R >>\nstartxref\n${pos}\n%%EOF\n`;
      partes.push(enc.encode(xref));
      return new Blob(partes, {type: 'application/pdf'});
    };
    return {objs, add, build};
  }

  function objFonte(doc, f, nome) {
    const sc = 1000 / f.upem;
    const ff = doc.add({dict: `/Length1 ${f.buf.byteLength}`, stream: new Uint8Array(f.buf)});
    const fd = doc.add(`<< /Type /FontDescriptor /FontName /${nome} /Flags 32 /FontBBox [${f.bbox.map(v => Math.round(v * sc)).join(' ')}] /ItalicAngle 0 /Ascent ${Math.round(f.asc * sc)} /Descent ${Math.round(f.desc * sc)} /CapHeight ${Math.round(f.capHeight * sc)} /StemV 80 /FontFile2 ${ff} 0 R >>`);
    const ws = []; for (let g = 0; g < f.nglyphs; g++) ws.push(Math.round(f.adv(g) * sc));
    const pares = []; f.map.forEach((g, cp) => { if (cp <= 0xFFFF) pares.push([g, cp]); });
    let tu = '/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def /CMapName /Adobe-Identity-UCS def /CMapType 2 def 1 begincodespacerange <0000> <FFFF> endcodespacerange\n';
    for (let i = 0; i < pares.length; i += 100) {
      const b = pares.slice(i, i + 100);
      tu += `${b.length} beginbfchar\n` + b.map(([g, cp]) => `<${g.toString(16).padStart(4, '0')}> <${cp.toString(16).padStart(4, '0')}>`).join('\n') + '\nendbfchar\n';
    }
    tu += 'endcmap CMapName currentdict /CMap defineresource pop end end';
    const tuo = doc.add({stream: enc.encode(tu)});
    const cid = doc.add(`<< /Type /Font /Subtype /CIDFontType2 /BaseFont /${nome} /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor ${fd} 0 R /DW 1000 /W [0 [${ws.join(' ')}]] /CIDToGIDMap /Identity >>`);
    return doc.add(`<< /Type /Font /Subtype /Type0 /BaseFont /${nome} /Encoding /Identity-H /DescendantFonts [${cid} 0 R] /ToUnicode ${tuo} 0 R >>`);
  }

  /* Relatório em folha A4, com os blocos da plataforma: {titulo, subtitulo, cabecalho, lang, blocos}
     blocos: {tipo:'aneis', itens:[{rotulo, grande, unidade, frac, ok, sub}]} | {tipo:'seccao', rotulo} | {tipo:'empilhada', partes:[{nome, valor, texto, cor}]}
             | {tipo:'barras', itens:[{nome, valor, texto}]} | {tipo:'texto', texto} */
  async function relatorio(op) {
    const [a4, a7, d4, d7, logo] = await Promise.all(['fonts/pdf/aileron-400.ttf', 'fonts/pdf/aileron-700.ttf', 'fonts/pdf/dejavu-400.ttf', 'fonts/pdf/dejavu-700.ttf', 'pdf/logotipo.json'].map(recurso));
    const F = {reg: [fonte(a4), fonte(d4)], neg: [fonte(a7), fonte(d7)]};
    const ids = new Map([[F.reg[0], 1], [F.neg[0], 2], [F.reg[1], 3], [F.neg[1], 4]]);
    const [W, H] = A4, mE = 18 * MM, mT = 16 * MM, mB = 15 * MM, larg = W - 2 * mE;
    const alturaLogo = 5.2 * MM, s = alturaLogo / logo.altura, yLogo = H - mT - alturaLogo, yRegua = yLogo - 3 * MM, yRodape = mB + 6 * MM, yMin = yRodape + 5 * MM;
    const cab = op.cabecalho || '', rod = op.rodape || 'poli.living', paginas = [];
    let corpo = '', y = 0;
    const cor = (c) => c === 'laranja' ? LARANJA : c === 'turquesa' ? TURQUESA : c === 'cinza' ? TRILHO : c === 'aco' ? STEEL : INK;
    const nova = () => {
      corpo = `q ${n3(s)} 0 0 ${n3(-s)} ${n3(mE)} ${n3(yLogo + alturaLogo)} cm ${logo.ops} Q\n`;
      if (cab) corpo += texto(W - mE - largura(cab, F.reg, 8.5), yLogo + 1.2 * MM, cab, F.reg, 8.5, MUTED, ids);
      corpo += `${INK} RG 0.5 w ${n3(mE)} ${n3(yRegua)} m ${n3(W - mE)} ${n3(yRegua)} l S\n`;
      y = yRegua - 12 * MM;
    };
    const quebra = alt => { if (y - alt < yMin && y < yRegua - 12 * MM) { paginas.push(corpo); nova(); } };
    const paragrafo = (t, fontes, tam, ent, c, x = mE, w = larg) => { const ls = linhas(t, fontes, tam, w); quebra(ls.length * ent); for (const l of ls) { corpo += texto(x, y, l, fontes, tam, c, ids); y -= ent; } };
    const rotulo = (t, x, yy, c = MUTED) => texto(x, yy, t.toUpperCase(), F.neg, 7, c, ids, 0.6);
    nova();
    paragrafo(op.titulo, F.neg, 22, 27, INK);
    if (op.subtitulo) { y -= 1; paragrafo(op.subtitulo, F.reg, 10, 14, MUTED); }
    y -= 8 * MM;
    for (const b of op.blocos || []) {
      if (b.tipo === 'aneis') {
        const n = b.itens.length, gap = 4 * MM, cw = (larg - gap * (n - 1)) / n, ch = 44 * MM, r = 11 * MM, esp = 2.2 * MM;
        quebra(ch);
        b.itens.forEach((it, k) => {
          const x = mE + k * (cw + gap), topo = y, cx = x + cw / 2, cy = topo - 9 * MM - r;
          corpo += `${LINHA} G 0.5 w ${n3(x)} ${n3(topo - ch)} ${n3(cw)} ${n3(ch)} re S\n`;
          corpo += rotulo(it.rotulo, cx - largura(it.rotulo.toUpperCase(), F.neg, 7, 0.6) / 2, topo - 5.5 * MM);
          corpo += `${TRILHO} RG ${n3(esp)} w 1 J ${arco(cx, cy, r, 1)} S\n`;
          corpo += `${it.ok ? TURQUESA : LARANJA} RG ${n3(esp)} w 1 J ${arco(cx, cy, r, it.frac)} S\n`;
          const g = String(it.grande), gw = largura(g, F.neg, 17);
          corpo += texto(cx - gw / 2, cy - (it.unidade ? 1 : 6), g, F.neg, 17, INK, ids);
          if (it.unidade) corpo += texto(cx - largura(it.unidade, F.reg, 7.5) / 2, cy - 11, it.unidade, F.reg, 7.5, MUTED, ids);
          if (it.sub) { let yy = cy - r - 5 * MM; for (const l of linhas(it.sub, F.reg, 8, cw - 6 * MM).slice(0, 2)) { corpo += texto(cx - largura(l, F.reg, 8) / 2, yy, l, F.reg, 8, MUTED, ids); yy -= 10.5; } }
        });
        y -= ch + 7 * MM;
      } else if (b.tipo === 'seccao') {
        quebra(12 * MM);
        corpo += rotulo(b.rotulo, mE, y);
        y -= 6.5 * MM;
      } else if (b.tipo === 'empilhada') {
        const total = b.partes.reduce((a, p) => a + p.valor, 0) || 1, h = 4.5 * MM;
        quebra(h + 12 * MM);
        let x = mE;
        corpo += `${TRILHO} rg ${n3(mE)} ${n3(y - h)} ${n3(larg)} ${n3(h)} re f\n`;
        for (const p of b.partes) { const w = larg * p.valor / total; corpo += `${cor(p.cor)} rg ${n3(x)} ${n3(y - h)} ${n3(w)} ${n3(h)} re f\n`; x += w; }
        y -= h + 5 * MM; x = mE;
        for (const p of b.partes) {
          corpo += `${cor(p.cor)} rg ${n3(x)} ${n3(y - 1)} 6 6 re f\n`;
          const t = `${p.nome}  ${p.texto}`; corpo += texto(x + 10, y, t, F.reg, 9, STEEL, ids); x += 10 + largura(t, F.reg, 9) + 7 * MM;
        }
        y -= 9 * MM;
      } else if (b.tipo === 'barras') {
        const max = Math.max(...b.itens.map(i => i.valor), 1e-9), lw = 34 * MM, vw = 24 * MM, bw = larg - lw - vw - 6 * MM, h = 3.2 * MM, ent = 8 * MM;
        quebra(b.itens.length * ent + 4 * MM);
        for (const it of b.itens) {
          corpo += texto(mE, y - h + 1.5, it.nome, F.reg, 9, STEEL, ids);
          corpo += `${TRILHO} rg ${n3(mE + lw)} ${n3(y - h)} ${n3(bw)} ${n3(h)} re f ${cor(it.cor)} rg ${n3(mE + lw)} ${n3(y - h)} ${n3(bw * it.valor / max)} ${n3(h)} re f\n`;
          corpo += texto(W - mE - largura(it.texto, F.neg, 9), y - h + 1.5, it.texto, F.neg, 9, INK, ids);
          y -= ent;
        }
        y -= 4 * MM;
      } else if (b.tipo === 'texto') {
        if (b.texto) { paragrafo(b.texto, F.reg, 10.5, 15.5, INK); y -= 6; }
      }
    }
    paginas.push(corpo);
    const doc = Documento();
    doc.add(''); doc.add(''); doc.add('');            /* catálogo, info e páginas: preenchidos no fim */
    const fontes = [objFonte(doc, F.reg[0], 'Aileron-Regular'), objFonte(doc, F.neg[0], 'Aileron-Bold'), objFonte(doc, F.reg[1], 'DejaVuSans'), objFonte(doc, F.neg[1], 'DejaVuSans-Bold')];
    const recs = `<< /Font << ${fontes.map((n, i) => `/F${i + 1} ${n} 0 R`).join(' ')} >> /ProcSet [/PDF /Text] >>`;
    const refs = [];
    paginas.forEach((c, i) => {
      let p = c + `${LINHA} G 0.5 w ${n3(mE)} ${n3(yRodape)} m ${n3(W - mE)} ${n3(yRodape)} l S\n`;
      p += texto(mE, mB, rod, F.reg, 8.5, MUTED, ids);
      const num = `${i + 1} / ${paginas.length}`;
      p += texto(W - mE - largura(num, F.reg, 8.5), mB, num, F.reg, 8.5, MUTED, ids);
      const cs = doc.add({stream: enc.encode(p)});
      refs.push(doc.add(`<< /Type /Page /Parent 3 0 R /MediaBox [0 0 ${n3(W)} ${n3(H)}] /Resources ${recs} /Contents ${cs} 0 R >>`));
    });
    const d = new Date(), pad = v => String(v).padStart(2, '0');
    doc.objs[0] = `<< /Type /Catalog /Pages 3 0 R /Lang (${LANG[op.lang] || 'pt-PT'}) /ViewerPreferences << /DisplayDocTitle true >> >>`;
    doc.objs[1] = `<< /Title ${utf16(op.titulo)} /Author ${utf16('PoliLiving')} /Creator ${utf16('PoliLiving, plataforma')} /CreationDate (D:${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}${pad(d.getHours())}${pad(d.getMinutes())}${pad(d.getSeconds())}) >>`;
    doc.objs[2] = `<< /Type /Pages /Kids [${refs.map(r => r + ' 0 R').join(' ')}] /Count ${refs.length} >>`;
    return doc.build();
  }

  window.PoliPDF = {relatorio};
})();
