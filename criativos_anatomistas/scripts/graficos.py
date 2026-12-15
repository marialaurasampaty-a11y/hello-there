"""Gera as cenas animadas (1080x1920, 30 fps) com as folhas dos PDFs do produto, em gravacoes/*.mp4.
O conteúdo fica entre y≈500 e y≈1500: em cima fica a frase do topo e embaixo a legenda.
Uso: python3 graficos.py [nome ...]   (sem nome: gera todas)
"""
import os, sys, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from util import ease, ease_out, lerp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PG, GR, FT = (os.path.join(ROOT, d) for d in ('pdf_paginas', 'gravacoes', 'fontes'))
VW, VH, FPS, DUR = 1080, 1920, 30, 7.0
PURPLE, PURPLE_D, YELLOW, WHITE, GREEN, PINK = (124, 72, 214), (84, 40, 160), (255, 214, 0), (255, 255, 255), (40, 185, 100), (224, 85, 154)
font = lambda s, n='Baloo2-ExtraBold.ttf': ImageFont.truetype(os.path.join(FT, n), s)
def back(x, s=1.70158): x = min(1, max(0, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1

def lilac_bg(seed=3):
    y, x = np.mgrid[0:VH, 0:VW].astype(np.float32); r = np.sqrt((x - VW / 2) ** 2 + (y - 1000) ** 2) / 1300
    c0, c1 = np.array([252, 248, 255]), np.array([226, 212, 252])
    img = Image.fromarray((c0 + (c1 - c0) * r[..., None].clip(0, 1)).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    cols = [(232, 71, 79), (242, 140, 40), (124, 92, 224), (43, 168, 160), (59, 111, 216), (224, 85, 154)]
    for _ in range(46):
        x0, y0 = rng.randint(0, VW), rng.randint(0, VH); s = rng.randint(8, 16); c = rng.choice(cols) + (110,)
        if rng.random() < 0.5: d.ellipse((x0, y0, x0 + s, y0 + s), fill=c)
        else: d.rounded_rectangle((x0, y0, x0 + s * 2, y0 + s * 0.8), 4, fill=c)
    return img
BG = lilac_bg()

def page(name, w):
    im = Image.open(os.path.join(PG, name + '.jpg')).convert('RGB'); h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS).convert('RGBA'); m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=255); im.putalpha(m)
    bd = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(bd).rounded_rectangle((0, 0, w - 1, h - 1), 22, outline=(255, 255, 255, 255), width=8)
    im.alpha_composite(bd); return im

def place(base, im, cx, cy, s=1.0, rot=0.0, a=1.0, sh=True):
    if s <= 0.01 or a <= 0: return
    if s != 1: im = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    if sh:
        S = Image.new('RGBA', im.size, (50, 20, 90, 0)); S.putalpha(im.split()[3].point(lambda v: int(v * 0.32)))
        pad = 40; S2 = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); S2.alpha_composite(S, (pad, pad))
        S2 = S2.filter(ImageFilter.GaussianBlur(18)); base.alpha_composite(S2, (int(cx - im.width / 2 - pad + 10), int(cy - im.height / 2 - pad + 22)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pill(text, size=64, fill=PURPLE, fg=WHITE):
    f = font(size); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1))); tw = d0.textlength(text, f)
    w, h = int(tw + 80), int(size * 1.45); im = Image.new('RGBA', (w, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 10, w, h + 10), h // 2, fill=PURPLE_D if fill == PURPLE else (190, 150, 0)); d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill)
    d.text((w / 2, h / 2 + size * 0.06), text, font=f, fill=fg, anchor='mm'); return im

def sparkle(base, t, pts, seed=0):
    d = ImageDraw.Draw(base); rng = random.Random(seed)
    for (x, y) in pts:
        ph = rng.random() * 6; s = 10 + 12 * (0.5 + 0.5 * math.sin(t * 4 + ph)); c = (255, 196, 0, 230)
        d.polygon([(x, y - s * 2), (x + s * 0.45, y - s * 0.45), (x + s * 2, y), (x + s * 0.45, y + s * 0.45), (x, y + s * 2), (x - s * 0.45, y + s * 0.45), (x - s * 2, y), (x - s * 0.45, y - s * 0.45)], fill=c)

# ---------------- cenas
CAPA = page('livro-01', 700)
def capa_f(esq='bonus1-01', dir='bonus2-07'):
    E, D = page(esq, 430), page(dir, 430)
    def f(t): return capa(t, E, D)
    return f
def capa(t, E=None, D=None):
    im = BG.copy(); u = ease_out(t / 0.6); E = E or page('bonus1-01', 430); D = D or page('bonus2-07', 430)
    place(im, E, lerp(540, 250, u), 1030, rot=lerp(0, 12, u), a=min(1, t / 0.3))
    place(im, D, lerp(540, 830, u), 1030, rot=lerp(0, -12, u), a=min(1, t / 0.3))
    s = lerp(0.6, 1.0, back(t / 0.55)) * (1 + 0.015 * math.sin(t * 2)); place(im, CAPA, 540, 1010 + 8 * math.sin(t * 1.6), s=s, rot=1.5 * math.sin(t * 1.2))
    sparkle(im, t, [(150, 620), (930, 600), (140, 1420), (950, 1440)]); return im

GRADE = [page(f'livro-{k:02d}', 300) for k in range(2, 47)]
def grade_f(nomes, rotulo='45 ATIVIDADES'):
    G = [page(n, 300) for n in nomes]
    def f(t): return grade(t, G, rotulo)
    return f
def grade(t, G=None, rotulo='45 ATIVIDADES'):
    im = BG.copy(); col_x = [195, 540, 885]; gap = 410; off = t * 150
    for i, p in enumerate(G or GRADE):
        c = i % 3; r = i // 3; y = 520 + r * gap - off - (gap / 2 if c == 1 else 0) + (1 - ease_out(t / 0.5)) * 500
        if -300 < y < VH + 300: place(im, p, col_x[c], y, rot=(-3, 2, -2)[c])
    pl = pill(rotulo, 84, fill=YELLOW, fg=PURPLE_D); place(im, pl, 540, 1440, s=back((t - 0.3) / 0.4) * (1 + 0.03 * math.sin(t * 5)), sh=True)
    return im

def folha(name, rot0=-4):
    P = page(name, 760)
    def f(t):
        im = BG.copy(); u = ease_out(t / 0.45)
        place(im, P, 540, lerp(1500, 1000, u), s=1.0 + 0.05 * t / DUR, rot=lerp(rot0 * 3, rot0 * 0.4, u)); return im
    return f

def leque(names, label):
    P = [page(n, 520) for n in names]; k = len(P)
    def f(t):
        im = BG.copy()
        for i, p in enumerate(P):
            u = ease_out((t - i * 0.12) / 0.55); ang = (i - (k - 1) / 2) * 11; x = 540 + (i - (k - 1) / 2) * 150
            place(im, p, lerp(540, x, u), lerp(1700, 1000 + abs(i - (k - 1) / 2) * 30, u), rot=lerp(0, -ang, u), a=min(1, u * 3))
        pl = pill(label, 70); place(im, pl, 540, 1470, s=back((t - 0.6) / 0.4) * (1 + 0.03 * math.sin(t * 5)))
        return im
    return f

# plataforma: lista de atividades com ✓ aparecendo e barra de progresso subindo
ATIV = [('livro-15', 'Vamos colorir: Coração'), ('livro-07', 'Pulmões e estômago'), ('livro-41', 'Vamos completar'), ('livro-31', 'Vamos desenhar'), ('livro-26', 'Vamos colorir: Cérebro')]
TH = {n: page(n, 120) for n, _ in ATIV}
def check(d, cx, cy, r, on):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN if on else (235, 230, 245), outline=None if on else (200, 190, 225), width=4)
    if on: d.line([(cx - r * 0.45, cy + 2), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=WHITE, width=9, joint='curve')
def plataforma(t, ATIV=ATIV, TH=TH, titulo='Pequenos Anatomistas', sub='Seu progresso'):
    im = BG.copy(); u = ease_out(t / 0.5); x0, y0, w, h = 110, int(lerp(700, 500, u)), 860, 1000
    card = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, w, h), 46, fill=WHITE); d.rounded_rectangle((0, 0, w, 150), 46, fill=PURPLE); d.rectangle((0, 100, w, 150), fill=PURPLE)
    d.text((48, 75), titulo, font=font(58), fill=WHITE, anchor='lm')
    done = sum(1 for i in range(len(ATIV)) if t > 0.9 + i * 0.85); prog = 0.18 + 0.12 * min(done, 4) + 0.1 * min(1, max(0, (t - 0.9) / (0.85 * 4)))
    d.text((48, 210), sub, font=font(40), fill=(90, 70, 130), anchor='lm'); d.text((w - 48, 210), f'{int(prog * 45)}/45', font=font(40), fill=PURPLE, anchor='rm')
    d.rounded_rectangle((48, 245, w - 48, 285), 20, fill=(236, 230, 250)); d.rounded_rectangle((48, 245, 48 + max(40, (w - 96) * prog), 285), 20, fill=GREEN)
    for i, (n, lab) in enumerate(ATIV):
        y = 330 + i * 130; d.rounded_rectangle((36, y, w - 36, y + 112), 26, fill=(248, 245, 255))
        th = TH[n]; s = 96 / th.height; tt = th.resize((int(th.width * s), 96)); card.alpha_composite(tt, (54, y + 8))
        d.text((54 + tt.width + 28, y + 56), lab, font=font(40), fill=(60, 40, 100), anchor='lm')
        on = t > 0.9 + i * 0.85; check(d, w - 96, y + 56, 34, on)
    place(im, card, x0 + w / 2, y0 + h / 2, a=min(1, t / 0.3))
    # confete a cada ✓
    dd = ImageDraw.Draw(im); rng = random.Random(7)
    for i in range(len(ATIV)):
        tc = 0.9 + i * 0.85; v = t - tc
        if 0 < v < 0.9:
            cy = y0 + 330 + i * 130 + 56; cx = x0 + w - 96
            for _ in range(22):
                a = rng.uniform(0, 2 * math.pi); sp = rng.uniform(180, 420); c = rng.choice([(232, 71, 79), (242, 140, 40), (124, 92, 224), (43, 168, 160), (255, 200, 0)])
                px, py = cx + math.cos(a) * sp * v, cy + math.sin(a) * sp * v + 500 * v * v; s = 9
                dd.rectangle((px - s, py - s / 2, px + s, py + s / 2), fill=c + (int(255 * (1 - v / 0.9)),))
    return im

# folha "Vamos colorir: coração" sendo pintada de verdade, com lápis de cor vermelho percorrendo o desenho
def colorindo_coracao(pagina='livro-15', mascara='coracao_mascara.png', base=(226, 58, 70), azul_xy=(245, 520), caixa=(110, 560, 290, 780), lapis_cor=(214, 40, 52), tempos=(0.35, 2.9)):
    src = Image.open(os.path.join(PG, pagina + '.jpg')).convert('RGB'); W, H = src.size
    m = np.array(Image.open(os.path.join(ROOT, 'mockups', mascara))) > 127
    yy, xx = np.mgrid[0:H, 0:W]; rng = np.random.default_rng(4)
    col = np.zeros((H, W, 3), np.float32); col[:] = base
    if azul_xy: azul = (xx < azul_xy[0]) & (yy < azul_xy[1]); col[azul] = (74, 118, 222)   # veia cava em azul, resto vermelho
    col *= (0.86 + 0.14 * rng.random((H, W)))[..., None]                                   # textura de lápis de cor
    tinta = Image.fromarray(col.clip(0, 255).astype(np.uint8))
    # caminho do lápis: zigue-zague em diagonal cobrindo o coração
    x0, x1, y0, y1 = caixa; pts = []; rows = 16
    for r in range(rows + 1):
        y = y0 + (y1 - y0) * r / rows; a, b = (x0, x1) if r % 2 == 0 else (x1, x0); pts += [(a, y - 28), (b, y + 28)]
    seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]; L = sum(seg)
    def ponto(d):
        for (p, q), s in zip(zip(pts, pts[1:]), seg):
            if d <= s: k = d / s; return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
            d -= s
        return pts[-1]
    lapis = Image.new('RGBA', (60, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lapis)
    d.rectangle((6, 90, 54, 420), fill=lapis_cor); d.rectangle((6, 90, 22, 420), fill=(240, 80, 88))
    d.polygon([(6, 90), (54, 90), (30, 8)], fill=(238, 200, 150)); d.polygon([(22, 40), (38, 40), (30, 8)], fill=(200, 30, 45))
    lapis = lapis.rotate(-35, resample=Image.BICUBIC, expand=True)
    T0, T1 = tempos
    def f(t):
        im = BG.copy(); u = ease_out(t / 0.45); prog = min(1, max(0, (t - T0) / (T1 - T0)))
        rev = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(rev); dd = prog * L; acc = 0; cur = pts[0]
        for (p, q), s in zip(zip(pts, pts[1:]), seg):
            if acc >= dd: break
            e = q if acc + s <= dd else ponto(dd); dr.line([p, e], fill=255, width=92, joint='curve'); cur = e; acc += s
        if prog >= 1: rev = Image.new('L', (W, H), 255)
        alpha = Image.fromarray((np.array(rev) * m).astype(np.uint8))
        pg = src.copy(); pg.paste(Image.composite(Image.fromarray(np.minimum(np.array(tinta), np.array(src))), pg, alpha))
        P = pg.convert('RGBA'); s = 760 / W; P = P.resize((760, int(H * s)), Image.LANCZOS)
        mk = Image.new('L', P.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, P.width - 1, P.height - 1), 22, fill=255); P.putalpha(mk)
        ImageDraw.Draw(P).rounded_rectangle((0, 0, P.width - 1, P.height - 1), 22, outline=(255, 255, 255, 255), width=8)
        cy = lerp(1500, 1000, u); place(im, P, 540, cy, rot=lerp(-9, -1.2, u))
        if 0 < prog < 1:   # lápis sobre o ponto atual (coordenadas da folha -> tela)
            px, py = cur; sx = 540 + (px - W / 2) * s; sy = cy + (py - H / 2) * s
            im.alpha_composite(lapis, (int(sx - 18), int(sy - 6)))
        if prog >= 1: sparkle(im, t, [(250, 640), (720, 620), (300, 1200)], seed=2)
        return im
    return f

ATIV3 = [('livro-27', 'Vamos colorir: Cérebro'), ('livro-22', 'Vamos colorir: Rins'), ('livro-44', 'Vamos completar: Boca'), ('livro-35', 'Vamos desenhar: Pulmões'), ('livro-10', 'Pele, ossos e músculos')]
TH3 = {n: page(n, 120) for n, _ in ATIV3}
CENAS = {
    'capa_ferias': capa_f('bonus1-10', 'bonus2-18'),
    'grade_ferias': grade_f([f'livro-{k:02d}' for k in list(range(13, 47)) + list(range(2, 13))]),
    'plataforma_trilha': lambda t: plataforma(t, ATIV3, TH3, 'Trilha de aprendizado', 'Atividades feitas'),
    'colorindo_cerebro': colorindo_coracao('livro-27', 'cerebro_mascara.png', base=(238, 120, 160), azul_xy=None, caixa=(150, 590, 295, 740), lapis_cor=(226, 90, 140), tempos=(0.2, 1.9)),
    'folha_pele': folha('livro-10', -3), 'folha_rins': folha('livro-22', 3),
    'imprimir': leque(['livro-22', 'livro-35', 'livro-44', 'livro-19', 'livro-09'], 'BAIXE E IMPRIMA'),
    'flashcards2': leque(['bonus1-03', 'bonus1-04', 'bonus1-06', 'bonus1-07', 'bonus1-10'], '80 FLASHCARDS'),
    'colecao2': leque(['bonus2-21', 'bonus2-25', 'bonus2-18', 'bonus2-31', 'bonus2-09'], '+30 DESENHOS PARA COLORIR'),
    'colorindo_coracao': colorindo_coracao(),
    'capa': capa, 'grade': grade, 'plataforma': plataforma,
    'folha_orgaos': folha('livro-07', -3), 'folha_coracao_colorir': folha('livro-15', 3), 'folha_desenhar': folha('livro-31', -3),
    'folha_completar': folha('livro-41', 3), 'folha_pulmoes': folha('bonus2-25', -3), 'folha_digestorio': folha('bonus2-07', 3),
    'flashcards': leque(['bonus1-01', 'bonus1-09', 'bonus1-05', 'bonus1-08', 'bonus1-02'], '80 FLASHCARDS'),
    'colecao': leque(['bonus2-28', 'bonus2-17', 'bonus2-08', 'bonus2-01', 'bonus2-34'], '+36 PÁGINAS PARA COLORIR'),
}

def render(nome, fn):
    out = os.path.join(GR, f'g_{nome}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)): p.stdin.write(fn(f / FPS).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('ok', out)

if __name__ == '__main__':
    nomes = sys.argv[1:] or list(CENAS)
    if nomes[0] == '--quadro':   # quadro único para inspeção: --quadro nome t
        CENAS[nomes[1]](float(nomes[2])).convert('RGB').save(os.path.join(os.environ.get('QDIR', '/tmp'), f'g_{nomes[1]}.png')); sys.exit()
    for n in nomes: render(n, CENAS[n])
