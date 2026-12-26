#!/bin/bash
# As três plantas do terreno 2 (sítio, implantação, estacionamento) em PNG de 2880 x 1620, com as fontes Aileron do site.
cd "$(dirname "$0")"; export NODE_PATH=/opt/node-tools/node_modules; F=${FONTES:-../previa/docs/fonts}
if [ "$ALTO" = 1 ]; then VW=1080; VH=1350; SUF=-m-g; else VW=1920; VH=1080; SUF=-g; fi      # ALTO=1: ao alto, para o telemóvel
for m in ${*:-sitio implantacao lugares}; do
  ve/bin/python -I plantas.py $m "$F" '[[400,"Aileron-400.woff2","woff2"],[600,"Aileron-600.woff2","woff2"]]' > /dev/null && VW=$VW VH=$VH node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:+process.env.VW,height:+process.env.VH},deviceScaleFactor:1.5});await p.goto('file://'+process.cwd()+'/planta-$m.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'planta-$m$SUF.png'});await b.close()})()" && echo "planta-$m$SUF.png"
done
