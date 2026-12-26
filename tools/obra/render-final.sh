#!/usr/bin/env bash
# Render final da apresentação da obra. Um render de cada vez; interrompido, o mesmo comando retoma onde ia.
#
#   render-final.sh                     tudo: as imagens finais dos 17 capítulos e as versões ao alto, depois os clips pela ordem dos capítulos
#   render-final.sh paredes lajes       refaz só esses, numa pasta de versão nova (render-v2, media-final-v2, ...); os outros vêm da anterior
#   render-final.sh --retomar v2        continua uma versão interrompida, com a lista com que começou
#   render-final.sh --codigo-novo ...   usa os scripts de agora em vez da cópia feita no arranque (só com a pasta já começada)
#   render-final.sh --estado [v2]       mostra o que está feito, sem tocar em nada
#
# Correr em segundo plano:  setsid nohup render-final.sh > /dev/null 2>&1 < /dev/null &
# Parar:                    kill <pid do script> (também está em render-final.pid); o render em curso pára com ele
#
# Saídas, na pasta de trabalho (POLI_OBRA, ou .trabalho ao lado deste ficheiro):
#   render/            imagens traçadas. Tem de estar vazia na primeira vez. codigo/ guarda os scripts usados: mexer no repositório a meio não estraga nada
#   media-final/       os .webp e .mp4 já montados. As imagens entram todas na primeira fase; cada clip entra quando o capítulo acaba
#   render-final.log   uma linha por capítulo e fase, com hora de início e de fim; o pormenor de cada um está em render/registos/
#
# Numa versão, os clips dos capítulos seguintes que começam numa imagem refeita voltam a montar-se (não a traçar-se). Se a mudança deixa
# rasto nos capítulos seguintes (escoras, grua, terreno), pedir também esses na lista.
#
# Ensaio: PROVA=1 usa render-prova, media-prova e render-prova.log, em miniatura. RES_IMAGEM, AMOSTRAS_IMAGEM, RES_CLIP, AMOSTRAS_CLIP e FIOS
# mudam o que for preciso. Com qualquer resolução ou amostras à mão, a media fica registada como provisória.
{   # lido de uma vez: mudar este ficheiro com o render a correr não o estraga
set -uo pipefail
AQUI=$(cd "$(dirname "$0")" && pwd)
O=${POLI_OBRA:-$AQUI/.trabalho}; O=$(cd "$O" && pwd -P) || exit 1
FONTE=${FONTE:-$AQUI}
export PY=${PY:-$(dirname "$O")/bl/bin/python} POLI_OBRA=$O PYTHONDONTWRITEBYTECODE=1
TODOS="capa terreno nucleo paredes lajes fachada varandas cobertura corte plantas materiais-exterior sala cozinha quarto banho materiais-interior preco"
CLIPS="capa terreno nucleo paredes lajes fachada varandas cobertura corte plantas sala cozinha banho preco"
FIOS=${FIOS:-0} nome=final base=render
if [ -n "${PROVA:-}" ]; then
  nome=prova base=render-prova
  : "${RES_IMAGEM:=480x270}" "${AMOSTRAS_IMAGEM:=2}" "${RES_CLIP:=320x180}" "${AMOSTRAS_CLIP:=1}"
fi
RES_IMAGEM=${RES_IMAGEM:-} AMOSTRAS_IMAGEM=${AMOSTRAS_IMAGEM:-} RES_CLIP=${RES_CLIP:-} AMOSTRAS_CLIP=${AMOSTRAS_CLIP:-}
if [ -n "$RES_IMAGEM$AMOSTRAS_IMAGEM$RES_CLIP$AMOSTRAS_CLIP" ]; then export FINAL=; else export FINAL=1; fi
LOG=$O/render-$nome.log PIDF=$O/render-$nome.pid

agora() { date '+%Y-%m-%d %H:%M:%S'; }
diz() { echo "$(agora)  $*" | tee -a "$LOG"; }
morre() { echo "ERRO render-final: $*" >&2; exit 1; }
tem() { [[ " $1 " == *" $2 "* ]]; }
pasta() { if [ "$1" = 1 ]; then echo "$O/$base"; else echo "$O/$base-v$1"; fi; }
media() { if [ "$1" = 1 ]; then echo "$O/media-$nome"; else echo "$O/media-$nome-v$1"; fi; }

retomar= estado= novo= lista=()
while [ $# -gt 0 ]; do
  case "$1" in
    --retomar) [ $# -ge 2 ] || morre "--retomar precisa da versão, por exemplo v2"; retomar=${2#v}; shift 2;;
    --estado) estado=1; shift; if [ $# -gt 0 ]; then retomar=${1#v}; shift; fi;;
    --codigo-novo) novo=1; shift;;
    -h|--help) sed -n '2,25p' "$0"; exit 0;;
    -*) morre "opção desconhecida: $1";;
    *) tem "$TODOS" "$1" || morre "capítulo desconhecido: $1"; lista+=("$1"); shift;;
  esac
done
ultima=1; while [ -d "$(pasta $((ultima + 1)))" ]; do ultima=$((ultima + 1)); done
if [ -n "$retomar" ]; then
  V=$retomar; [ -f "$(pasta "$V")/capitulos.txt" ] || morre "não há versão v$V para retomar"
elif [ ${#lista[@]} -gt 0 ] && [ -f "$(pasta 1)/capitulos.txt" ]; then V=$((ultima + 1))
else V=1; fi
R=$(pasta "$V") M=$(media "$V")

script_de() { case "$1" in sala|cozinha|quarto|banho|materiais-interior) echo interiores.py;; corte|plantas|materiais-exterior) echo pormenores.py;; *) echo montagem.py;; esac; }
imagem_de() { if [ "$(script_de "${1%-m}")" = interiores.py ]; then echo "$R/imagens/$1.png"; else echo "$R/$1.png"; fi; }
altos_de() { case "$1" in plantas|materiais-exterior|materiais-interior) echo "$1-m";; esac; }
# O capítulo de que cada clip herda a primeira imagem
antes_de() {
  case "$1" in terreno|preco) echo capa;; nucleo) echo terreno;; paredes) echo nucleo;; lajes) echo paredes;; fachada) echo lajes;;
    varandas) echo fachada;; cobertura) echo varandas;; corte) echo cobertura;; plantas) echo corte;; esac
}
# O clip está em dia com a imagem do capítulo e com a do anterior
montado() {
  local a; a=$(antes_de "$1"); [ -z "$a" ] || a=$(imagem_de "$a")
  [ -f "$R/.feito/clip-$1" ] && [ -s "$M/$1.mp4" ] && [ ! "$(imagem_de "$1")" -nt "$M/$1.mp4" ] && { [ -z "$a" ] || [ ! "$a" -nt "$M/$1.mp4" ]; }
}

if [ -n "$estado" ]; then
  [ -d "$R" ] || morre "ainda não há $R"
  if [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF")" 2>/dev/null; then echo "a correr (pid $(cat "$PIDF")): $(cat "$R/.agora" 2>/dev/null)"; else echo "parado"; fi
  for c in $TODOS; do
    i=falta; [ -s "$(imagem_de "$c")" ] && i=feita
    if tem "$CLIPS" "$c"; then
      if [ "$(script_de "$c")" = interiores.py ]; then n=$(ls "$R/$c/" 2>/dev/null | grep -c "^$c-....\.png"); else n=$(ls "$R/$c/bruto/" 2>/dev/null | grep -c '^\(e[0-9]*\|[0-9]*\|apagado\)\.png'); fi
      k="$n traçadas"; montado "$c" && k="$k, montado"
    else k="não tem"; fi
    printf '%-20s imagem %-6s clip: %s\n' "$c" "$i" "$k"
  done
  exit 0
fi

# Um render de cada vez: o render em curso herda a tranca, por isso ela só se solta quando ele acaba
exec 9>"$O/render-final.tranca"
flock -n 9 || morre "já há um render a correr (ver $PIDF)"
echo $$ > "$PIDF"
filho=
arruma() { rm -f "${PIDF:?}"; : > "$R/.agora"; }
parar() {
  if [ -n "$filho" ]; then kill -TERM -- "-$filho" 2>/dev/null; wait "$filho" 2>/dev/null; fi
  diz "INTERROMPIDO  v$V  $(cat "$R/.agora" 2>/dev/null)"; arruma; exit 130
}
trap parar INT TERM HUP

[ -x "$PY" ] || morre "não encontro o python com o módulo bpy: $PY"
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || morre "falta o ffmpeg"
[ -f "$O/geo.json" ] || morre "falta $O/geo.json"
[ "$(df --output=avail -BG "$O" | tail -1 | tr -dc 0-9)" -ge 15 ] || morre "há menos de 15 GB livres em $O"

if [ ! -f "$R/capitulos.txt" ]; then                       # primeira vez nesta pasta
  [ ! -d "$R" ] || [ -z "$(ls -A "$R")" ] || morre "$R não está vazia e não foi feita por este script"
  [ ! -d "$M" ] || [ -z "$(ls -A "$M")" ] || morre "$M não está vazia e não foi feita por este script"
  mkdir -p "$R/.feito" "$R/imagens" "$M"
  if [ "$V" -gt 1 ]; then                                  # os capítulos fora da lista vêm da versão anterior, sem se copiar o que é grande
    A=$(pasta "$ultima") N=$(media "$ultima")
    for c in $TODOS; do
      tem "${lista[*]}" "$c" && continue
      for f in "$c.png" "$c-m.png" "imagens/$c.png" "imagens/$c-m.png"; do [ -s "$A/$f" ] && ln -s "$(realpath "$A/$f")" "$R/$f"; done
      if [ "$(script_de "$c")" = interiores.py ]; then [ -d "$A/$c" ] && ln -s "$(realpath "$A/$c")" "$R/$c"
      elif [ -d "$A/$c/bruto" ]; then mkdir -p "$R/$c"; ln -s "$(realpath "$A/$c/bruto")" "$R/$c/bruto"; fi
      [ -f "$A/.feito/clip-$c" ] && cp -p "$A/.feito/clip-$c" "$R/.feito/"
      for f in "$c.webp" "$c-m.webp" "$c-g.webp" "$c.mp4"; do [ -s "$N/$f" ] && cp -p "$N/$f" "$M/"; done
    done
  elif [ ${#lista[@]} -eq 0 ]; then lista=($TODOS); fi
  for c in $TODOS; do if tem "${lista[*]}" "$c"; then echo "$c"; fi; done > "$R/capitulos.txt"
  novo=1
fi
mapfile -t lista < "$R/capitulos.txt"
mkdir -p "$R/registos" "$M"
if [ -n "$novo" ]; then
  mkdir -p "$R/codigo"; cp -p "$FONTE"/*.py "$FONTE"/*.sh "$FONTE"/*.js "$FONTE"/*.json "$R/codigo/"
else
  for f in "$FONTE"/*.py "$FONTE"/montar-clips.sh; do
    cmp -s "$f" "$R/codigo/$(basename "$f")" || diz "AVISO  $(basename "$f") mudou no repositório desde o arranque; continua a cópia de $R/codigo (para usar o novo: --codigo-novo)"
  done
fi
C=$R/codigo
for f in montagem interiores pormenores base; do "$PY" -c "import ast,sys; ast.parse(open(sys.argv[1],encoding='utf-8').read())" "$C/$f.py" || morre "$f.py não abre"; done
for c in sala cozinha banho; do
  a=$(sed -n "s/^ *'$c': *{'n': \([0-9]*\).*/\1/p" "$C/interiores.py"); b=$(sed -n "/\"id\": \"$c\"/,/\"ips\"/s/.*\"imagens\": \([0-9]*\).*/\1/p" "$C/guiao-interiores.json")
  [ "$a" = "$b" ] || diz "AVISO  $c: interiores.py tem $a imagens e guiao-interiores.json diz $b; correr interiores.py --ancoras antes de gerar a página"
done

falhas=()
# corre <fase> <capítulo> <comando...>: uma linha no registo com início e fim; à segunda falha segue para o próximo
corre() {
  local fase=$1 cap=$2 ini t r tentativa reg="$R/registos/$1-$2.log"; shift 2
  for tentativa in 1 2; do
    ini=$(agora); t=$SECONDS; echo "$fase $cap desde $ini" > "$R/.agora"
    echo "== $ini  $*" >> "$reg"
    set -m; "$@" >> "$reg" 2>&1 & filho=$!; set +m        # grupo próprio, para parar o render e tudo o que ele lançou
    wait "$filho"; r=$?; filho=
    if [ $r -eq 0 ]; then echo "$ini -> $(agora)  v$V  $fase  $cap  ok  $((SECONDS - t)) s" | tee -a "$LOG"; return 0; fi
    echo "$ini -> $(agora)  v$V  $fase  $cap  FALHOU (saída $r, ver $reg)  $((SECONDS - t)) s" | tee -a "$LOG"
  done
  falhas+=("$fase:$cap"); return 1
}
# Falha também se o script acabar bem sem deixar o ficheiro prometido em $deixa
tracar() { "$PY" -u "$C/$1" "${@:2}" --fios "$FIOS" || return; [ -z "$deixa" ] || [ -s "$deixa" ] || { echo "não ficou $deixa"; return 1; }; }
qi=(${RES_IMAGEM:+--res $RES_IMAGEM} ${AMOSTRAS_IMAGEM:+--amostras $AMOSTRAS_IMAGEM})
qa=(${RES_IMAGEM:+--res $((${RES_IMAGEM#*x} * 4 / 5))x${RES_IMAGEM#*x}} ${AMOSTRAS_IMAGEM:+--amostras $AMOSTRAS_IMAGEM})     # ao alto, 4:5
qc=(${RES_CLIP:+--res $RES_CLIP} ${AMOSTRAS_CLIP:+--amostras $AMOSTRAS_CLIP})

diz "ARRANQUE  v$V  ${#lista[@]} capítulos: ${lista[*]}  -> $M"

# ---------------------------------------------------------------- 1. imagens finais
for c in "${lista[@]}"; do
  s=$(script_de "$c"); deixa=$(imagem_de "$c")
  [ -s "$deixa" ] || corre imagem "$c" tracar "$s" --capitulo "$c" --imagem-final --saida "$(dirname "$deixa")" "${qi[@]}"
  if [ "$c" = plantas ] || [ "$c" = materiais-interior ]; then           # materiais-exterior escreve as duas versões de uma vez
    deixa=$(imagem_de "$c-m")
    [ -s "$deixa" ] || corre imagem "$c-m" tracar "$s" --capitulo "$c" --vertical --imagem-final --saida "$(dirname "$deixa")" "${qa[@]}"
  fi
  for q in "$c" $(altos_de "$c"); do
    f=$(imagem_de "$q")
    if [ -s "$f" ] && { [ ! -s "$M/$q.webp" ] || [ "$f" -nt "$M/$q.webp" ]; }; then corre webp "$q" env SO_IMAGEM=1 "$C/montar-clips.sh" "$R" "$M" "$q"; fi
  done
done

# ---------------------------------------------------------------- 2. clips, pela ordem dos capítulos
for c in $CLIPS; do
  if tem "${lista[*]}" "$c" && [ ! -f "$R/.feito/clip-$c" ]; then
    [ -s "$(imagem_de "$c")" ] || { diz "SALTADO  v$V  clip  $c: não há imagem final"; falhas+=("clip:$c"); continue; }
    s=$(script_de "$c"); saida=$R; [ "$s" = interiores.py ] && saida=$R/$c
    deixa=; corre clip "$c" tracar "$s" --capitulo "$c" --perfil final --saida "$saida" "${qc[@]}" || continue
    touch "$R/.feito/clip-$c"
  fi
  # também os capítulos fora da lista cujo clip começa numa imagem refeita
  if [ -f "$R/.feito/clip-$c" ] && ! montado "$c"; then corre montagem "$c" "$C/montar-clips.sh" "$R" "$M" "$c"; fi
done

arruma
if [ ${#falhas[@]} -gt 0 ]; then diz "ACABOU COM FALHAS  v$V  ${falhas[*]}  (o mesmo comando volta a tentar só o que falta)"; exit 1; fi
n=0; for c in "${lista[@]}"; do if [ -s "$M/$c.webp" ] && { q=$(altos_de "$c"); [ -z "$q" ] || [ -s "$M/$q.webp" ]; } && { ! tem "$CLIPS" "$c" || montado "$c"; }; then n=$((n + 1)); fi; done
diz "FEITO  v$V  $n de ${#lista[@]} capítulos em $M ($(ls "$M" | wc -l) ficheiros)"
[ "$n" -eq ${#lista[@]} ]; exit
}
