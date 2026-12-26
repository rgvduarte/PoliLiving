// node todos.js <docs> <LxA> <pasta> : captura todos os capítulos parados (imagem final + texto) numa resolução
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const R=process.argv[2],[w,h]=process.argv[3].split('x').map(Number),D=process.argv[4];fs.mkdirSync(D,{recursive:true});
const T={'.html':'text/html','.js':'text/javascript','.css':'text/css','.webp':'image/webp','.mp4':'video/mp4','.woff2':'font/woff2','.pdf':'application/pdf'};
const s=http.createServer((q,r)=>{let f=path.join(R,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});r.end(fs.readFileSync(f))}).listen(0,async()=>{
const u='http://localhost:'+s.address().port+'/obra-pombal-7f3k/';const b=await chromium.launch();const c=await b.newContext({viewport:{width:w,height:h},hasTouch:w<1400,reducedMotion:'reduce',deviceScaleFactor:1});const p=await c.newPage();
await p.goto(u);await p.waitForTimeout(600);const caps=await p.evaluate(()=>JSON.parse(document.getElementById('dados').textContent).capitulos.map(c=>c.id));
for(let k=0;k<caps.length;k++){if(k){await p.keyboard.press('PageDown');await p.waitForTimeout(1100)}await p.screenshot({path:path.join(D,String(k+1).padStart(2,'0')+'-'+caps[k]+'.png')})}
await b.close();s.close();console.log(caps.length,'capturas')});
