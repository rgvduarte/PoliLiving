cd "$(dirname "$0")"
python3 planta-html.py ../../../docs/fonts '[[400,"Aileron-400.woff2","woff2"],[600,"Aileron-600.woff2","woff2"]]' && node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1.5});await p.goto('file://'+process.cwd()+'/planta.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'planta-g.png'});await b.close()})()"
