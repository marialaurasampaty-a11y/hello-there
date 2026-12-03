"""Mockups (PNG com transparência) a partir das páginas reais do entregável.
Saída: criativos/mockups/mockup_capa3d.png, mockup_dispositivos.png, mockup_hero.png, selo_100.png
"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PG = os.path.join(ROOT, 'entregavel'); OUT = os.path.join(ROOT, 'mockups'); os.makedirs(OUT, exist_ok=True)
FT = os.path.join(ROOT, 'fontes')
page = lambda n: Image.open(os.path.join(PG, f'pagina_{n:02d}.png')).convert('RGBA')
CORAL = (255, 107, 107); YELLOW = (255, 200, 61); INK = (40, 36, 64)

def coeffs(dst, src):
    A = []; B = []
    for (x, y), (X, Y) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]; B += [X, Y]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def warp(img, quad, size):
    """Mapeia img (retângulo) para o quadrilátero quad (TL,TR,BR,BL) num canvas de tamanho size."""
    w, h = img.size
    return img.transform(size, Image.PERSPECTIVE, coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)]), Image.BICUBIC)

def shadow(layer, blur=28, off=(18, 26), alpha=110):
    a = layer.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh = Image.new('RGBA', layer.size, (20, 15, 40, 0)); sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new('RGBA', layer.size, (0, 0, 0, 0)); out.alpha_composite(sh, off); return out

def rounded(img, r):
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), r, fill=255)
    o = img.copy(); o.putalpha(m); return o

def selo(size=420):
    S = 2; n = size * S; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = n / 2; r = n * 0.40
    for k in range(24):
        a = math.radians(k * 15); x, y = c + r * math.cos(a), c + r * math.sin(a); rr = n * 0.075
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=CORAL)
    d.ellipse((c - r, c - r, c + r, c + r), fill=CORAL, outline=(255, 255, 255), width=int(n * 0.025))
    f1 = ImageFont.truetype(os.path.join(FT, 'Fredoka-Bold.ttf'), int(n * 0.26)); f2 = ImageFont.truetype(os.path.join(FT, 'Fredoka-Bold.ttf'), int(n * 0.12))
    d.text((c, c - n * 0.06), '100+', font=f1, fill=(255, 255, 255), anchor='mm'); d.text((c, c + n * 0.16), 'GAMES', font=f2, fill=YELLOW, anchor='mm')
    return im.resize((size, size), Image.LANCZOS)

def capa3d(canvas=(1400, 1400)):
    W, H = canvas; out = Image.new('RGBA', canvas, (0, 0, 0, 0))
    # folhas em leque atrás
    for n, ang, dx, dy in [(9, 22, 300, -30), (7, 12, 210, -50), (5, 3, 120, -60)]:
        p = page(n).resize((700, 906), Image.LANCZOS)
        p = Image.new('RGBA', (1100, 1100), (0, 0, 0, 0)); pp = page(n).resize((700, 906), Image.LANCZOS)
        p.alpha_composite(pp, (200, 97)); p = p.rotate(-ang, resample=Image.BICUBIC, center=(550, 1003))
        L = Image.new('RGBA', canvas, (0, 0, 0, 0)); L.alpha_composite(p, (int(W / 2 - 550 + dx - 120), int(H / 2 - 550 + dy)))
        out.alpha_composite(shadow(L, 22, (10, 14), 80)); out.alpha_composite(L)
    # capa em perspectiva + espessura (bloco de folhas)
    cov = page(1)
    x0, y0 = 250, 230; q = [(x0, y0 + 30), (x0 + 720, y0), (x0 + 720, y0 + 960), (x0, y0 + 930 + 30)]
    L = Image.new('RGBA', canvas, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k in range(18, 0, -1):     # páginas empilhadas (borda)
        g = 236 - (k % 3) * 10
        d.polygon([(px + k * 1.6, py + k * 1.9) for px, py in q], fill=(g, g, g + 6, 255))
    L.alpha_composite(warp(cov, q, canvas))
    hl = Image.new('RGBA', canvas, (0, 0, 0, 0)); ImageDraw.Draw(hl).polygon([q[0], (q[0][0] + 26, q[0][1]), (q[3][0] + 26, q[3][1]), q[3]], fill=(0, 0, 0, 40))
    L.alpha_composite(hl)
    out.alpha_composite(shadow(L, 30, (24, 30), 120)); out.alpha_composite(L)
    # o selo 100+ já está impresso na capa (evita selo duplicado)
    bb = out.getbbox(); return out.crop(bb)

def tablet(n, w=760):
    p = page(n); h = int(w * p.height / p.width); bez = 38
    t = Image.new('RGBA', (w + 2 * bez, h + 2 * bez), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, t.width - 1, t.height - 1), 60, fill=(34, 34, 44, 255))
    d.rounded_rectangle((6, 6, t.width - 7, t.height - 7), 56, outline=(90, 90, 105, 255), width=3)
    t.alpha_composite(rounded(p.resize((w, h), Image.LANCZOS), 18), (bez, bez))
    d.ellipse((t.width / 2 - 7, 14, t.width / 2 + 7, 28), fill=(70, 70, 85, 255)); return t

def phone(n, w=380):
    p = page(n); scr_h = int(w * 2.05); bez = 20
    t = Image.new('RGBA', (w + 2 * bez, scr_h + 2 * bez), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, t.width - 1, t.height - 1), 64, fill=(30, 30, 38, 255))
    scr = Image.new('RGBA', (w, scr_h), (245, 245, 250, 255))
    pp = p.resize((w - 24, int((w - 24) * p.height / p.width)), Image.LANCZOS); scr.alpha_composite(pp, (12, 90))
    pp2 = page(n + 1).resize(pp.size, Image.LANCZOS); scr.alpha_composite(pp2, (12, 90 + pp.height + 14))
    t.alpha_composite(rounded(scr, 46), (bez, bez)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((t.width / 2 - 60, bez + 14, t.width / 2 + 60, bez + 46), 16, fill=(30, 30, 38, 255)); return t

def dispositivos(canvas=(1500, 1300)):
    out = Image.new('RGBA', canvas, (0, 0, 0, 0))
    t = tablet(7).rotate(-6, resample=Image.BICUBIC, expand=True)
    L = Image.new('RGBA', canvas, (0, 0, 0, 0)); L.alpha_composite(t, (80, 60)); out.alpha_composite(shadow(L)); out.alpha_composite(L)
    ph = phone(4).rotate(5, resample=Image.BICUBIC, expand=True)
    L = Image.new('RGBA', canvas, (0, 0, 0, 0)); L.alpha_composite(ph, (canvas[0] - ph.width - 60, canvas[1] - ph.height - 20)); out.alpha_composite(shadow(L)); out.alpha_composite(L)
    return out.crop(out.getbbox())

def hero(canvas=(1700, 1500)):
    out = Image.new('RGBA', canvas, (0, 0, 0, 0))
    t = tablet(2, 620).rotate(-8, resample=Image.BICUBIC, expand=True)
    L = Image.new('RGBA', canvas, (0, 0, 0, 0)); L.alpha_composite(t, (canvas[0] - t.width - 40, 260)); out.alpha_composite(shadow(L)); out.alpha_composite(L)
    c = capa3d(); c = c.resize((int(c.width * 1.0), int(c.height * 1.0)), Image.LANCZOS)
    out.alpha_composite(c, (40, canvas[1] - c.height - 20))
    return out.crop(out.getbbox())

if __name__ == '__main__':
    selo(500).save(os.path.join(OUT, 'selo_100.png'))
    capa3d().save(os.path.join(OUT, 'mockup_capa3d.png'))
    dispositivos().save(os.path.join(OUT, 'mockup_dispositivos.png'))
    hero().save(os.path.join(OUT, 'mockup_hero.png'))
    # prancha de conferência em fundo claro
    ims = [Image.open(os.path.join(OUT, f)) for f in ('mockup_capa3d.png', 'mockup_dispositivos.png', 'mockup_hero.png')]
    ims = [i.resize((int(i.width * 600 / i.height), 600), Image.LANCZOS) for i in ims]
    sheet = Image.new('RGBA', (sum(i.width for i in ims) + 80, 640), (250, 246, 236, 255)); x = 20
    for i in ims: sheet.alpha_composite(i, (x, 20)); x += i.width + 20
    sheet.convert('RGB').save('/tmp/claude-0/prancha_mockups.png'); print('ok')
