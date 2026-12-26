#!/bin/bash
# texto novo -> página. Deixa a pasta principal como estava
O=${OBRA:?}; cd $O; export NODE_PATH=/opt/node-tools/node_modules POLI_OBRA=$O
python3 guiao_fonte.py > pol/guiao.txt || exit 1; cp /home/user/PoliLiving/tools/obra/guiao.json previa/tools/obra/guiao.json; git -C /home/user/PoliLiving checkout -- tools/obra/guiao.json
(cd previa/tools/obra && timeout 60 node gerar-pagina.js --com-valores | tail -1)
