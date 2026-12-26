/* Varrimento: node varre.js [LxA ...]   todos os ecrãs, todos os capítulos, e em cada um todos os pontos vistos de perto (NODE_PATH com playwright) */
const {chromium}=require('playwright'),srv=require('./srv');
const TODOS='375x667 375x553 390x844 390x664 440x956 440x794 667x375 844x390 466x678 466x560 890x626 626x890 626x767 744x1133 820x1180 1024x1366 1133x744 1180x820 1024x768 890x503 360x560 1366x1024 1280x720 1366x768 1440x900 1920x1080 3840x2160'.split(' ');
const quais=process.argv.slice(2).length?process.argv.slice(2):TODOS;
/* corre na página: devolve a lista do que está mal no estado atual */
function exame(){
 const mal=[],e=__obra.estado(),G=__obra.G,W=innerWidth,H=innerHeight,q=e.q,j=q.j,c=JSON.parse(document.getElementById('dados').textContent).capitulos[e.k],$=i=>document.getElementById(i);
 const ve=el=>{const s=getComputedStyle(el);return !el.hidden&&s.visibility==='visible'&&el.getClientRects().length>0};
 /* a caixa do que está mesmo escrito, e não a do elemento */
 const tinta=el=>{const g=document.createRange();g.selectNodeContents(el);const rs=[...g.getClientRects()].filter(r=>r.width>1&&r.height>1);if(!rs.length)return null;return {l:Math.min(...rs.map(r=>r.left)),r:Math.max(...rs.map(r=>r.right)),t:Math.min(...rs.map(r=>r.top)),b:Math.max(...rs.map(r=>r.bottom))}};
 const cx=r=>({l:r.left,r:r.right,t:r.top,b:r.bottom}),dentro=(a,b,f)=>a.l>=b.l-f&&a.r<=b.r+f&&a.t>=b.t-f&&a.b<=b.b+f,cruza=(a,b)=>a.l<b.r-1&&a.r>b.l+1&&a.t<b.b-1&&a.b>b.t+1,ar=a=>a&&[a.l,a.t,a.r,a.b].map(Math.round);
 const ecra={l:0,t:0,r:W,b:H},jan={l:j.x,t:j.y,r:j.x+j.w,b:j.y+j.h},curto=$('painel').classList.contains('curto');
 /* na capa o texto está por cima da imagem, em elementos próprios, e o painel está fora de vista */
 const M=c.cheia?{titulo:$('frente-titulo'),frase:document.querySelector('.frente .frase'),nota:document.querySelector('.frente .nota')}:{titulo:$('titulo'),frase:$('frase'),nota:$('nota')};
 const B={};['titulo','frase','nota'].forEach(i=>{if(ve(M[i])&&!M[i].classList.contains('sr'))B[i]=tinta(M[i])});
 if(c.cheia){['titulo','frase','nota'].forEach(i=>{if(!B[i])mal.push('capa sem '+i)});const l=document.querySelector('.frente .logo'),b=$('comecar').getBoundingClientRect();B.logo=tinta(l);B.comecar=cx(b);if(!ve($('comecar'))||b.width<43.9||b.height<43.9)mal.push('Começar escondido ou pequeno '+ar(cx(b)));const t=tinta($('comecar'));if(t.l<b.left+8||t.r>b.right-8)mal.push('Começar cortado');
  if([$('painel'),document.querySelector('.marca')].some(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return s.visibility==='visible'&&+s.opacity>.01&&r.right>1&&r.left<W-1&&r.top<H-1&&r.bottom>1}))mal.push('painel à vista na capa')}
 else if(ve(document.querySelector('.frente'))&&+getComputedStyle(document.querySelector('.frente')).opacity>.01)mal.push('texto da capa noutro capítulo');
 if(ve($('valores')))B.valores=tinta($('valores'));if(!c.cheia&&ve(document.querySelector('.marca')))B.logo=cx(document.querySelector('.marca').getBoundingClientRect());B.nav=cx($('nav').getBoundingClientRect());
 if(!c.cheia&&ve($('pontos'))&&$('pontos').children.length){const p=cx($('pontos').getBoundingClientRect());p.r=Math.min(p.r,W);B.pontos=p}
 for(const k in B)if(B[k]&&!dentro(B[k],ecra,.5))mal.push(k+' fora do ecrã '+ar(B[k]));
 const ks=Object.keys(B).filter(k=>B[k]);for(let a=0;a<ks.length;a++)for(let b=a+1;b<ks.length;b++)if(cruza(B[ks[a]],B[ks[b]]))mal.push(ks[a]+' sobre '+ks[b]+' '+ar(B[ks[a]])+' / '+ar(B[ks[b]]));
 if(!c.cheia)for(const k of ks)if(cruza(B[k],jan))mal.push(k+' tapa a imagem '+ar(B[k])+' / '+ar(jan));
 const pn=$('painel').getBoundingClientRect();if(!c.cheia&&cruza(cx(pn),jan))mal.push('painel tapa a janela da imagem '+ar(cx(pn))+' / '+ar(jan));
 if(document.documentElement.scrollWidth>W+1)mal.push('rolo horizontal');
 /* palavras partidas ou texto cortado */
 ['titulo','frase','nota'].forEach(i=>{const el=M[i];if(B[i]&&(el.scrollWidth>el.clientWidth+1))mal.push(i+' mais largo do que a caixa')});
 /* letra */
 const px=el=>parseFloat(getComputedStyle(el).fontSize),lado=Math.min(W,H),min=W>=1900?30*Math.min(W/1920,H/1080):15;
 if(B.frase&&px(M.frase)<min-.05)mal.push('frase com '+px(M.frase)+' px, mínimo '+min);
 const mn=W>=1900?20*Math.min(W/1920,H/1080):12;if(B.nota&&px(M.nota)<mn-.05)mal.push('nota com '+px(M.nota)+' px, mínimo '+mn);
 if(B.titulo&&B.frase&&px(M.titulo)<1.4*px(M.frase))mal.push('título sem contraste de escala '+px(M.titulo)+' / '+px(M.frase));
 /* contraste contra o branco; o da capa mede-se na imagem, em contraste.js */
 const lum=c=>{const v=c.match(/[\d.]+/g).slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
 if(!c.cheia)['titulo','frase','nota'].forEach(i=>{if(B[i]){const r=1.05/(lum(getComputedStyle($(i)).color)+.05);if(r<4.5)mal.push(i+' com contraste '+r.toFixed(1))}});
 [...document.querySelectorAll('.marca-i')].forEach(m=>{if(getComputedStyle(m).visibility==='hidden'||+getComputedStyle($('marcas')).opacity<.5)return;const r=m.getBoundingClientRect(),u=parseFloat(getComputedStyle(m,'::before').fontSize)*.7;if(r.left-u<jan.l||r.left+u>jan.r||r.top-u<jan.t||r.top+u>jan.b)mal.push('marca cortada '+m.i)});
 /* alvos */
 const botoes=c.cheia?[]:[...document.querySelectorAll('#pontos .pilula')],lig=c.cheia?null:document.querySelector('#pontos .ligacao');
 if(!c.cheia&&!c.folhas&&botoes.length!==(__obra.G.semPilulas&&c.prazo||__obra.G.corta[c.id]&&c.valores?0:c.pontos.length))mal.push('pílulas a mais ou a menos '+botoes.length);
 if(!!c.ligacao&&!lig&&!(__obra.G.corta[c.id]&&c.ligacao.descarregar))mal.push('sem a ligação');if(lig){const r=lig.getBoundingClientRect();if(!dentro(cx(r),ecra,.5)||!dentro(cx(r),cx(pn),.5)||r.height<43.9)mal.push('ligação escondida ou pequena '+ar(cx(r)));botoes.forEach(b=>{if(cruza(cx(b.getBoundingClientRect()),cx(r)))mal.push('ligação sobre a pílula '+b.textContent)})}
 [...botoes,$('ant'),$('abre'),$('seg')].forEach(b=>{const q=b.getBoundingClientRect(),z=getComputedStyle(b,'::after'),f=z.content!=='none'&&z.position==='absolute'?-2:0,r={width:q.width+f*(parseFloat(z.left)||0),height:q.height+f*(parseFloat(z.top)||0)};if(r.height<43.9||r.width<43.9)mal.push('alvo pequeno '+(b.id||b.textContent)+' '+Math.round(r.width)+'x'+Math.round(r.height))});
 botoes.forEach((b,i)=>{const r=cx(b.getBoundingClientRect());if(!dentro(r,ecra,.5))mal.push('pílula fora do ecrã '+b.textContent);if(!dentro(r,cx(pn),.5))mal.push('pílula fora do painel '+b.textContent);if(i===e.ponto&&!dentro(r,ecra,.5))mal.push('pílula aberta escondida '+b.textContent+' '+ar(r));const g=document.createRange();g.selectNodeContents(b);const t=g.getBoundingClientRect();if(t.left<r.l+3||t.right>r.r-3||t.height>r.b-r.t)mal.push('pílula cortada '+b.textContent)});
 /* imagem */
 /* um ponto pode ter a sua imagem, por cima da do capítulo */
 const pt=c.pontos[e.ponto],de=pt&&pt.de,D=JSON.parse(document.getElementById('dados').textContent),cd=de?D.soltas[de]||D.capitulos.find(x=>x.id===de):c,sobre=[...document.querySelectorAll('.cena:last-child .sobre')];
 if(!!de!==(sobre.length===1&&sobre[0].classList.contains('v')))mal.push('imagem do ponto '+(de||'nenhuma')+', planos por cima: '+sobre.length);
 const im=de?sobre[0]&&sobre[0].querySelector('.plano'):document.querySelector('.cena:last-child > .plano'),fi=im&&im.querySelector('img');
 if(!c.semImagem&&!im)mal.push('sem imagem');
 if(im&&!c.semImagem){const r=cx(im.getBoundingClientRect()),lg=r.r-r.l,al=r.b-r.t,fm=fi.naturalWidth<fi.naturalHeight,larga=cd.inteira&&cd.zona&&!fm;const parado=e.ponto<0||de||pt.semMarca&&!(fm?pt.vm:pt.v);
  if(!fi.naturalWidth||!fi.classList.contains('v'))mal.push('imagem por carregar');
  if(Math.abs(lg/al-fi.naturalWidth/fi.naturalHeight)>.01)mal.push('imagem deformada '+(lg/al).toFixed(3)+' em vez de '+(fi.naturalWidth/fi.naturalHeight).toFixed(3));
  /* um recorte (os ecrãs da plataforma): o que se mostra é a parte dentro do clip-path, toda na janela e a enchê-la num dos sentidos */
  const cl=(im.style.clipPath.match(/[\d.]+(?=%)/g)||[]).map(x=>x/100),rec=!!cd.recorte&&cl.length>0&&parado;if(cd.recorte&&!im.style.clipPath)mal.push('recorte sem corte');
  if(rec){const g=cl.length===4?cl:[cl[0],cl[1]??cl[0],cl[2]??cl[0],cl[3]??cl[1]??cl[0]],v={l:r.l+g[3]*lg,r:r.r-g[1]*lg,t:r.t+g[0]*al,b:r.b-g[2]*al};if(!dentro(v,jan,.6))mal.push('recorte cortado '+ar(v)+' / '+ar(jan));if(v.r-v.l<.6*j.w&&v.b-v.t<.8*j.h)mal.push('recorte pequeno '+ar(v)+' / '+ar(jan))}else
  if(larga||cd.inteira&&fm&&cd.zonaM&&parado){if(r.t<jan.t-.6&&al<j.h-.6)mal.push('imagem fora de sítio '+ar(r))}else
  if(cd.inteira&&parado){if(!dentro(r,jan,.6))mal.push('imagem inteira cortada '+ar(r)+' / '+ar(jan));if(lg<.6*j.w&&al<.9*j.h)mal.push('imagem inteira pequena '+ar(r))}
  else if(!cd.inteira&&!dentro(jan,r,.6))mal.push('margem fora da imagem '+ar(r)+' / '+ar(jan));
  else if(cd.inteira&&e.ponto>=0&&!(r.r-r.l>=j.w-.6||r.b-r.t>=j.h-.6))mal.push('de perto não enche '+ar(r));
  /* a zona da obra toda à vista */
  const z=c.prazo&&cd.zona&&!cd.imagemDe?c.zona:fm?cd.zonaM:cd.zona;if(c.prazo&&z&&de&&!cd.imagemDe){const b=cx(document.querySelector('.cena:last-child > .plano').getBoundingClientRect());if(Math.abs(b.l-r.l)+Math.abs(b.t-r.t)+Math.abs(b.r-r.r)>1)mal.push('o edifício muda de sítio com a fase '+ar(b)+' / '+ar(r))}if(z&&parado){const a={l:r.l+z[0]*lg,t:r.t+z[1]*al,r:r.l+z[2]*lg,b:r.t+z[3]*al},f=cd.id==='cobertura'?999:.02*j.w+2;if(larga){if(a.l<jan.l-.6||a.r>jan.r+.6||a.b>Math.max(jan.b,a.t+al)+.6)mal.push('ecrã da plataforma cortado '+ar(a)+' / '+ar(jan))}else if(!dentro(a,c.prazo||cd.imagemDe?{l:jan.l,r:jan.r,t:jan.t,b:jan.b+(c.valores?.26:.17)*j.h}:jan,f))mal.push('obra cortada '+ar(a)+' / '+ar(jan));
   /* na capa o texto não toca no edifício, e o edifício vê-se todo */
   if(c.cheia)for(const k of ks)if(cruza(B[k],a))mal.push(k+' sobre o edifício '+ar(B[k])+' / '+ar(a))}
  if(e.ponto>=0&&!de){const p=pt,m=fm,x=m&&p.xm!=null?p.xm:p.x,y=m&&p.ym!=null?p.ym:p.y;if(p.semMarca){}else if(x!=null){const X=r.l+x*lg,Y=r.t+y*al,f=8;if(X<jan.l+f||X>jan.r-f||Y<jan.t+f||Y>jan.b-f)mal.push('âncora fora da janela '+[X,Y].map(Math.round)+' / '+ar(jan));for(const k of ks)if(cruza(B[k],{l:X-12,r:X+12,t:Y-12,b:Y+12}))mal.push('âncora debaixo de '+k);
   const mk=document.querySelector('.marca-i.aberta');if(!mk)mal.push('sem marca');else{const g=mk.getBoundingClientRect();if(Math.hypot(g.left-X,g.top-Y)>1.5)mal.push('marca longe da âncora')}}}
  if(e.ponto<0){const M=[...document.querySelectorAll('.marca-i')].filter(ve).map(m=>m.getBoundingClientRect());for(const g of M)if(g.left>jan.l&&g.left<jan.r&&g.top>jan.t&&g.top<jan.b)for(const k of ks)if(cruza(B[k],{l:g.left-4,r:g.left+4,t:g.top-4,b:g.top+4}))mal.push('marca debaixo de '+k)}
  if(!cd.inteira&&(c.prazo?j.h+$V().height<.38*H||j.h<.25*H:al<.38*H))mal.push('imagem baixa '+Math.round(c.prazo?j.h:al))}
 function $V(){const v=document.querySelector('.visor.v');return v?v.getBoundingClientRect():{height:0}}
 const vs=document.querySelectorAll('.visor');if(vs.length!==(c.peca?1:0))mal.push('peças montadas: '+vs.length);
 if(c.peca&&vs.length){const V=vs[0],v=V.getBoundingClientRect(),a=cx(v);if(!dentro(a,ecra,.5))mal.push('visor fora '+ar(a));for(const k of ks)if(cruza(B[k],a))mal.push(k+' sobre o visor '+ar(B[k])+' / '+ar(a));if(!V.classList.contains('v'))mal.push('visor por mostrar');if(v.width*v.height<(c.prazo?.12:.4)*W*H)mal.push('visor pequeno '+ar(a));if(!V.children.length)mal.push('visor vazio');else mal.push(...({plantas:plantas,parceiros:parceiros,prazo:prazo})[c.peca](V,a))}
 /* os parceiros: as sete entidades e os seis papéis, inteiros, sem se tocarem, com letra legível e ligações que se tocam bem */
 function parceiros(V,a){const m=[],L=[...V.querySelectorAll('.pc-lista svg')].map(x=>cx(x.getBoundingClientRect())),P=[...V.querySelectorAll('.pc-papel')],T=P.map(tinta),A=[...V.querySelectorAll('a')];
  if(L.length!==8||P.length!==6||A.length!==7)m.push('parceiros: '+[L.length,P.length,A.length]);L.concat(T).forEach(x=>{if(!x||!dentro(x,a,-4))m.push('parceiro cortado '+ar(x))});
  const X=L.concat(T);X.forEach((x,i)=>X.slice(i+1).forEach(y=>{if(cruza(x,y))m.push('parceiros cruzados '+ar(x)+' / '+ar(y))}));
  if(P.some(x=>px(x)<12))m.push('papel com letra pequena');A.forEach(x=>{const q=x.getBoundingClientRect(),z=getComputedStyle(x,'::after'),f=z.content!=='none'&&z.position==='absolute'?1:0,r={width:q.width-f*((parseFloat(z.left)||0)+(parseFloat(z.right)||0)),height:q.height-f*((parseFloat(z.top)||0)+(parseFloat(z.bottom)||0))},n=x.querySelector('.sr');if(r.height<43.9||r.width<43.9)m.push('ligação pequena '+Math.round(r.width)+'x'+Math.round(r.height));if(x.target!=='_blank'||!/noopener/.test(x.rel)||!n||!n.textContent.trim())m.push('ligação sem nome ou na mesma janela')});return m}
 /* o diagrama: nomes e números inteiros e sem se cruzarem, letra legível, barras que se tocam bem, e a fase escolhida em destaque */
 function prazo(V,a){const m=[],b=[...V.querySelectorAll('.dprazo-fase')],s=b.map(x=>x.querySelector('span')),n=[...V.querySelectorAll('.dprazo-eixo b,.dprazo-entrega span')].filter(x=>x.getClientRects().length),X=s.concat(n).map(x=>[x.textContent,tinta(x)]);
  if(b.length!==c.pontos.length)m.push('barras: '+b.length);X.forEach((x,i)=>{if(!dentro(x[1],a,.5))m.push('nome cortado no diagrama '+x[0]);X.slice(i+1).forEach(y=>{if(cruza(x[1],y[1]))m.push('nomes cruzados no diagrama '+x[0]+' / '+y[0])})});
  if(s.some(x=>px(x)<12))m.push('diagrama com letra de '+px(s[0]));b.forEach(x=>{const r=cx(x.getBoundingClientRect());if(r.r-r.l<43.9||r.b-r.t<43.9)m.push('barra pequena '+x.textContent+' '+ar(r));if(!dentro(r,a,.5))m.push('barra fora '+x.textContent)});b.forEach((x,i)=>b.slice(i+1).forEach(y=>{if(cruza(cx(x.getBoundingClientRect()),cx(y.getBoundingClientRect())))m.push('barras sobrepostas '+x.textContent+' / '+y.textContent)}));
  if(b.findIndex(x=>x.getAttribute('aria-pressed')==='true')!==e.ponto)m.push('destaque errado no diagrama');return m}
 /* o desenho: nomes dentro do palco, sem se cruzarem nem ficarem debaixo dos botões, e nenhum nome em falta */
 function plantas(){const m=[],P=cx(document.querySelector('.vp-palco').getBoundingClientRect()),casa=document.querySelector('.vp-alvo[aria-current]'),tipo=document.querySelector('.vp-svg [data-tipo]:not(.vp-velho)'),vis=e=>getComputedStyle(e).visibility!=='hidden'&&e.getClientRects().length;
  const L=[...document.querySelectorAll('.vp-letras > g')].filter(g=>g.style.display!=='none').map(g=>{const T=[...g.querySelectorAll('text:not(.vp-halo)')].filter(x=>x.style.display!=='none');return {t:T.map(x=>x.textContent).join(' '),r:cx((g.querySelector('.vp-cota')?g.querySelector('text'):g).getBoundingClientRect()),f:Math.min(...T.map(x=>+x.getAttribute('font-size')))}});
  const cr=(a,b,f)=>a.l<b.r-f&&a.r>b.l+f&&a.t<b.b-f&&a.b>b.t+f,U=[...document.querySelectorAll('.vp-zoom .vp-bot')].filter(vis).map(e=>cx(e.getBoundingClientRect())),R=[...document.querySelectorAll('.vp-pe > *')].filter(e=>vis(e)&&!e.hidden).map(e=>cx(e.getBoundingClientRect()));
  if(!L.length)m.push('desenho sem nomes');L.forEach((a,i)=>{if(!dentro(a.r,P,2))m.push('nome fora do palco: '+a.t);if(a.f<9.9)m.push('nome pequeno: '+a.t+' '+a.f);L.slice(i+1).forEach(b=>{if(cr(a.r,b.r,4))m.push('nomes cruzados: '+a.t+' / '+b.t)});U.concat(R).forEach(b=>{if(cr(a.r,b,3))m.push('nome debaixo dos botões ou da régua: '+a.t)})});
  U.forEach(u=>{if(!dentro(u,ecra,.5))m.push('botão do desenho fora do ecrã');if(u.r-u.l<43.9||u.b-u.t<43.9)m.push('botão do desenho pequeno');R.forEach(r=>{if(cr(u,r,0))m.push('botões sobre a régua')})});
  if(casa||tipo)['Sala e cozinha','Quarto','Casa de banho','Arrumo','Varanda'].forEach(n=>{if(!L.some(a=>a.t.split(/\d/)[0].replace(/\s/g,'')===n.replace(/\s/g,'')))m.push('falta o nome '+n)});
  document.querySelectorAll('.vp-cart > *').forEach(e=>{if(e.offsetWidth&&(e.scrollWidth>e.clientWidth+1||!dentro(cx(e.getBoundingClientRect()),cx(document.querySelector('.vp-cart').getBoundingClientRect()),.6)))m.push('cartucho cortado: '+e.textContent.slice(0,30))});
  return m}
 return mal;
}
(async()=>{const s=await srv(),b=await chromium.launch();let estados=0,falhas=0;
for(const t of quais){const [W,H]=t.split('x').map(Number),tel=Math.min(W,H)<1100&&!/^(1280|1366x768|1440)/.test(t),t0=Date.now();
 const cx=await b.newContext({viewport:{width:W,height:H},reducedMotion:'reduce',hasTouch:tel,isMobile:tel}),p=await cx.newPage(),erros=[];p.on('pageerror',e=>erros.push(e.message));await p.goto(s.url+'/obra-pombal-7f3k/');await p.evaluate(()=>document.fonts.ready);
 const ids=await p.evaluate(()=>JSON.parse(document.getElementById('dados').textContent).capitulos.map(c=>[c.id,c.pontos.length,c.peca||'']));const rel={};let n=0,imgs=[];
 for(let k=0;k<ids.length;k++){if(process.env.SO&&ids[k][0]!==process.env.SO)continue;await p.evaluate(h=>location.hash='#'+h,ids[k][0]);
  await p.waitForFunction(k=>{const e=__obra.estado();return e.k===k&&document.querySelector('.cena:last-child.final')&&document.querySelectorAll('.cena').length===1},k,{timeout:15000}).catch(()=>{(rel['não assentou']=rel['não assentou']||[]).push(ids[k][0])});await p.waitForTimeout(ids[k][2]?900:120);
  imgs.push(await p.evaluate(()=>Math.round(__obra.estado().q.j.h)));
  for(let i=-1;i<ids[k][1];i++){if(i>=0){await p.keyboard.press(String(i+1));await p.waitForFunction(()=>{const e=__obra.estado(),D=JSON.parse(document.getElementById('dados').textContent),q=D.capitulos[e.k].pontos[e.ponto],s=document.querySelectorAll('.cena:last-child .sobre');return q&&q.de?s.length===1&&s[0].classList.contains('v'):!s.length},null,{timeout:4000}).catch(()=>{});await p.waitForTimeout(40)}n++;for(const m of await p.evaluate(exame)){const g=m.replace(/-?\d[\d.,x-]*/g,'#');(rel[g]=rel[g]||[]).push(ids[k][0]+(i<0?'':':'+i)+' '+m)}}
  if(ids[k][0]==='folhas')for(const [f,cs] of [[0,4],[1,4],[2,0],[3,0]])for(let q=-1;q<cs;q++){if(q<0)await p.keyboard.press(String(f+1));else await p.evaluate(q=>document.querySelectorAll('.vp-alvo')[q].click(),q);await p.waitForTimeout(90);n++;for(const m of await p.evaluate(exame)){const g=m.replace(/-?\d[\d.,x-]*/g,'#');(rel[g]=rel[g]||[]).push('folha '+(f+1)+(q<0?'':' casa '+(q+1))+' '+m)}}}
 /* o índice */
 await p.keyboard.press('Home');await p.click('#abre');await p.waitForTimeout(80);
 for(const m of await p.evaluate(()=>{const mal=[],d=document.getElementById('indice'),W=innerWidth,H=innerHeight,r=d.getBoundingClientRect();if(r.width<W-1||r.height<H-1)mal.push('índice não enche');if(d.scrollWidth>d.clientWidth+1)mal.push('índice com rolo horizontal');const L=[...d.querySelectorAll('a,button')].filter(e=>e.getClientRects().length);L.forEach(e=>{const r=e.getBoundingClientRect();if(r.width<43.9||r.height<43.9)mal.push('alvo pequeno no índice '+e.textContent);if(r.right>W+.5||r.left<-.5)mal.push('fora no índice '+e.textContent);if(e.scrollWidth>e.clientWidth+1)mal.push('cortado no índice '+e.textContent)});for(let a=0;a<L.length;a++)for(let b=a+1;b<L.length;b++){const x=L[a].getBoundingClientRect(),y=L[b].getBoundingClientRect();if(x.left<y.right-1&&x.right>y.left+1&&x.top<y.bottom-1&&x.bottom>y.top+1&&getComputedStyle(L[a].parentElement).position!=='sticky')mal.push('sobrepostos no índice')}return mal}))(rel[m]=rel[m]||[]).push('índice');
 if(erros.length)rel['erros de script']=erros;const f=Object.values(rel).reduce((a,l)=>a+l.length,0),G=await p.evaluate(()=>[__obra.G.alto?'ao alto':__obra.G.raso?'raso':__obra.G.S?'com faixa':'coluna',getComputedStyle(document.getElementById('titulo')).fontSize,getComputedStyle(document.getElementById('nota')).fontSize]);estados+=n+1;falhas+=f;
 console.log((f?'FALHA ':'ok    ')+t.padEnd(10)+(n+1)+' estados, '+G[0]+', imagem '+Math.min(...imgs)+' a '+Math.max(...imgs)+' px de altura, '+Math.round((Date.now()-t0)/1000)+' s');for(const g in rel)console.log('        '+rel[g].length+'x '+rel[g].slice(0,3).join(' | '));await cx.close()}
console.log(quais.length+' ecrãs, '+estados+' estados, '+falhas+' falhas');await b.close();s.fecha();process.exit(falhas?1:0)})();
