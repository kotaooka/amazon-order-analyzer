from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / 'icons'
BG2, WHITE, ORANGE, YELLOW = (35, 47, 62), (255, 255, 255), (255, 153, 0), (255, 216, 20)

def draw(size, maskable=False):
    s = 4 * size
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if maskable:
        d.rectangle([0, 0, s, s], fill=BG2)
    else:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=s * 0.2, fill=BG2)
    c = s / 2
    u = s * (0.72 if maskable else 1.0)
    w = 0.15 * u
    gap = 0.05 * u
    base = c + 0.24 * u
    x = c - (3 * w + 2 * gap) / 2
    for h, cap in [(0.24, 0.07), (0.38, 0.09), (0.56, 0.12)]:
        top = base - h * u
        d.rounded_rectangle([x, top, x + w, base], radius=w * 0.12, fill=WHITE)
        d.rounded_rectangle([x, top, x + w, top + cap * u], radius=w * 0.12, fill=ORANGE)
        d.rectangle([x, top + cap * u * 0.5, x + w, top + cap * u], fill=ORANGE)
        x += w + gap
    d.rounded_rectangle([c - 0.3 * u, base + 0.06 * u, c + 0.3 * u, base + 0.12 * u], radius=0.03 * u, fill=YELLOW)
    return im.resize((size, size), Image.LANCZOS)

OUT.mkdir(exist_ok=True)
draw(512).save(OUT / 'icon-512.png')
draw(192).save(OUT / 'icon-192.png')
draw(512, maskable=True).save(OUT / 'icon-maskable-512.png')
im = draw(180)
bg = Image.new('RGBA', im.size, BG2 + (255,)); bg.alpha_composite(im); bg.convert('RGB').save(OUT / 'apple-touch-icon.png')
