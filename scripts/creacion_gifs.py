import sys, numpy as np
from PIL import Image, ImageOps
# uso: python creacion_gifs.py imagen carpeta_salida [ancho alto cx cy [colores]]
# (cx, cy) = punto donde nace la chispa, en coordenadas de la imagen escalada
src, out = sys.argv[1], sys.argv[2]
W, H, cx, cy = (map(int, sys.argv[3:7]) if len(sys.argv) > 6 else (900, 408, 338, 183))
COLORES = int(sys.argv[7]) if len(sys.argv) > 7 else 128   # menos colores = GIF más livianos
TW, TH = W // 3, H // 3
im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS)
color = np.asarray(im).astype(np.float32)
sep = np.asarray(ImageOps.colorize(ImageOps.grayscale(im), '#140d06', '#d9c7a0')).astype(np.float32) * 0.85
yy, xx = np.mgrid[0:H, 0:W]
dist = np.hypot(xx - cx, (yy - cy) * 1.15)
maxd = dist.max() + 80

def frame(t_wave, spark, fade=1.0):
    # t_wave: radio de la onda de color; spark: intensidad del destello
    edge = 70.0
    m = np.clip((t_wave - dist) / edge, 0, 1)[..., None] * fade
    img = sep * (1 - m) + color * m
    ring = np.exp(-((dist - t_wave) / 18.0) ** 2)[..., None] * (0.55 if 0 < t_wave < maxd else 0) * fade
    glow = np.exp(-(dist / (14 + 30 * spark)) ** 2)[..., None] * spark
    gold = np.array([255, 226, 150], np.float32)
    img = img + (gold - img) * np.clip(ring + glow, 0, 1)
    return np.clip(img, 0, 255).astype(np.uint8)

frames, durs = [], []
for i in range(12):                      # chispa en la punta de los dedos
    s = (i / 11) ** 1.5
    frames.append(frame(0, s)); durs.append(70)
for i in range(1, 31):                   # onda de color desde las manos
    p = i / 30; r = maxd * (1 - (1 - p) ** 2)
    frames.append(frame(r, max(0, 1 - p * 1.5))); durs.append(60)
frames.append(frame(maxd + 100, 0)); durs.append(4500)   # pausa a todo color
for i in range(1, 13):                   # vuelve lentamente a sepia
    f = 1 - i / 12
    frames.append(frame(maxd + 100, 0, f)); durs.append(80)
durs[-1] = 1200

# una sola paleta por cuadro completo: así no se notan los cortes entre piezas
pal = [Image.fromarray(f).quantize(colors=COLORES, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
names = [['01','02','03'],['04','05','06'],['07','08','09']]
for r in range(3):
    for c in range(3):
        tiles = [f.crop((c*TW, r*TH, (c+1)*TW, (r+1)*TH)) for f in pal]
        p = f'{out}/pieza-{names[r][c]}.gif'
        tiles[0].save(p, save_all=True, append_images=tiles[1:], duration=durs, loop=0, optimize=True, disposal=1)
