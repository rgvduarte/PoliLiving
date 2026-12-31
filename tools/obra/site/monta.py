# Monta docs/index.html (site público, 30 dez 2026): página corrida, tipo site, com a história da landing antiga, os filmes da apresentação
# e a secção dos parceiros copiada palavra por palavra de docs/landing.html (markup e CSS), para os logótipos e as ligações ficarem iguais.
import re, sys
L = open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', '..', '..', 'docs', 'landing.html'), encoding='utf-8').read()
i = L.find('<section class="quem"'); j = L.find('</section>', i) + len('</section>')
QUEM = L[i:j]
a = L.find('.quem{container:quem'); b = L.find('/* Fecho:', a)
CSS_QUEM = L[a:b].replace('.como + .quem{border-top:1px solid var(--line)} /* duas faixas de betão seguidas: o filete separa as duas ideias */\n', '')

CSS = r"""
:root{
  --surface:#ffffff;--concrete-100:#f1efeb;--concrete-300:#d8d5cf;--concrete-600:#8e8a84;
  --ink:#141414;--steel:#4c4b4b;--muted:#6a6866;--draft:rgba(20,20,20,.55);
  --orange:#cd500e;--orange-text:#b4460c;
  --line:rgba(20,20,20,.12);--line-strong:#141414;
  --space-1:4px;--space-2:8px;--space-3:12px;--space-4:16px;--space-6:24px;--space-8:32px;--space-12:48px;--space-16:64px;--space-24:96px;--space-32:128px;
  --font-sans:"Aileron","Helvetica Neue",Arial,sans-serif;
  --conteudo:1280px;
  --margem:max(var(--space-6),calc((100vw - var(--conteudo)) / 2),env(safe-area-inset-left),env(safe-area-inset-right));
  --topo:60px;
  --ease:cubic-bezier(.2,.7,.2,1);
  /* Escala de site, não de apresentação: título da capa até 84 px, títulos de secção até 48 px, corpo 17 a 19 px */
  --fs-display:clamp(46px,7.4vw,136px);
  --fs-h2:clamp(34px,4.6vw,74px);
  --fs-lead:clamp(18px,1.75vw,28px);
  --fs-lead-capa:clamp(19px,1.7vw,27px);
  --fs-p:clamp(16px,1.2vw,19px);
  --fs-s:15px;
  /* Vidro: branco translúcido com desfoque por trás; sem sombra nem gradiente, raio 0 */
  --vidro:rgba(255,255,255,.62);--vidro-escuro:rgba(20,20,20,.38);--desfoque:saturate(1.5) blur(20px);
}
/* Só há tema claro. Declara-se "light dark" para as extensões de modo escuro do Safari (que escurecem os sites sem modo escuro)
   deixarem a página como está; as cores são todas explícitas, por isso nada muda com o esquema do sistema */
:root{color-scheme:light dark}
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
/* Scroll por páginas inteiras (pedido do cliente de 30 dez 2026): cada secção ocupa o ecrã e o scroll encaixa nela. Obrigatório só
   nos ecrãs em que todas as secções cabem num ecrã (900 px de largura e 640 px de altura ou mais); nos outros, por proximidade,
   para nenhum conteúdo ficar escondido. Setas, PageUp/PageDown, Espaço, Home e End andam de página em página (JS) */
@media (min-width:900px) and (min-height:640px){html{scroll-snap-type:y mandatory}}
/* Telemóvel e tablet: o dedo passa de página em página (pedido do cliente de 30 dez 2026). Só os ecrãs largos e baixos ficam sem encaixe,
   porque aí as páginas podem ser mais altas do que o ecrã */
@media (max-width:899px){html{scroll-snap-type:y mandatory}}
@media (min-width:900px) and (max-height:639px){html{scroll-snap-type:none}}
.pagina{scroll-snap-align:start;scroll-snap-stop:always}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
/* Toque: sem zoom por toque duplo (dois toques seguidos na seta ampliavam a página no iPhone); o zoom com dois dedos continua */
body,body *{touch-action:manipulation}
body{margin:0;background:var(--surface);color:var(--ink);font-family:var(--font-sans);font-weight:400;font-size:var(--fs-p);line-height:1.5;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
h1,h2,h3{margin:0;font-weight:600;letter-spacing:-.025em;text-wrap:balance}
p{margin:0}
a{color:inherit}
img,video{display:block;max-width:100%}
button{font:inherit;color:inherit}
:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.inteira{white-space:nowrap}
.sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.saltar{position:absolute;left:var(--margem);top:-100px;z-index:20;padding:var(--space-3) var(--space-4);background:var(--surface);color:var(--ink);text-decoration:none}
.saltar:focus{top:var(--space-3)}

/* Botões: pílulas (o único raio do sistema). .botao cheio, .pilula contornado */
.botao,.pilula{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 1.35em;border-radius:999px;font-size:var(--fs-s);font-weight:600;line-height:1.1;text-decoration:none;white-space:nowrap;transition:background-color 150ms var(--ease),color 150ms var(--ease),border-color 150ms var(--ease)}
.botao{background:var(--ink);color:var(--surface);border:1px solid var(--ink)}
.pilula{background:transparent;color:var(--ink);border:1px solid var(--ink)}
.claro .botao{background:var(--surface);color:var(--ink);border-color:var(--surface)}
.claro .pilula{color:var(--surface);border-color:transparent;background:var(--vidro-escuro);-webkit-backdrop-filter:var(--desfoque);backdrop-filter:var(--desfoque)}
@media (hover:hover) and (pointer:fine){
  .botao:hover{background:#3a3836;border-color:#3a3836}
  .claro .botao:hover{background:var(--concrete-100);border-color:var(--concrete-100)}
  .pilula:hover{background:var(--concrete-100)}
  .claro .pilula:hover{background:rgba(20,20,20,.6)}
}

/* Barra do topo: vidro fixo, logótipo, ligações e o botão */
.topo{position:fixed;inset:0 0 auto;z-index:10;display:flex;align-items:center;gap:var(--space-6);height:var(--topo);padding:0 var(--margem);background:var(--vidro);-webkit-backdrop-filter:var(--desfoque);backdrop-filter:var(--desfoque);border-bottom:1px solid var(--line)}
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){.topo{background:rgba(255,255,255,.94)}}
.marca{display:inline-flex;align-items:center;min-height:44px;font-size:22px;line-height:1;letter-spacing:-.01em;color:var(--ink);text-decoration:none;white-space:nowrap}
.marca::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;background:url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22%3E%3Crect x=%220%22 y=%2222%22 width=%2278%22 height=%2278%22 fill=%22%23cd500e%22/%3E%3Cpath fill=%22%23141414%22 fill-rule=%22evenodd%22 d=%22M22 0h78v78H22zM30 8v62h62V8z%22/%3E%3C/svg%3E") no-repeat center/contain}
.marca b{font-weight:700}
.marca span{font-weight:400}
.topo nav{display:none;margin-left:auto}
.topo nav ul{display:flex;gap:var(--space-2);margin:0;padding:0;list-style:none}
.topo nav a{display:inline-flex;align-items:center;min-height:44px;padding:0 var(--space-3);font-size:var(--fs-s);font-weight:600;color:var(--steel);text-decoration:none;transition:color 150ms var(--ease)}
.topo nav a:hover,.topo nav a[aria-current]{color:var(--ink)}
.topo .botao{margin-left:auto;min-height:38px;padding:0 1.1em;font-size:14px}
@media (min-width:900px){.topo nav{display:block}.topo .botao{margin-left:0}}

/* Capa: o ciclo com vida em ecrã inteiro e o texto num cartão de vidro escuro, em baixo à esquerda */
.capa{position:relative;min-height:100svh;display:flex;align-items:flex-end;color:var(--surface);background:#0f1a2a}
@media (min-width:900px) and (min-height:640px){.capa,.bloco,.como,.quem{height:100svh;min-height:0}.como,.quem{display:flex;flex-direction:column;justify-content:center}.quem{overflow:hidden}}
.capa .fundo{position:absolute;inset:0;overflow:hidden}
.capa video,.capa img{width:100%;height:100%;object-fit:cover;object-position:62% 50%}
.capa .texto{position:relative;z-index:1;max-width:min(60%,calc(100% - 2 * var(--margem)));margin:calc(var(--topo) + var(--space-12)) var(--margem) var(--space-16)}
.capa h1{font-size:var(--fs-display);line-height:.98;letter-spacing:-.035em}
.capa .lead{margin-top:var(--space-6);font-size:var(--fs-lead-capa);line-height:1.35;max-width:30ch}
@media (max-width:899px){.capa .texto{max-width:calc(100% - 2 * var(--margem));margin-bottom:var(--space-12)}}
@media (max-width:699px) and (orientation:portrait){
  .bloco.plataforma .media{aspect-ratio:4 / 5}
  .bloco.plataforma .media video,.bloco.plataforma .media img{object-position:center top}
}
.botoes{display:flex;flex-wrap:wrap;gap:var(--space-3);margin-top:var(--space-6)}
.capa .nota{position:absolute;right:var(--margem);bottom:var(--space-4);z-index:1;font-size:13px;color:rgba(255,255,255,.78)}

/* Blocos: o filme é o fundo da página inteira (pedido do cliente de 30 dez 2026: "mais enquadrada no fundo do site", sem
   quadrados). O texto assenta numa zona calma da imagem, escolhida por bloco (.tl topo esquerdo, .ml meio esquerdo, .bl baixo
   esquerdo, .mr meio direito) e na cor que a zona pede (.claro = branco). No bloco das plantas o fundo da imagem é liso, por isso o
   filme fica contido à direita sobre a mesma cor e parece parte da página. Nos ecrãs estreitos, o filme vai de borda a borda em
   cima e o texto fica por baixo, no papel */
.bloco{position:relative;min-height:100svh;display:flex;align-items:center;padding:calc(var(--topo) + var(--space-8)) var(--margem) var(--space-12);background:var(--concrete-100)}
.bloco .media{position:absolute;inset:0;margin:0;overflow:hidden;background:inherit}
.bloco .media video,.bloco .media img{width:100%;height:100%;object-fit:cover}
.bloco .texto{position:relative;z-index:1;max-width:46%;opacity:0;transform:translateY(12px);transition:opacity 700ms var(--ease),transform 700ms var(--ease)}
.bloco.visto .texto,.bloco .texto:focus-within{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.bloco .texto{opacity:1;transform:none;transition:none}}
.bloco h2{font-size:var(--fs-h2);line-height:1.05}
.bloco .lead{margin-top:var(--space-5,20px);font-size:var(--fs-lead);line-height:1.4;max-width:30ch}
.bloco .nota{margin-top:var(--space-4);font-size:var(--fs-p);opacity:.8}
.bloco .botoes{margin-top:var(--space-6)}
.bloco.claro{color:var(--surface)}
.bloco.tl{align-items:flex-start}
.bloco.bl{align-items:flex-end}
.bloco.mr{justify-content:flex-end}
.bloco.tr{align-items:flex-start;justify-content:flex-end}
.bloco.br{align-items:flex-end;justify-content:flex-end}
.bloco.bairro .texto{max-width:34%}
.bloco.plataforma .media video,.bloco.plataforma .media img{object-position:left center}
.bloco.plataforma{padding-top:calc(var(--topo) + var(--space-4))}
.bloco.plataforma .texto{max-width:48%;--fs-h2:clamp(30px,3.9vw,56px)}
.bloco.plataforma .lead{max-width:none;font-size:clamp(17px,1.5vw,22px)}
.bloco.plataforma .nota{position:absolute;right:0;top:calc(100svh - var(--topo) - var(--space-8) - 2em);width:max-content}
/* Meia página: texto à esquerda sobre o papel, filme a ocupar a metade direita de alto a baixo, até às bordas (sem moldura).
   Para as imagens sem zona calma para o texto */
.bloco.meia{display:grid;grid-template-columns:minmax(0,42%) minmax(0,1fr);padding:0;background:var(--concrete-100);color:var(--ink)}
.bloco.meia .media{position:relative;grid-column:2;height:100%}
.bloco.meia .texto{grid-column:1;grid-row:1;align-self:center;max-width:none;padding:calc(var(--topo) + var(--space-8)) var(--space-12) var(--space-12) var(--margem)}
.bloco.meia .repetir{right:var(--space-6)}
.bloco.cobertura .media video,.bloco.cobertura .media img{object-position:left center}
.bloco.cobertura .texto{max-width:40%}
.bloco.plantas{background:#d9d5d2;color:var(--ink)} /* a cor do fundo do filme das plantas, medida nos cantos da imagem */
.bloco.plantas .media{left:28%}
.bloco.plantas .media video,.bloco.plantas .media img{object-fit:contain;object-position:right center}
@media (max-width:899px){
  .bloco{flex-direction:column;align-items:stretch;justify-content:center;padding:var(--topo) 0 var(--space-12);background:var(--surface)} /* centrado na altura: no iPad ao alto sobra ecrã */
  /* A caixa do filme vai de borda a borda, com a proporção do filme, nunca limitada pela altura (no iPad ao alto a limitação
     encolhia a caixa e deixava-a encostada à esquerda). Até 699 px, a plataforma usa o filme ao alto (4:5); as plantas ficam com o filme largo */
  .bloco .media{position:relative;inset:auto;width:100%;aspect-ratio:16 / 9;max-height:none;background:var(--concrete-100)}
  .bloco.plantas .media{left:auto;background:#d9d5d2}
  .bloco.plantas .media video,.bloco.plantas .media img{object-fit:contain;object-position:center}
  .bloco.plataforma .media video,.bloco.plataforma .media img{object-position:center}
  .como{display:flex;flex-direction:column;justify-content:center}
  .bloco.meia{display:flex}
  .bloco.meia .media{height:auto}
  .bloco.meia .texto{padding:0}
  /* As posições e larguras por bloco são só do ecrã largo */
  .bloco.tl,.bloco.bl,.bloco.tr,.bloco.br,.bloco.mr{align-items:stretch;justify-content:center}
  .bloco.cobertura .texto,.bloco.bairro .texto,.bloco.plataforma .texto{max-width:none}
  .bloco.plataforma{padding-top:var(--topo)}
  .bloco.plataforma .nota{position:static;width:auto}
  .bloco.cobertura .media video,.bloco.cobertura .media img{object-position:center}
  .bloco .texto{max-width:none;margin:var(--space-8) var(--margem) 0;color:var(--ink);--fs-h2:clamp(32px,5.5vw,56px);--fs-lead:clamp(18px,2.3vw,24px)} /* no iPad ao alto o tipo cresce com a largura */
  .bloco .lead{color:var(--steel)}
  .bloco .nota{opacity:1;color:var(--muted)}
  .bloco.claro{color:var(--ink)}
}
/* Repetir o filme: pílula pequena sobre a imagem, só depois de o filme acabar */
.repetir{position:absolute;right:var(--margem);bottom:var(--space-6);z-index:2;display:none;align-items:center;min-height:36px;padding:0 1em;border:0;border-radius:999px;background:var(--vidro);-webkit-backdrop-filter:var(--desfoque);backdrop-filter:var(--desfoque);color:var(--ink);font-size:14px;font-weight:600;cursor:pointer}
.media.acabou .repetir{display:inline-flex}

/* Setas no ecrã (pedido do cliente de 30 dez 2026, para o telemóvel): duas pílulas de vidro fixas em baixo à direita, andam de página
   em página. Só em ecrãs estreitos ou de toque; a de cima some na capa e a de baixo na última página */
.setas{position:fixed;right:max(var(--space-4),env(safe-area-inset-right));bottom:max(var(--space-4),env(safe-area-inset-bottom));z-index:9;display:none;flex-direction:column;gap:var(--space-2)}
@media (max-width:899px),(pointer:coarse){.setas{display:flex}}
.setas button{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;padding:0;border:1px solid var(--line);border-radius:999px;background:var(--vidro);-webkit-backdrop-filter:var(--desfoque);backdrop-filter:var(--desfoque);color:var(--ink);cursor:pointer;transition:opacity 200ms var(--ease),visibility 200ms}
.setas button svg{display:block;width:18px;height:18px}
.setas button[hidden]{display:inline-flex;opacity:0;visibility:hidden;pointer-events:none}
/* Chave na mão: três passos */
.como{min-height:100svh;padding:calc(var(--topo) + var(--space-12)) var(--margem) var(--space-12);background:var(--concrete-100);border-top:1px solid var(--line)}
.como h2{font-size:var(--fs-h2);line-height:1.05;text-align:center}
.como ul{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--space-6);margin:var(--space-8) 0 0;padding:0;list-style:none}
.como li{padding:var(--space-6) 0 0;border-top:1px solid var(--line-strong)}
.como h3{font-size:clamp(20px,1.6vw,26px);line-height:1.3}
.como p{margin-top:var(--space-2);font-size:var(--fs-p);line-height:1.5;color:var(--steel);max-width:30ch}
@media (min-width:900px){.como ul{grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--space-12)}.como h2{text-align:start}}

/* Parceiros: copiado da landing (ver monta.py) */
""" + CSS_QUEM + r"""
.quem{border-top:1px solid var(--line);min-height:100svh;padding-top:calc(var(--topo) + var(--space-12))}

/* Fecho e rodapé */
.fim{display:flex;flex-direction:column;min-height:100svh}
/* Fecho: o mesmo ciclo com vida da capa, por trás do título e dos botões (pedido do cliente de 30 dez 2026) */
.fecho{position:relative;flex:1;display:flex;flex-direction:column;justify-content:center;min-height:60svh;padding:calc(var(--topo) + var(--space-16)) var(--margem) var(--space-16);text-align:center;color:var(--surface);background:#0f1a2a}
.fecho .fundo{position:absolute;inset:0;overflow:hidden}
.fecho video{width:100%;height:100%;object-fit:cover;object-position:62% 50%}
.fecho h2,.fecho .botoes{position:relative;z-index:1}
.fecho h2{font-size:var(--fs-h2);line-height:1.05}
.fecho .botoes{justify-content:center}
.rodape{scroll-snap-align:end;padding:var(--space-16) var(--margem) max(var(--space-8),env(safe-area-inset-bottom));background:var(--concrete-100);color:var(--steel);font-size:15px;line-height:1.5;border-top:1px solid var(--line)}
.rodape-grelha{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--space-8)}
.rodape .coluna{display:flex;flex-direction:column;align-items:flex-start}
.rodape .marca{font-size:28px}
.rodape p,.rodape address{margin:0 0 var(--space-1);font-style:normal}
.rodape .origem{margin-top:var(--space-2)}
.rodape .rotulo{margin:0 0 var(--space-2);font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.rodape a{color:var(--ink)}
.rodape .legal{margin-top:var(--space-2);font-size:14px}
.acoes{display:flex;flex-direction:column;align-items:flex-start;gap:var(--space-3);margin-top:var(--space-4)}
@media (min-width:900px){.rodape-grelha{grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) minmax(0,1fr);gap:var(--space-16)}}
@media (max-width:899px){.como,.quem{padding-top:calc(var(--topo) + var(--space-8));padding-bottom:var(--space-12)}}
"""

def bloco(id, titulo, lead, nota, media, classe='', botoes='', alt=''):
    # só a plataforma tem filme ao alto; as plantas usam o filme largo em todos os ecrãs (não há plantas-m.mp4: com ele em falta, o passo ficava vazio no telemóvel, 31 dez 2026)
    alto = f' data-alto="media/{media}-m.mp4" data-alto-poster="media/{media}-m.webp"' if media in ('plataforma',) else ''
    v = f'<video muted playsinline preload="metadata" poster="media/{media}-inicio.webp" data-largo="media/{media}.mp4" data-largo-poster="media/{media}-inicio.webp"{alto} data-still="media/{media}.webp" aria-label="{alt}"><source src="media/{media}.mp4" type="video/mp4"></video><button class="repetir" type="button">Repetir</button>'
    return f'''
  <section class="bloco pagina {classe}" id="{id}" aria-labelledby="t-{id}">
    <figure class="media">{v}</figure>
    <div class="texto">
      <h2 id="t-{id}">{titulo}</h2>
      <p class="lead">{lead}</p>
      {f'<p class="nota">{nota}</p>' if nota else ''}
      {f'<div class="botoes">{botoes}</div>' if botoes else ''}
    </div>
  </section>'''

MAIL = 'mailto:info@poliune.pt?subject=PoliLiving%3A%20pedido%20de%20apresenta%C3%A7%C3%A3o'
HTML = f'''<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>PoliLiving. Habitação acessível para o seu município.</title>
<meta name="description" content="Habitação acessível para o seu município. Edifício-tipo pré-fabricado, pronto a habitar, com plataforma de gestão incluída.">
<link rel="canonical" href="https://poli.living/">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_PT">
<meta property="og:url" content="https://poli.living/">
<meta property="og:site_name" content="PoliLiving">
<meta property="og:title" content="PoliLiving. Acessível. Inteligente. Para durar.">
<meta property="og:description" content="Habitação para o seu município. Pronta a habitar.">
<meta property="og:image" content="https://poli.living/partilha.jpg?v=20261230">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="O edifício de quatro pisos ao anoitecer, com as casas acesas.">
<meta name="twitter:card" content="summary_large_image">
<meta name="referrer" content="no-referrer">
<meta name="format-detection" content="telephone=no">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="fonts/Aileron-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/Aileron-400.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{{font-family:"Aileron";src:url(fonts/Aileron-400.woff2) format("woff2");font-weight:400;font-style:normal;font-display:swap}}
@font-face{{font-family:"Aileron";src:url(fonts/Aileron-600.woff2) format("woff2");font-weight:600;font-style:normal;font-display:swap}}
@font-face{{font-family:"Aileron";src:url(fonts/Aileron-700.woff2) format("woff2");font-weight:700;font-style:normal;font-display:swap}}
{CSS}</style>
</head>
<body>
<a class="saltar" href="#principal">Saltar para o conteúdo</a>
<header class="topo">
  <a class="marca" href="#inicio" aria-label="PoliLiving, início"><b>Poli</b><span>Living</span></a>
  <nav aria-label="Secções">
    <ul>
      <li><a href="#fabrica">O edifício</a></li>
      <li><a href="#casas">As casas</a></li>
      <li><a href="#plataforma">Plataforma</a></li>
      <li><a href="#parceiros">Parceiros</a></li>
      <li><a href="#contactos">Contactos</a></li>
    </ul>
  </nav>
  <a class="botao" href="{MAIL}">Pedir apresentação</a>
</header>
<main id="principal">
  <section class="capa claro pagina" id="inicio" aria-labelledby="t-capa">
    <div class="fundo" aria-hidden="true">
      <video autoplay muted loop playsinline preload="auto" poster="media/capa.webp" data-alto="media/capa-vida-m.mp4" data-alto-poster="media/capa-m.webp"><source src="media/capa-vida.mp4" type="video/mp4"></video>
    </div>
    <div class="texto">
      <h1 id="t-capa">Acessível. Inteligente. Para&nbsp;durar.</h1>
      <p class="lead">Habitação para o seu município. Pronta a habitar.</p>
      <div class="botoes">
        <a class="botao" href="{MAIL}">Pedir apresentação</a>
        <a class="pilula" href="plataforma.html?perfil=administrador#edificio">Experimentar a plataforma</a>
      </div>
    </div>
    <p class="nota">Envolvente e mobiliário indicativos.</p>
  </section>
{bloco('fabrica', 'Feito em fábrica.', 'Lajes e paredes pré-fabricadas. Menos tempo em obra, custo controlado.', '', 'construcao', 'tl', alt='A obra do princípio ao fim: terreno, núcleo, paredes pré-fabricadas, lajes, fachada e guardas das varandas, com a grua ao lado.')}
{bloco('casas', 'Quatro casas por piso.', 'No piso tipo, dois T1 e dois T2, prontos a habitar.', 'Projeto-tipo, adaptado a cada terreno.', 'plantas', 'ml plantas', alt='Dois pisos vistos de cima, com quatro casas cada um, coloridas por tipologia.')}
{bloco('casa', 'Uma casa onde apetece viver.', 'Luz natural e materiais que se lavam e se repõem depressa.', 'Acabamentos de referência. Mobiliário indicativo.', 'sala', 'ml', alt='Sala pronta, com pavimento claro, paredes brancas e duas portas de sacada ao fundo.')}
{bloco('eficiente', 'Eficiente de raiz.', 'Isolamento e ventilação mecânica. O sol da cobertura é de todas as casas.', 'Disposição dos painéis indicativa.', 'cobertura', 'mr cobertura', alt='Cobertura vista de cima, com painéis solares e rede de alumínio nos bordos.')}
{bloco('plataforma', 'Plataforma incluída.', 'Sensores no edifício, alertas e manutenção organizada. O aviso chega antes do problema.', '', 'plataforma', 'tr claro plataforma', '', alt='O edifício ao anoitecer com as leituras dos sensores escritas sobre ele.')}
{bloco('bairro', '<span class="inteira">Repete-se</span> onde for preciso.', 'Blocos iguais, lado a lado ou em fila. Custo e prazo conhecidos à partida.', 'Implantação indicativa.', 'bairro', 'br claro bairro', alt='Fileiras de blocos iguais ao anoitecer, vistas de cima, com as luzes acesas.')}
  <section class="como pagina" aria-labelledby="t-como">
    <h2 id="t-como">Chave na mão.</h2>
    <ul role="list">
      <li><h3>Construção</h3><p>Projeto-tipo, fabrico e montagem.</p></li>
      <li><h3>Casa pronta</h3><p>Cozinha montada, acabamentos duráveis e varanda.</p></li>
      <li><h3>Gestão</h3><p>Energia solar partilhada, sensores e plataforma.</p></li>
    </ul>
  </section>
{QUEM.replace('<section class="quem"', '<section class="quem pagina" id="parceiros"')}
</main>
<div class="fim pagina">
  <section class="fecho claro" aria-labelledby="t-fecho">
    <div class="fundo" aria-hidden="true">
      <video autoplay muted loop playsinline preload="metadata" poster="media/capa.webp" data-alto="media/capa-vida-m.mp4" data-alto-poster="media/capa-m.webp"><source src="media/capa-vida.mp4" type="video/mp4"></video>
    </div>
    <h2 id="t-fecho">Um edifício-tipo para o seu município.</h2>
    <div class="botoes">
      <a class="botao" href="{MAIL}">Pedir apresentação</a>
      <a class="pilula" href="plataforma.html">Ver a plataforma</a>
    </div>
  </section>
</div>
<footer class="rodape" id="contactos">
  <div class="rodape-grelha">
    <div class="coluna">
      <span class="marca"><b>Poli</b><span>Living</span></span>
      <p class="origem">Uma marca Poliune</p>
      <div class="acoes">
        <a class="pilula" href="tel:+351261856984">Ligar +351 261 856 984</a>
        <a class="pilula" href="mailto:info@poliune.pt">Escrever para info@poliune.pt</a>
      </div>
    </div>
    <div class="coluna">
      <h2 class="rotulo">Contactos</h2>
      <address>Poliune Solid Works, Lda.<br>Rua Luís Vaz de Camões 2, 2560-684 Torres Vedras</address>
      <a href="https://www.poliune.pt">www.poliune.pt</a>
      <a class="legal" href="legal.html">Informação legal e privacidade</a>
    </div>
    <div class="coluna">
      <h2 class="rotulo">Projeto</h2>
      <p>Habitação de renda acessível para Câmaras Municipais.</p>
      <p>2026</p>
    </div>
  </div>
</footer>
</div>
<div class="setas" aria-label="Páginas">
  <button type="button" id="seta-cima" aria-label="Página anterior" hidden><svg viewBox="0 0 18 18" aria-hidden="true"><path d="M3 11.5 9 5.5l6 6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
  <button type="button" id="seta-baixo" aria-label="Página seguinte"><svg viewBox="0 0 18 18" aria-hidden="true"><path d="M3 6.5l6 6 6-6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
</div>
<script>
(function(){{
  'use strict';
  var calmo = matchMedia('(prefers-reduced-motion: reduce)');
  /* Capa: no telemóvel ao alto, o ciclo ao alto */
  var alto = matchMedia('(max-width: 760px) and (orientation: portrait)');
  [].forEach.call(document.querySelectorAll('.capa video, .fecho video'), function(capa){{
    function escolher(){{
      var src = alto.matches ? capa.dataset.alto : 'media/capa-vida.mp4', fonte = capa.querySelector('source');
      capa.poster = alto.matches ? capa.dataset.altoPoster : 'media/capa.webp';
      if(fonte.getAttribute('src') !== src){{ fonte.setAttribute('src', src); capa.load(); if(!calmo.matches) capa.play().catch(function(){{}}); }}
    }}
    escolher(); alto.addEventListener('change', escolher);
    if(calmo.matches){{ capa.removeAttribute('autoplay'); capa.pause(); }}
  }});
  /* Plantas e plataforma: no telemóvel ao alto, a versão ao alto do filme */
  var alto2 = matchMedia('(max-width: 699px) and (orientation: portrait)');
  function escolherBlocos(){{
    [].forEach.call(document.querySelectorAll('.bloco video[data-alto]'), function(v){{
      var src = alto2.matches ? v.dataset.alto : v.dataset.largo, fonte = v.querySelector('source');
      if(fonte.getAttribute('src') !== src){{ v.poster = alto2.matches ? v.dataset.altoPoster : v.dataset.largoPoster; fonte.setAttribute('src', src); v.load(); v.parentNode.classList.remove('acabou'); }}
    }});
  }}
  escolherBlocos(); alto2.addEventListener('change', escolherBlocos);
  /* Filmes das secções: arrancam quando entram no ecrã, param quando saem, ficam na última imagem no fim; com menos movimento, só a imagem */
  var videos = [].slice.call(document.querySelectorAll('.bloco video'));
  videos.forEach(function(v){{
    var fig = v.parentNode, rep = fig.querySelector('.repetir');
    if(calmo.matches){{
      var im = document.createElement('img'); im.src = v.dataset.still; im.alt = v.getAttribute('aria-label') || ''; im.loading = 'lazy';
      fig.replaceChild(im, v); if(rep) rep.remove(); return;
    }}
    v.addEventListener('ended', function(){{ fig.classList.add('acabou'); }});
    if(rep) rep.addEventListener('click', function(){{ fig.classList.remove('acabou'); v.currentTime = 0; v.play().catch(function(){{}}); }});
  }});
  /* Sempre que uma página entra no ecrã (seta, teclado, roda ou dedo), o filme dela recomeça do princípio e acaba na última
     imagem; ao sair, para. Com menos movimento, só a imagem */
  if(!calmo.matches && 'IntersectionObserver' in window){{
    var vendo = new IntersectionObserver(function(es){{
      es.forEach(function(e){{
        var v = e.target, fig = v.parentNode;
        if(e.isIntersecting){{ fig.classList.remove('acabou'); try{{ v.currentTime = 0; }}catch(x){{}} v.play().catch(function(){{}}); }}
        else if(!v.paused) v.pause();
      }});
    }}, {{threshold: .6}});
    videos.forEach(function(v){{ vendo.observe(v); }});
  }}
  /* Teclado: setas, PageUp/PageDown, Espaço, Home e End andam de página em página */
  /* Quando a última página (fecho e rodapé) é mais alta que o ecrã, o fundo do documento conta como mais uma paragem, para as
     setas chegarem aos contactos */
  var paginas = [].slice.call(document.querySelectorAll('.pagina'));
  var modo = calmo.matches ? 'auto' : 'smooth';
  function fundoY(){{ return Math.max(0, document.documentElement.scrollHeight - innerHeight); }}
  function sobra(){{ return fundoY() - paginas[paginas.length - 1].offsetTop; }}
  function temFundo(){{ return sobra() > innerHeight * .6; }}
  function total(){{ return paginas.length + (temFundo() ? 1 : 0); }}
  function atual(){{
    if(scrollY >= fundoY() - 2) return total() - 1;
    var y = scrollY + innerHeight * .35, k = 0; paginas.forEach(function(p, i){{ if(p.offsetTop <= y) k = i; }}); return k;
  }}
  function irPara(k){{
    k = Math.max(0, Math.min(total() - 1, k));
    var alvo = k === paginas.length || (k === paginas.length - 1 && sobra() > 0) ? fundoY() : paginas[k].offsetTop;
    scrollTo({{top: alvo, behavior: modo}});
  }}
  document.addEventListener('keydown', function(e){{
    if(e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target; if(t && /^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(t.tagName) && e.key === ' ') return;
    var k = e.key;
    if(k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !e.shiftKey)) irPara(atual() + 1);
    else if(k === 'ArrowUp' || k === 'PageUp' || (k === ' ' && e.shiftKey)) irPara(atual() - 1);
    else if(k === 'Home') irPara(0);
    else if(k === 'End') irPara(total() - 1);
    else return;
    e.preventDefault();
  }});
  var sCima = document.getElementById('seta-cima'), sBaixo = document.getElementById('seta-baixo');
  if(sCima && sBaixo){{
    sCima.addEventListener('click', function(){{ irPara(atual() - 1); }});
    sBaixo.addEventListener('click', function(){{ irPara(atual() + 1); }});
    var marcar = function(){{ var k = atual(); sCima.hidden = k === 0; sBaixo.hidden = k >= total() - 1; }};
    addEventListener('scroll', marcar, {{passive: true}}); marcar();
  }}
  /* Texto de cada bloco entra quando o bloco está à vista */
  if('IntersectionObserver' in window){{
    var entra = new IntersectionObserver(function(es){{ es.forEach(function(e){{ if(e.isIntersecting) e.target.classList.add('visto'); }}); }}, {{threshold: .35}});
    [].forEach.call(document.querySelectorAll('.bloco'), function(b){{ entra.observe(b); }});
  }} else [].forEach.call(document.querySelectorAll('.bloco'), function(b){{ b.classList.add('visto'); }});
  /* Ligação da barra marcada conforme a secção à vista */
  var ligas = [].slice.call(document.querySelectorAll('.topo nav a'));
  if('IntersectionObserver' in window){{
    var alvo = new IntersectionObserver(function(es){{
      es.forEach(function(e){{ if(e.isIntersecting) ligas.forEach(function(a){{ if(a.getAttribute('href') === '#' + e.target.id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }}); }});
    }}, {{rootMargin: '-45% 0px -50% 0px'}});
    ligas.forEach(function(a){{ var s = document.querySelector(a.getAttribute('href')); if(s) alvo.observe(s); }});
  }}
}})();
</script>
</body>
</html>
'''
open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', '..', '..', 'docs', 'index.html'), 'w', encoding='utf-8').write(HTML)
print('escrito', len(HTML), 'bytes; parceiros', len(QUEM), 'bytes')
