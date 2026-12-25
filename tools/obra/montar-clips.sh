#!/usr/bin/env bash
# Junta as imagens de cada capítulo em MP4 (H.264, yuv420p, faststart, sem som) e grava a imagem final em WebP.
# O último fotograma de <id>.mp4 é a imagem de <id>.webp, para a página poder parar num sítio e trocar de uma para a outra.
#
#   tools/obra/montar-clips.sh <imagens> <destino> [id ...]
#
# <imagens> é a pasta --saida usada no traçado. Sem ids, monta os nove capítulos da montagem.
#   montagem.py    <imagens>/<id>/bruto/NNNN.png e <imagens>/<id>.png; compõe primeiro (--compor); 24 por segundo
#   pormenores.py  <imagens>/<id>/bruto/eNN.png e <imagens>/<id>.png; compõe primeiro (--compor, precisa de PY com bpy); 24 por segundo
#   interiores.py  <imagens>/<id>/<id>-NNNN.png e <imagens>/imagens/<id>.png; traçadas a IPS (15), saem a 30 por segundo, cada uma em
#                  dois fotogramas certos, e o fim do clip dissolve-se na imagem final
# A imagem final procura-se em <imagens>/<id>.png e em <imagens>/imagens/<id>.png. Pára com erro, sem escrever nada, se ela faltar, se
# houver duas diferentes, se faltarem imagens a meio do clip ou se o capítulo tem clip e não há imagens. <id>-m é a versão ao alto
# (1080x1350), só imagem.
#
# Variáveis: PY (python com numpy e Pillow; python3), RES (1920x1080), CRF (19), IPS (15), SO_IMAGEM=1 não faz clips,
# PARCIAL=1 aceita clips com imagens em falta (provas), FINAL=1 regista os ficheiros como definitivos (só render-final o deve usar).
# O registo de origem fica em ${POLI_OBRA:-tools/obra/.trabalho}/registo-media.json; gerar-pagina.js usa-o para avisar do que é provisório.
set -euo pipefail

[ $# -ge 2 ] || { sed -n '2,20p' "$0"; exit 1; }
aqui=$(cd "$(dirname "$0")" && pwd)
imagens=$(cd "$1" && pwd); mkdir -p "$2"; destino=$(cd "$2" && pwd); shift 2
PY=${PY:-python3} CRF=${CRF:-19} IPS=${IPS:-15}
trabalho=$(cd "${POLI_OBRA:-$aqui/.trabalho}" 2>/dev/null && pwd -P || true)
montagem=" capa terreno nucleo paredes lajes fachada varandas cobertura preco "
pormenores=" corte plantas "
interiores=" sala cozinha banho "
so_imagem=" quarto materiais-interior materiais-exterior "
[ $# -gt 0 ] || set -- $montagem
cor="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
FUNDE=8                                    # fotogramas em que o clip dos interiores passa para a imagem final

erro() { echo "ERRO montar-clips: $*" >&2; exit 1; }
tem() { [[ "$1" == *" $2 "* ]]; }
tem_clip() { [ -z "${SO_IMAGEM:-}" ] && tem "$montagem$pormenores$interiores" "$1"; }
medidas() { case "$1" in *-m) echo 1080x1350;; *) echo "${RES:-1920x1080}";; esac; }
final_de() {
  local a="$imagens/$1.png" b="$imagens/imagens/$1.png"
  if [ -s "$a" ] && [ -s "$b" ] && ! cmp -s "$a" "$b"; then erro "$1: há duas imagens finais diferentes, $a e $b; apagar a que não serve"; fi
  if [ -s "$a" ]; then echo "$a"; elif [ -s "$b" ]; then echo "$b"; else erro "$1: falta a imagem final (procurada em $a e em $b)"; fi
}
# Conta as imagens NNNN de um padrão e confirma que não falta nenhuma: um clip com uma falha acabava ali, sem aviso
contar() { # <pasta> <prefixo> <id>
  local n ult
  n=$(find "$1/" -maxdepth 1 -name "$2[0-9][0-9][0-9][0-9].png" | wc -l)
  [ "$n" -gt 0 ] || { echo 0; return; }
  ult=$(find "$1/" -maxdepth 1 -name "$2[0-9][0-9][0-9][0-9].png" | sort | tail -1); ult=${ult%.png}; ult=$((10#${ult: -4}))
  [ -n "${PARCIAL:-}" ] || [ "$n" -eq $((ult + 1)) ] || erro "$3: faltam imagens a meio do clip ($n no disco, a última é a $ult)"
  echo "$n"
}
onde_interior() { if [ -e "$imagens/$1/$1-0000.png" ]; then echo "$imagens/$1"; else echo "$imagens"; fi; }

# Primeiro confirma-se tudo; só depois se escreve
for id in "$@"; do
  tem "$montagem$pormenores$interiores$so_imagem" "${id%-m}" || erro "$id: capítulo desconhecido"
  f=$(final_de "$id")
  tem_clip "$id" || continue
  if tem "$montagem" "$id"; then
    if [ "$id" = preco ]; then
      [ -s "$imagens/preco/bruto/apagado.png" ] && [ -s "$imagens/capa.png" ] || erro "preco: faltam preco/bruto/apagado.png ou capa.png em $imagens"
    else
      n=$(contar "$imagens/$id/bruto" "" "$id"); quer=$(cd "$aqui" && "$PY" -c "import montagem; print(montagem.n_imagens('$id'))")
      [ "$n" -gt 0 ] || erro "$id: não há imagens do clip em $imagens/$id/bruto"
      [ -n "${PARCIAL:-}" ] || [ "$n" -eq "$quer" ] || erro "$id: há $n imagens do clip e são precisas $quer"
    fi
  elif tem "$pormenores" "$id"; then
    ls "$imagens/$id/bruto/"e[0-9][0-9].png >/dev/null 2>&1 || erro "$id: não há estados traçados em $imagens/$id/bruto"
  else
    n=$(contar "$(onde_interior "$id")" "$id-" "$id")
    [ "$n" -gt 0 ] || erro "$id: não há imagens do clip em $imagens/$id"
    [ $((30 % IPS)) -eq 0 ] || erro "$id: IPS=$IPS não cabe certo em 30 por segundo"
    quer=$(sed -n "/\"id\": \"$id\"/,/\"ips\"/s/.*\"imagens\": \([0-9]*\).*/\1/p" "$aqui/guiao-interiores.json" 2>/dev/null || true)
    [ -z "$quer" ] || [ "$n" -eq "$quer" ] || { [ -z "${FINAL:-}" ] || erro "$id: há $n imagens do clip e são precisas $quer"; echo "AVISO $id: há $n imagens e guiao-interiores.json diz $quer" >&2; }
  fi
done

for id in "$@"; do
  final=$(final_de "$id"); res=$(medidas "$id"); medida=${res/x/:}; feitos=()
  if tem_clip "$id"; then
    parte="$destino/.$id.parte.mp4"
    saida="-c:v libx264 -preset slow -crf $CRF -bf 2 $cor -movflags +faststart -an"
    yuv="scale=$medida:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p"
    if tem "$interiores" "$id"; then
      pasta=$(onde_interior "$id"); n=$(contar "$pasta" "$id-" "$id"); vezes=$((30 / IPS))
      t() { LC_ALL=C awk "BEGIN{printf \"%.6f\", $1 / 30}"; }
      ffmpeg -v error -nostdin -y -framerate "$IPS" -i "$pasta/$id-%04d.png" -loop 1 -framerate 30 -t 1 -i "$final" -filter_complex \
        "[0]fps=30,scale=$medida:flags=lanczos,setsar=1,format=gbrp,tpad=stop_mode=clone:stop=$((FUNDE + 2)),settb=1/30[a];[1]scale=$medida:flags=lanczos,setsar=1,format=gbrp,settb=1/30[b];[a][b]xfade=transition=fade:duration=$(t $FUNDE):offset=$(t $((n * vezes))),$yuv" \
        -frames:v $((n * vezes + FUNDE + 2)) $saida -g 30 "$parte"
    else
      if tem "$montagem" "$id"; then
        "$PY" "$aqui/montagem.py" --compor --capitulo "$id" --saida "$imagens" --res "$res"
        entrada="$imagens/$id/%04d.png"
      else
        "$PY" -c 'import importlib.util, sys; sys.exit(importlib.util.find_spec("bpy") is None)' || erro "$id: para compor é preciso PY=<python com o módulo bpy>"
        "$PY" "$aqui/pormenores.py" --compor --capitulo "$id" --saida "$imagens" --res "$res"
        entrada="$imagens/$id/$id-%04d.png"
      fi
      ffmpeg -v error -nostdin -y -framerate 24 -i "$entrada" -vf "$yuv" $saida -g 24 "$parte"
    fi
    # O contrato com a página: o clip acaba na imagem final
    ffmpeg -v error -nostdin -y -sseof -0.5 -i "$parte" -update 1 "$destino/.$id.fim.png"
    "$PY" - "$destino/.$id.fim.png" "$final" "$id" <<'P'
import sys, numpy as np
from PIL import Image
a = Image.open(sys.argv[1]).convert('RGB'); b = Image.open(sys.argv[2]).convert('RGB').resize(a.size, Image.LANCZOS)
d = float(np.abs(np.asarray(a, 'f') - np.asarray(b, 'f')).mean())
if d > 4: sys.exit('ERRO montar-clips: %s: o clip não acaba na imagem final (diferença média %.1f em 255)' % (sys.argv[3], d))
P
    rm -f "$destino/.$id.fim.png"; mv "$parte" "$destino/$id.mp4"; feitos+=("$id.mp4")
    ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=width,height,r_frame_rate,nb_read_packets -of csv=p=0 "$destino/$id.mp4" | sed "s/^/$id.mp4 /"
  fi
  ffmpeg -v error -nostdin -y -i "$final" -vf "scale=$medida:flags=lanczos" -c:v libwebp -quality 90 -compression_level 6 -frames:v 1 -f webp "$destino/.$id.parte.webp"
  mv "$destino/.$id.parte.webp" "$destino/$id.webp"; feitos+=("$id.webp"); echo "$id.webp"
  # Imagem grande, para ver de perto e para ecrãs densos, quando o traçado a tem
  if [[ "$id" != *-m ]] && [ "$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$final")" -ge 2880 ]; then
    ffmpeg -v error -nostdin -y -i "$final" -vf "scale=2880:1620:flags=lanczos" -c:v libwebp -quality 84 -compression_level 6 -frames:v 1 -f webp "$destino/.$id-g.parte.webp"
    mv "$destino/.$id-g.parte.webp" "$destino/$id-g.webp"; feitos+=("$id-g.webp"); echo "$id-g.webp"
  fi
  # Largura a que as imagens do clip foram traçadas: abaixo da medida do clip, ele fica registado como provisório
  traco=; if tem_clip "$id"; then
    for f in "$imagens/$id/bruto/0000.png" "$imagens/$id/bruto/apagado.png" "$imagens/$id/bruto/"e[0-9][0-9].png "$(onde_interior "$id")/$id-0000.png"; do
      [ -z "$traco" ] && [ -s "$f" ] && traco=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$f")
    done
  fi
  # Registo de origem, por conteúdo: vale também depois de copiar os ficheiros para outra pasta
  [ -z "$trabalho" ] || "$PY" - "$trabalho/registo-media.json" "$destino" "$final" "${FINAL:-}" "$res" "${traco:-0}" "${feitos[@]}" <<'P'
import hashlib, json, os, sys, time
from PIL import Image
reg, destino, final, definitivo, res, traco, *feitos = sys.argv[1:]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
q = json.load(open(reg)) if os.path.exists(reg) else {}
w, h = Image.open(final).size
inteira = w >= int(res.split('x')[0])
for f in feitos:
    q[sha(os.path.join(destino, f))] = {'ficheiro': f, 'feito': time.strftime('%Y-%m-%d %H:%M:%S'), 'imagem': os.path.realpath(final), 'imagem_sha1': sha(final),
                                        'imagem_tamanho': '%dx%d' % (w, h), 'provisorio': not (definitivo and inteira and (not f.endswith('.mp4') or int(traco) >= int(res.split('x')[0])))}
json.dump(q, open(reg + '.parte', 'w'), ensure_ascii=False, indent=1, sort_keys=True)
os.replace(reg + '.parte', reg)
P
done
