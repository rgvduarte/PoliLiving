#!/bin/bash
# As três plantas do terreno 2 (sítio, implantação, estacionamento) em PNG de 2880 x 1620, com as fontes Aileron do site.
cd "$(dirname "$0")"; export NODE_PATH=/opt/node-tools/node_modules; F=${FONTES:-../../../docs/fonts}
for m in ${*:-sitio implantacao lugares}; do
  ve/bin/python -I plantas.py $m "$F" '[[400,"Aileron-400.woff2","woff2"],[600,"Aileron-600.woff2","woff2"]]' > /dev/null && node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1.5});await p.goto('file://'+process.cwd()+'/planta-$m.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'planta-$m-g.png'});await b.close()})()" && echo "planta-$m-g.png"
done
