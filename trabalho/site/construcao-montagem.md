# construcao.mp4 (poli.living, passo "Feito em fábrica.")
Seis filmes da apresentação de Pombal, por ordem de obra, a 4,2x (10 s; antes 1,4x e 2,5x), 24 fps, 1920x1080, crf 20:
terreno, nucleo, paredes, lajes, fachada (docs/obra-pombal-7f3k/media) e varandas com guardas verticais (media-final/varandas.mp4, 30 dez 2026).
ffmpeg ... -filter_complex "[0:v][1:v][2:v][3:v][4:v][5:v]concat=n=6:v=1:a=0,setpts=PTS/4.2,fps=24,format=yuv420p[v]"
