// hashes: hover:<css selector> = hover the element and shoot the viewport, tap:<css selector> = tap/click it and shoot; route names, yNNNN = scroll window to NNNN and take a viewport shot, scrollmainNNNN = scroll main/window without shot, click:<css selector> = click and report scroll positions before/after
// usage: node render.js <docsDir> <page> <outPrefix> <width> <height> <role|none> <hash,hash,...> [dark]
const { chromium } = require('playwright');
const fs=require('fs'),path=require('path');
const [ROOT,PAGE,OUT,W,H,ROLE,HASHES,DARK]=process.argv.slice(2);
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const errs=[];
const p=await b.newPage({viewport:{width:+W,height:+H},colorScheme:DARK==='dark'?'dark':'light',hasTouch:+W<700,isMobile:+W<700});p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push('console: '+m.text())});
await p.route('**/*',r=>{const u=new URL(r.request().url());
 if(u.host==='site.local'){const f=path.join(ROOT,decodeURIComponent(u.pathname));if(!fs.existsSync(f))return r.fulfill({status:404,body:'missing '+u.pathname});const ct=f.endsWith('.woff2')?'font/woff2':f.endsWith('.css')?'text/css':f.endsWith('.js')?'text/javascript':'text/html';return r.fulfill({body:fs.readFileSync(f),contentType:ct});}
 if(u.pathname.endsWith('three.min.js'))return r.fulfill({path:path.join(__dirname,'vendor','three.min.js'),contentType:'text/javascript'});
 if(u.pathname.endsWith('gsap.min.js'))return r.fulfill({path:path.join(__dirname,'vendor','gsap.min.js'),contentType:'text/javascript'});
 if(u.pathname.endsWith('ScrollTrigger.min.js'))return r.fulfill({path:path.join(__dirname,'vendor','ScrollTrigger.min.js'),contentType:'text/javascript'});
 if(u.pathname.endsWith('OrbitControls.js'))return r.fulfill({path:path.join(__dirname,'vendor','OrbitControls.js'),contentType:'text/javascript'});
 return r.abort();});
await p.goto('http://site.local/'+PAGE);await p.waitForTimeout(600);
if(ROLE&&ROLE!=='none'){const btn=await p.$('[data-role='+ROLE+']');if(btn){await btn.click();await p.waitForTimeout(500);}}
const hs=(HASHES||'').split(',').filter(Boolean);
if(!hs.length){await p.screenshot({path:OUT+'.png',fullPage:true});}
for(const h of hs){if(/^y\d+$/.test(h)){await p.evaluate(y=>window.scrollTo(0,y),+h.slice(1));await p.waitForTimeout(900);await p.screenshot({path:OUT+'-'+h+'.png'});continue;}
 if(/^hover:/.test(h)){const sel=h.slice(6);const el=await p.$(sel);if(!el){console.log('hover target missing',sel);continue;}await el.scrollIntoViewIfNeeded();await el.hover();await p.waitForTimeout(500);await p.screenshot({path:OUT+'-hover-'+sel.replace(/[^a-z0-9]/gi,'_').slice(0,40)+'.png'});continue;}
 if(/^tap:/.test(h)){const sel=h.slice(4);const el=await p.$(sel);if(!el){console.log('tap target missing',sel);continue;}await el.scrollIntoViewIfNeeded();await el.tap().catch(()=>el.click());await p.waitForTimeout(500);await p.screenshot({path:OUT+'-tap-'+sel.replace(/[^a-z0-9]/gi,'_').slice(0,40)+'.png'});continue;}
 if(/^click:/.test(h)){const sel=h.slice(6);const before=await p.evaluate(()=>{const m=document.querySelector('main');return [window.scrollY,m?m.scrollTop:0]});await p.click(sel);await p.waitForTimeout(700);const after=await p.evaluate(()=>{const m=document.querySelector('main');return [window.scrollY,m?m.scrollTop:0]});console.log('scroll before',before.join('/'),'after',after.join('/'),'for',sel);await p.screenshot({path:OUT+'-click.png'});continue;}
 if(/^scrollmain\d+$/.test(h)){await p.evaluate(y=>{const m=document.querySelector('main');if(m)m.scrollTop=y;window.scrollTo(0,y)},+h.slice(10));await p.waitForTimeout(300);continue;}
 await p.evaluate(h=>{location.hash=h},h);await p.waitForTimeout(1500);await p.screenshot({path:OUT+'-'+h+'.png',fullPage:true});}
console.log(errs.length?('ERRORS:\n'+errs.join('\n')):'no errors');await b.close();})();
