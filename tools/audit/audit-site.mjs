// Run from website repository: npm install -D playwright; npx playwright install chromium
// node path/to/audit-site.mjs https://poli.living/ ./audit
import { chromium } from 'playwright';
import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
const root = new URL(process.argv[2] || 'https://poli.living/');
const out = process.argv[3] || './audit';
await mkdir(out,{recursive:true});
const browser=await chromium.launch({headless:true});
const queue=[root.href], visited=new Set(), manifest=[];
try {
while(queue.length && visited.size<80){
 const url=queue.shift(); if(visited.has(url))continue; visited.add(url);
 const id=String(visited.size).padStart(3,'0');
 for(const [device,viewport] of [['desktop',{width:1440,height:1000}],['mobile',{width:390,height:844}]]){
  const page=await browser.newPage({viewport,deviceScaleFactor:1});
  const network=new Set(), errors=[]; page.on('response',r=>network.add(r.url()));page.on('pageerror',e=>errors.push(String(e)));
  try{
   const response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:45000});
   await page.waitForTimeout(800);
   const steps=await page.evaluate(()=>Math.min(120,Math.ceil(document.documentElement.scrollHeight/(innerHeight*.75))));
   for(let i=0;i<=steps;i++){await page.evaluate(i=>window.scrollTo(0,i*innerHeight*.75),i);await page.waitForTimeout(220);await page.screenshot({path:join(out,`${id}-${device}-${String(i).padStart(3,'0')}.png`)});}
   const data=await page.evaluate(()=>({title:document.title,sections:[...document.querySelectorAll('section,main > *,[data-scroll],canvas')].map(e=>({tag:e.tagName,id:e.id,classes:typeof e.className==='string'?e.className:'',text:e.innerText?.slice(0,2500),height:e.getBoundingClientRect().height})),media:[...document.querySelectorAll('img,video,source,canvas,model-viewer,svg,iframe')].map(e=>({tag:e.tagName,src:e.currentSrc||e.getAttribute('src'),poster:e.getAttribute('poster'),alt:e.getAttribute('alt'),id:e.id})),links:[...document.querySelectorAll('a[href]')].map(a=>a.href)}));
   if(device==='desktop')for(const l of data.links){try{const u=new URL(l);u.hash='';if(u.origin===root.origin&& !/\.(pdf|zip|png|jpg|webp|mp4|glb|svg)$/i.test(u.pathname)&&!visited.has(u.href))queue.push(u.href);}catch{}}
   manifest.push({url,device,status:response?.status(),...data,network:[...network],errors});
  }catch(e){manifest.push({url,device,error:String(e)});}finally{await page.close();}
 }
 await writeFile(join(out,'manifest.json'),JSON.stringify(manifest,null,2));
}
}finally{await browser.close();}
if(!manifest.some(x=>x.status>=200&&x.status<400))process.exitCode=1;
