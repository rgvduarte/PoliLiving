#!/usr/bin/env bash
# O filme do capítulo do prazo: o edifício a crescer de seguida, das fundações à rede, a partir das imagens dos clips já traçados.
#
#   tools/obra/montar-prazo.sh <imagens> <saída.mp4>        por exemplo  montar-prazo.sh obra/render obra/media-final/prazo.mp4
#
# <imagens> é a pasta --saida usada no traçado (a mesma que se dá a montar-clips.sh). De cada capítulo, terreno, nucleo, paredes, lajes,
# fachada e varandas, precisa de <id>/bruto/NNNN.png e de <id>.png. Se as imagens compostas (<id>/NNNN.png) já lá estiverem, feitas por
# montar-clips.sh e em dia, usa-as; se não, compõe-as numa pasta temporária, que apaga no fim. Nunca escreve em <imagens>.
#
# Sai um H.264 de 1920x1080, 24 por segundo, sem som, faststart, que acaba na imagem de varandas.webp, e ao lado <saída>.json com a
# correspondência entre o tempo do filme (0 a 1) e os meses do diagrama: é o campo "filme" de prazo.json (GRAVA=1 escreve-o lá).
#
# Variáveis: PY (python com numpy e Pillow; python3), RES (1920x1080), CRF (19), CODIGO (pasta com o montagem.py que traçou as imagens;
# por omissão <imagens>/codigo, se existir, senão a deste ficheiro), TMP (onde compor; precisa de 3 GB), FOLHA=<png> folha de contacto,
# PARCIAL=1 aceita provas com imagens em falta (traçadas com --passo).
# FINAL=1 regista o filme como definitivo em ${POLI_OBRA:-<pasta deste ficheiro>/.trabalho}/registo-media.json, como faz montar-clips.sh;
# sem isso fica registado como provisório e gerar-pagina.js --final não o aceita. Sem essa pasta não há registo.
# Precisa de mascaras-prazo.json, ao lado: contornos da grua e da peça suspensa em cada imagem, feitos por mascaras-prazo.py. Só mudam se
# mudar o calendário, a grua ou a câmara de montagem.py. Memória: 1,5 GB. Tempo num processador: 4 minutos com as imagens já compostas, mais 8 a 10 se for preciso compor.
set -euo pipefail
[ $# -eq 2 ] || { sed -n '2,20p' "$0"; exit 1; }
aqui=$(cd "$(dirname "$0")" && pwd)
imagens=$(cd "$1" && pwd); saida=$2; mkdir -p "$(dirname "$saida")"; saida=$(cd "$(dirname "$saida")" && pwd)/$(basename "$saida")
PY=${PY:-python3} RES=${RES:-1920x1080} CRF=${CRF:-19}
CODIGO=${CODIGO:-$([ -f "$imagens/codigo/montagem.py" ] && echo "$imagens/codigo" || echo "$aqui")}
caps="terreno nucleo paredes lajes fachada varandas"
export PYTHONDONTWRITEBYTECODE=1
conta() { [ -d "$1" ] || { echo 0; return; }; find -L "$1/" -maxdepth 1 -name '[0-9][0-9][0-9][0-9].png' | wc -l; }
erro() { echo "ERRO montar-prazo: $*" >&2; exit 1; }

[ -f "$CODIGO/montagem.py" ] || erro "não encontro montagem.py em $CODIGO"
[ -f "$aqui/mascaras-prazo.json" ] || erro "falta $aqui/mascaras-prazo.json (fazer com mascaras-prazo.py)"
grep -q "\"assinatura\":\"$(sha1sum "$CODIGO/montagem.py" | cut -c1-40)\"" "$aqui/mascaras-prazo.json" \
  || echo "AVISO montar-prazo: mascaras-prazo.json foi feito com outra versão de montagem.py. Se mudou o calendário, a grua ou a câmara: $PY $aqui/mascaras-prazo.py $CODIGO $aqui/mascaras-prazo.json (python com bpy)" >&2

# Primeiro confirma-se tudo
compostas=1
for c in $caps; do
  [ -s "$imagens/$c.png" ] || erro "$c: falta a imagem final $imagens/$c.png"
  quer=$(cd "$CODIGO" && "$PY" -c "import montagem; print(montagem.n_imagens('$c'))")
  n=$(conta "$imagens/$c/bruto")
  [ "$n" -gt 0 ] || erro "$c: o clip ainda não está traçado ($imagens/$c/bruto)"
  [ -n "${PARCIAL:-}" ] || [ "$n" -eq "$quer" ] || erro "$c: há $n imagens traçadas e são precisas $quer"
  m=$(conta "$imagens/$c")
  if [ "$m" -ne $((quer + 8)) ] || [ "$imagens/$c.png" -nt "$imagens/$c/0000.png" ] || [ "$(ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x "$imagens/$c/0000.png")" != "$RES" ]; then compostas=; fi
done

fonte=$imagens tmp=
limpar() { [ -z "$tmp" ] || rm -rf "${tmp:?}"; rm -f "$saida.parte.mp4" "$saida.fim.png"; }
trap limpar EXIT
if [ -z "$compostas" ]; then
  tmp=$(mktemp -d "${TMP:-$(dirname "$saida")}/.prazo-XXXXXX"); fonte=$tmp
  echo "a compor em $tmp"
  [ ! -s "$imagens/capa.png" ] || ln -s "$imagens/capa.png" "$tmp/capa.png"
  for c in $caps; do mkdir -p "$tmp/$c"; ln -s "$(realpath "$imagens/$c/bruto")" "$tmp/$c/bruto"; ln -s "$(realpath "$imagens/$c.png")" "$tmp/$c.png"; done
  for c in $caps; do "$PY" "$CODIGO/montagem.py" --compor --capitulo "$c" --saida "$tmp" --res "$RES"; echo "  $c"; done
fi

"$PY" "$aqui/montar-prazo.py" "$fonte" "$saida.parte.mp4" --res "$RES" --crf "$CRF" --mapa "$saida.parte.json" ${FOLHA:+--folha "$FOLHA"}

# O contrato com a página: o filme acaba na imagem final de varandas
ffmpeg -v error -nostdin -y -sseof -0.3 -i "$saida.parte.mp4" -update 1 "$saida.fim.png"
"$PY" - "$saida.fim.png" "$imagens/varandas.png" <<'P'
import sys, numpy as np
from PIL import Image
a = Image.open(sys.argv[1]).convert('RGB'); b = Image.open(sys.argv[2]).convert('RGB').resize(a.size, Image.LANCZOS)
d = float(np.abs(np.asarray(a, 'f') - np.asarray(b, 'f')).mean())
print('diferença média entre o fim do filme e varandas.png: %.2f em 255' % d)
if d > 4: sys.exit('ERRO montar-prazo: o filme não acaba na imagem de varandas')
P
mv "$saida.parte.mp4" "$saida"; mv "$saida.parte.json" "${saida%.mp4}.json"
if [ -n "${GRAVA:-}" ] && [ -f "$aqui/prazo.json" ]; then
  "$PY" - "$aqui/prazo.json" "${saida%.mp4}.json" <<'P'
import json, re, sys
t = open(sys.argv[1], encoding='utf8').read(); f = json.dumps(json.load(open(sys.argv[2])), ensure_ascii=False)
t, n = re.subn(r'"filme": \{.*\}(?=\s*\}\s*$)', lambda m: '"filme": ' + f, t)
if n != 1: sys.exit('ERRO montar-prazo: não encontrei o campo "filme" em prazo.json')
json.loads(t); open(sys.argv[1], 'w', encoding='utf8').write(t)
P
fi
# Registo de origem, por conteúdo, com os mesmos campos de montar-clips.sh
trabalho=$(cd "${POLI_OBRA:-$aqui/.trabalho}" 2>/dev/null && pwd -P || true)
if [ -n "$trabalho" ]; then
  menor=99999; for c in $caps; do l=$(ffprobe -v error -show_entries stream=width -of csv=p=0 "$imagens/$c/bruto/0000.png"); [ "$l" -ge "$menor" ] || menor=$l; done
  "$PY" - "$trabalho/registo-media.json" "$saida" "$imagens/varandas.png" "${FINAL:-}" "$RES" "$menor" "${PARCIAL:-}" <<'P'
import hashlib, json, os, sys, time
from PIL import Image
reg, f, final, definitivo, res, traco, parcial = sys.argv[1:]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
w, h = Image.open(final).size
novo = {'ficheiro': os.path.basename(f), 'feito': time.strftime('%Y-%m-%d %H:%M:%S'), 'imagem': os.path.realpath(final), 'imagem_sha1': sha(final),
        'imagem_tamanho': '%dx%d' % (w, h), 'provisorio': not (definitivo and not parcial and min(w, int(traco)) >= int(res.split('x')[0]))}
q = json.load(open(reg)) if os.path.exists(reg) else {}
q[sha(f)] = novo
json.dump(q, open(reg + '.parte', 'w'), ensure_ascii=False, indent=1, sort_keys=True)
os.replace(reg + '.parte', reg)
P
fi
ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_read_packets -of csv=p=0 "$saida" | sed "s/^/$(basename "$saida") /"
ls -la "$saida" | awk '{printf "%.1f MB\n", $5 / 1e6}'
