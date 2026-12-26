"""Lista as imagens ímpares de um filme traçado só nas pares que convém traçar a sério: onde as duas pares vizinhas
diferem muito (SSIM abaixo do limiar), a interpolação por compensação de movimento perde, e a última imagem do filme,
se for ímpar, porque não há par a seguir para interpolar. Imprime os índices separados por vírgula (vazio se nenhum).
   python3 -I repasse.py <pasta com bNNNN.png> <N> [limiar=0.60]
Calibrado a 26 dez 2026 nas imagens 0 a 20 do bairro: com SSIM entre pares de 0,68 a interpolada ainda fica a 0,93 da real."""
import os, re, subprocess, sys
pasta, N = sys.argv[1], int(sys.argv[2]); lim = float(sys.argv[3]) if len(sys.argv) > 3 else 0.60
def ssim(a, b):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-i', a, '-i', b, '-lavfi', 'ssim', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.search(r'All:([0-9.]+)', r).group(1))
f = lambda i: os.path.join(pasta, 'b%04d.png' % i)
fora = []
for k in range(0, N - 2, 2):
    if os.path.exists(f(k + 1)) or not (os.path.exists(f(k)) and os.path.exists(f(k + 2))):
        continue
    if ssim(f(k), f(k + 2)) < lim:
        fora.append(k + 1)
if (N - 1) % 2 == 1 and not os.path.exists(f(N - 1)):
    fora.append(N - 1)
print(','.join(map(str, fora)))
