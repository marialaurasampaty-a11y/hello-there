"""Cenas animadas (1080x1920, 30 fps) com as folhas de etiquetas, em gravacoes/g_*.mp4, e o mockup do cartão final.
Uso: python3 graficos.py [nome ...]   (sem nome: gera todas)   |   --hero (gera mockups/mockup_hero.png)
"""
import os, sys, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from util import ease, ease_out, lerp, light_bg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PG, GR, FT, MK = (os.path.join(ROOT, d) for d in ('pdf_paginas', 'gravacoes', 'fontes', 'mockups'))
VW, VH, FPS, DUR = 1080, 1920, 30, 6.0
BLUE, BLUE_D, YELLOW, WHITE, NAVY, PINK = (37, 99, 235), (24, 64, 170), (255, 214, 0), (255, 255, 255), (30, 41, 82), (224, 85, 154)
font = lambda s, n='Baloo2-ExtraBold.ttf': ImageFont.truetype(os.path.join(FT, n), s)
def back(x, s=1.70158): x = min(1, max(0, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1
BG = light_bg(3)

def page(name, w, r=20):
    im = Image.open(os.path.join(PG, name + '.jpg')).convert('RGB'); h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS).convert('RGBA'); m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); im.putalpha(m); return im

def place(base, im, cx, cy, s=1.0, rot=0.0, a=1.0, sh=True):
    if s <= 0.01 or a <= 0: return
    if s != 1: im = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    if sh:
        S = Image.new('RGBA', im.size, (20, 30, 80, 0)); S.putalpha(im.split()[3].point(lambda v: int(v * 0.30)))
        pad = 40; S2 = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); S2.alpha_composite(S, (pad, pad))
        S2 = S2.filter(ImageFilter.GaussianBlur(18)); base.alpha_composite(S2, (int(cx - im.width / 2 - pad + 10), int(cy - im.height / 2 - pad + 22)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pill(text, size=64, fill=BLUE, fg=WHITE, sombra=BLUE_D):
    f = font(size); tw = ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(text, f)
    w, h = int(tw + 80), int(size * 1.45); im = Image.new('RGBA', (w, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 10, w, h + 10), h // 2, fill=sombra); d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill)
    d.text((w / 2, h / 2 + size * 0.06), text, font=f, fill=fg, anchor='mm'); return im

def sparkle(base, t, pts, seed=0):
    d = ImageDraw.Draw(base); rng = random.Random(seed)
    for (x, y) in pts:
        ph = rng.random() * 6; s = 10 + 12 * (0.5 + 0.5 * math.sin(t * 4 + ph))
        d.polygon([(x, y - s * 2), (x + s * 0.45, y - s * 0.45), (x + s * 2, y), (x + s * 0.45, y + s * 0.45), (x, y + s * 2), (x - s * 0.45, y + s * 0.45), (x - s * 2, y), (x - s * 0.45, y - s * 0.45)], fill=(255, 196, 0, 230))

NOMES = ['lucas', 'maria', 'pedro']

def leque_f(label, w=520):
    P = {n: page(n + '-1', w) for n in NOMES}
    def f(t):
        im = BG.copy(); u = ease_out(t / 0.7)
        place(im, P['maria'], lerp(540, 250, u), 1010 + lerp(0, 30, u), rot=lerp(0, 11, u), a=min(1, t / 0.25))
        place(im, P['pedro'], lerp(540, 830, u), 1010 + lerp(0, 30, u), rot=lerp(0, -11, u), a=min(1, t / 0.25))
        place(im, P['lucas'], 540, 990 + 8 * math.sin(t * 1.6), s=lerp(0.7, 1.0, back(t / 0.5)), rot=1.2 * math.sin(t * 1.3))
        pl = pill(label, 66); place(im, pl, 540, 1440, s=back((t - 0.5) / 0.4) * (1 + 0.03 * math.sin(t * 5)))
        sparkle(im, t, [(140, 600), (940, 590), (130, 1380), (950, 1400)]); return im
    return f

def folha_f(nome, label):
    P = page(nome + '-1', 760)
    def f(t):
        im = BG.copy(); z = lerp(0.85, 1.0, back(t / 0.5)) * (1 + 0.04 * ease(t / DUR))
        place(im, P, 540, 990 + 6 * math.sin(t * 1.5), s=z, rot=lerp(-6, -2, ease_out(t / 0.8)))
        pl = pill(label, 64, fill=YELLOW, fg=NAVY, sombra=(190, 150, 0)); place(im, pl, 540, 1450, s=back((t - 0.4) / 0.4) * (1 + 0.03 * math.sin(t * 5)))
        sparkle(im, t, [(150, 620), (930, 600)]); return im
    return f

def digitando_f(nome='Lucas', t_tipo=(0.25, 1.4), t_tema=1.75, t_gerar=2.2, t_folha=2.55):
    PW, PH, PX, PY = 600, 1130, 540, 1000          # celular
    SW, SH = PW - 44, PH - 44
    folha = page(nome.lower() + '-1', SW - 40, r=10)
    temas = [('lucas', 'Trator'), ('maria', 'Moranguinho'), ('pedro', 'Astronauta')]
    icons = {}
    for n, _ in temas:
        p = Image.open(os.path.join(PG, n + '-1.jpg')).convert('RGB'); W, H = p.size
        icons[n] = p.crop((int(W * 0.035), int(H * 0.055), int(W * 0.165), int(H * 0.185))).resize((96, 96), Image.LANCZOS)
    def f(t):
        im = BG.copy()
        ph = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
        d.rounded_rectangle((0, 0, PW - 1, PH - 1), 70, fill=(22, 24, 30)); d.rounded_rectangle((22, 22, PW - 23, PH - 23), 52, fill=(246, 248, 252))
        d.rounded_rectangle((PW / 2 - 60, 40, PW / 2 + 60, 62), 11, fill=(22, 24, 30))
        sx, sy = 22, 22
        d.text((PW / 2, 120), 'Gerador de Etiquetas', font=font(44, 'Fredoka-Bold.ttf'), fill=NAVY, anchor='mm')
        if t < t_folha + 0.2:
            d.text((60, 190), 'Nome da criança', font=font(30, 'Nunito-ExtraBold.ttf'), fill=(90, 100, 130))
            d.rounded_rectangle((52, 232, PW - 52, 320), 22, fill=WHITE, outline=BLUE, width=4)
            k = int(len(nome) * ease((t - t_tipo[0]) / (t_tipo[1] - t_tipo[0]))) if t > t_tipo[0] else 0
            txt = nome[:max(0, k)]; f2 = font(52, 'Fredoka-Bold.ttf'); d.text((80, 276), txt, font=f2, fill=NAVY, anchor='lm')
            if int(t * 3) % 2 == 0 or t < t_tipo[1]: x = 80 + d.textlength(txt, f2) + 4; d.rectangle((x, 248, x + 5, 304), fill=BLUE)
            d.text((60, 360), 'Escolha o tema', font=font(30, 'Nunito-ExtraBold.ttf'), fill=(90, 100, 130))
            for i, (n, lab) in enumerate(temas):
                x0 = 52 + i * 168; sel = (i == 0 and t > t_tema)
                d.rounded_rectangle((x0, 404, x0 + 152, 590), 24, fill=(225, 236, 255) if sel else WHITE, outline=BLUE if sel else (210, 216, 230), width=5 if sel else 3)
                ph.paste(icons[n], (x0 + 28, 420)); d.text((x0 + 76, 556), lab, font=font(22, 'Nunito-Black.ttf'), fill=NAVY, anchor='mm')
            pr = 1 + 0.06 * math.sin(min(1, max(0, (t - t_gerar) / 0.25)) * math.pi)
            bw, bh = (PW - 104) * pr, 104 * pr; bx, by = PW / 2 - bw / 2, 660
            d.rounded_rectangle((bx, by + 8, bx + bw, by + bh + 8), 30, fill=(20, 120, 70)); d.rounded_rectangle((bx, by, bx + bw, by + bh), 30, fill=(40, 185, 100))
            d.text((PW / 2, by + bh / 2), 'GERAR FOLHA', font=font(46), fill=WHITE, anchor='mm')
        if t > t_folha:
            u = ease_out((t - t_folha) / 0.5); y = lerp(PH, 190, u)
            ph.alpha_composite(folha, (int(PW / 2 - folha.width / 2), int(y)))
        place(im, ph, PX, PY + 6 * math.sin(t * 1.4), s=1.0)
        if t > t_folha + 0.4:
            pl = pill('FOLHA INTEIRA PRONTA', 62, fill=YELLOW, fg=NAVY, sombra=(190, 150, 0)); place(im, pl, 540, 1560, s=back((t - t_folha - 0.4) / 0.4))
        return im
    return f


def dificil_f(label='UM NOME DE CADA VEZ'):
    """jeito antigo: folha em branco recebendo uma etiqueta de cada vez, torta, com relógio correndo"""
    src = Image.open(os.path.join(PG, 'lucas-1.jpg')).convert('RGB'); W, H = src.size
    lab = src.crop((int(W * 0.035), int(H * 0.05), int(W * 0.49), int(H * 0.155))).resize((270, 83), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', lab.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, lab.width - 1, lab.height - 1), 16, fill=255); lab.putalpha(m)
    FW, FH = 700, 990; rng = random.Random(4)
    slots = [(50 + (k % 2) * 330 + rng.randint(-20, 20), 90 + (k // 2) * 140 + rng.randint(-18, 18), rng.uniform(-9, 9)) for k in range(12)]
    RED = (226, 54, 54)
    def f(t):
        im = BG.copy(); folha = Image.new('RGBA', (FW, FH), (255, 255, 255, 255)); d = ImageDraw.Draw(folha)
        for gx in range(0, FW, 50): d.line((gx, 0, gx, FH), fill=(235, 238, 245), width=2)
        for gy in range(0, FH, 50): d.line((0, gy, FW, gy), fill=(235, 238, 245), width=2)
        n = int(t / 0.45)
        for k, (x, y, r) in enumerate(slots[:n]):
            u = min(1, (t - k * 0.45) / 0.25); l2 = lab.rotate(r, expand=True, resample=Image.BICUBIC)
            if u < 1: l2 = l2.resize((max(2, int(l2.width * lerp(1.4, 1, u))), max(2, int(l2.height * lerp(1.4, 1, u)))))
            folha.alpha_composite(l2, (int(x + 135 - l2.width / 2), int(y + 42 - l2.height / 2)))
        mk = Image.new('L', (FW, FH), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, FW - 1, FH - 1), 18, fill=255); folha.putalpha(mk)
        place(im, folha, 540, 1010, s=0.9, rot=-2)
        # relógio
        cx, cy, R = 880, 1300, 82; d2 = ImageDraw.Draw(im)
        d2.ellipse((cx - R - 8, cy - R - 8, cx + R + 8, cy + R + 8), fill=RED); d2.ellipse((cx - R, cy - R, cx + R, cy + R), fill=WHITE)
        a = t * 2.4; d2.line((cx, cy, cx + 0.8 * R * math.sin(a), cy - 0.8 * R * math.cos(a)), fill=NAVY, width=9)
        b = t * 0.2; d2.line((cx, cy, cx + 0.5 * R * math.sin(b), cy - 0.5 * R * math.cos(b)), fill=NAVY, width=12); d2.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=NAVY)
        pl = pill(label, 64, fill=RED, sombra=(150, 30, 30)); place(im, pl, 540, 1500, s=back((t - 0.4) / 0.4) * (1 + 0.03 * math.sin(t * 5)))
        return im
    return f

CENAS = {
    'dificil': dificil_f(),
    'dificil_canva': dificil_f('CANVA? CURSO? PC BOM?'),
    'leque': leque_f('COM O NOME DA CRIANÇA'),
    'folha_lucas': folha_f('lucas', 'PRONTA PARA IMPRIMIR'),
    'digitando': digitando_f(),
}

def render(nome, fn):
    path = os.path.join(GR, f'g_{nome}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(fn(k / FPS).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('ok', path)

def hero():
    """kit para o cartão final: as 3 folhas em leque, fundo transparente"""
    W, H = 1400, 1000; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); P = {n: page(n + '-1', 560) for n in NOMES}
    place(im, P['maria'], 400, 540, rot=11); place(im, P['pedro'], 1000, 540, rot=-11); place(im, P['lucas'], 700, 500)
    im.crop(im.getbbox()).save(os.path.join(MK, 'mockup_hero.png')); print('ok hero')

if __name__ == '__main__':
    if '--hero' in sys.argv: hero(); sys.exit()
    if '--quadro' in sys.argv:
        i = sys.argv.index('--quadro'); CENAS[sys.argv[i + 1]](float(sys.argv[i + 2])).convert('RGB').save(os.path.join(GR, '_quadro.png')); sys.exit()
    for n in (sys.argv[1:] or CENAS): render(n, CENAS[n])
