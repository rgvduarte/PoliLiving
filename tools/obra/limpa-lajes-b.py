"""Tira as manchas cor de areia da base da fachada no clip das lajes do B.
A câmara é fixa: onde um fotograma é quente (R-B alto) e a imagem final, no mesmo pixel, é cinzenta, o pixel passa
a ser o da imagem final, escalado pela luminância do fotograma (as sombras ficam). Lê e escreve vídeo em bruto por pipes."""
import sys, subprocess, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
src, final, dst = sys.argv[1:4]
W, H = 1920, 1080
F = np.asarray(Image.open(final).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
Fq = F[..., 0] - F[..., 2]                         # quente na final: areia do chão, tira da varanda
LF = F @ np.array([.2126, .7152, .0722], np.float32)
# só a banda da fachada do piso 0 (y 74 a 92 %), onde a mancha aparece
sel = (Fq > 4) & (Fq < 16) & (LF > 120); sel[:int(H * .70)] = False; sel[int(H * .93):] = False
TINTA = (F[sel] / LF[sel][:, None]).mean(axis=0).astype(np.float32)   # cor normalizada do betão limpo
banda = np.zeros((H, W), np.float32); banda[int(H * .70):int(H * .93), int(W * .20):int(W * .62)] = 1
ler = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
esc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                        '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-bf', '2', '-g', '24', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                        '-colorspace', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', '-an', dst], stdin=subprocess.PIPE)
n = 0; tocados = 0
while True:
    b = ler.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    q = a[..., 0] - a[..., 2]
    w = np.clip((q - Fq - 6) / 10, 0, 1) * banda      # mais quente agora do que a final no mesmo pixel (a mancha); sombras e objetos cinzentos ficam de fora
    w = np.clip(uniform_filter(w, 7) * 2.5, 0, 1)      # alarga 3 px para apanhar o bordo esbatido
    w *= min(1.0, max(0.0, (n - 30) / 12))             # antes do fotograma 30 a laje e os painéis do piso 0 ainda não estão no sítio e a areia do chão vê-se de verdade
    w = uniform_filter(w, 3)
    if w.max() > 0:
        L = a @ np.array([.2126, .7152, .0722], np.float32)
        r = LF / np.maximum(L, 1)
        Ln = np.where((r >= 0.88) & (r <= 1.40), LF, L)       # a mancha escurece um pouco: fica com a luz da final; sombras e detalhes diferentes ficam com a sua
        novo = Ln[..., None] * TINTA                          # só o tom do betão, sem copiar o desenho da final
        a = a * (1 - w[..., None]) + novo * w[..., None]
        tocados += int((w > .5).sum())
    esc.stdin.write(np.clip(a + .5, 0, 255).astype(np.uint8).tobytes()); n += 1
ler.stdout.close(); esc.stdin.close(); esc.wait()
print(n, 'fotogramas,', tocados, 'pixels corrigidos')
