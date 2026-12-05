"""Formato dividido: demonstração em cima, apresentadora (UGC) embaixo, legenda na divisão.
Reaproveita legenda, selo, botão, mockup e mixagem de montagem.py.
Uso:
  python3 montagem_split.py v4 --quadros 0.5,2.5,4.5   -> prancha de teste
  python3 montagem_split.py v4 --ate 15                -> prévia
  python3 montagem_split.py v4                         -> vídeo final
"""
import os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montagem as M
from util import light_bg, ease, ease_out, lerp

VW, VH, FPS = M.VW, M.VH, M.FPS
CFG, WORDS, font, back = M.CFG, M.WORDS, M.font, M.back
WHITE, YELLOW, RED, GREEN, PURPLE = M.WHITE, M.YELLOW, M.RED, M.GREEN, M.PURPLE

# ---------------- geometria
PX, PW = 40, 1000                     # margem lateral e largura dos painéis
DY0, DH = 252, 760                    # painel de demonstração (em cima)
UY0, UH = 1150, 730                   # painel da apresentadora (embaixo)
CAP_Y = (DY0 + DH + UY0) // 2         # legenda centrada na divisão
R = 36

def word_t(i): return WORDS[i]['ini']

# ---------------- fundo e moldura
def make_bg():
    y, x = np.mgrid[0:VH, 0:VW].astype(np.float32)
    r = np.sqrt(((x - VW / 2) / VW) ** 2 + ((y - 1080) / VH) ** 2)
    c0, c1 = np.array([96, 18, 74]), np.array([22, 5, 18])
    im = (c0 + (c1 - c0) * (r[..., None] * 1.7).clip(0, 1))
    rng = np.random.default_rng(3); im += rng.normal(0, 2.2, im.shape)            # grão sutil
    return Image.fromarray(im.clip(0, 255).astype(np.uint8)).convert('RGBA')
BG = make_bg()

def mask(w, h, r=R):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m
MASK_D, MASK_U = mask(PW, DH), mask(PW, UH)

def frame_layer():
    """sombras + contornos dos dois painéis (fixos)"""
    sh = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for y0, h in ((DY0, DH), (UY0, UH)): d.rounded_rectangle((PX, y0 + 14, PX + PW, y0 + h + 14), R, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    ln = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(ln)
    for y0, h in ((DY0, DH), (UY0, UH)): d.rounded_rectangle((PX, y0, PX + PW, y0 + h), R, outline=(255, 255, 255, 70), width=3)
    return sh, ln
SHADOW, OUTLINE = frame_layer()

# ---------------- caixa do topo (cabeçalho compacto)
def top_box(linhas):
    l1, l2 = linhas; f = font('Fredoka-Bold.ttf', 62)
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1))); w = max(d0.textlength(l1, f), d0.textlength(l2, f))
    while w > 880: f = font('Fredoka-Bold.ttf', f.size - 2); w = max(d0.textlength(l1, f), d0.textlength(l2, f))
    bw, bh, cy = int(w + 90), 176, 128
    im = Image.new('RGBA', (VW, 260), (0, 0, 0, 0)); x0, y0 = (VW - bw) // 2, cy - bh // 2
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 34, fill=PURPLE, outline=(255, 255, 255, 60), width=2)
    d.text((VW / 2, cy - 38), l1, font=f, fill=WHITE, anchor='mm'); d.text((VW / 2, cy + 40), l2, font=f, fill=YELLOW, anchor='mm')
    return im
TOP = top_box(CFG['frase_topo']); INI = CFG.get('frase_inicio'); TOP_INI = top_box(INI['linhas']) if INI else None

# ---------------- cenas da demonstração
SC = [c for c in CFG['cenas']]
def load_demo(c):
    path = os.path.join(M.ROOT, c['arquivo']); n = int(math.ceil((c['t1'] - c['t0']) * FPS)) + 8
    z, cy, cx = c.get('zoom', 1.0), c.get('cy', 0.5), c.get('cx', 0.5)
    vf = f'scale={int(PW * z)}:{int(DH * z)}:force_original_aspect_ratio=increase,crop={PW}:{DH}:(iw-{PW})*{cx}:(ih-{DH})*{cy},fps={FPS}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(c['ss']), '-i', path, '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    sz = PW * DH * 3; fr = [Image.frombuffer('RGB', (PW, DH), raw[i:i + sz]) for i in range(0, len(raw) - sz + 1, sz)]
    assert fr, path; return fr

# ---------------- gráfico da abertura: "compras por 10, vendes por 20... ¿ganas 10?"
GBG = light_bg(7).crop((PX, 400, PX + PW, 400 + DH))
def chip(txt, f, fill, fg, pad=(34, 18), r=None):
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1))); w = d0.textlength(txt, f); h = f.size
    im = Image.new('RGBA', (int(w + 2 * pad[0]), int(h + 2 * pad[1])), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r or im.height // 2, fill=fill)
    d.text((im.width / 2, im.height / 2), txt, font=f, fill=fg, anchor='mm'); return im
def price_card(label, value, col):
    w, h = 390, 250; im = Image.new('RGBA', (w + 30, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((15, 24, 15 + w, 24 + h), 34, fill=(90, 20, 60, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 10, 15 + w, 10 + h), 34, fill=(255, 255, 255)); d.rounded_rectangle((15, 10, 15 + w, 10 + 70), 34, fill=col)
    d.rectangle((15, 50, 15 + w, 80), fill=col)
    d.text((15 + w / 2, 47), label, font=font('Fredoka-Bold.ttf', 42), fill=WHITE, anchor='mm')
    d.text((15 + w / 2, 10 + 70 + (h - 70) / 2), value, font=font('Fredoka-Bold.ttf', 120), fill=col, anchor='mm')
    return im
CARD_A, CARD_B = price_card('COMPRAS', '$10', (128, 24, 98)), price_card('VENDES', '$20', (24, 140, 80))
Q = font('Fredoka-Bold.ttf', 92); FCH = font('Nunito-Black.ttf', 40)
COSTS = ['ENVÍO', 'COMISIONES', 'EMPAQUE', 'TU TIEMPO']
CHIPS = [chip(s, FCH, (255, 228, 236), (150, 20, 60), pad=(20, 14)) for s in COSTS]
def put(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if s <= 0.01 or a <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def grafico(t):
    im = GBG.copy(); ta, tb, tq, tn = 0.0, word_t(8), word_t(11), word_t(16)   # compras, vendes, eso, ganando
    ua, ub = (t - ta) / 0.45, (t - tb) / 0.45
    if ua > 0: put(im, CARD_A, lerp(-200, 250, back(ua)), 190, a=min(1, ua * 3))
    if ub > 0: put(im, CARD_B, lerp(1200, 750, back(ub)), 190, a=min(1, ub * 3))
    if ub > 0.3:   # seta entre os cartões
        d = ImageDraw.Draw(im); a = int(255 * min(1, (ub - 0.3) * 3)); x = 500; d.polygon([(x - 26, 165), (x + 22, 190), (x - 26, 215)], fill=(60, 30, 50, a))
    uq = (t - tq) / 0.35
    if uq > 0:
        q = Image.new('RGBA', (900, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.text((450, 70), '¿GANAS $10?', font=Q, fill=(40, 20, 35), anchor='mm')
        put(im, q, PW / 2, 400, s=lerp(0.85, 1, back(uq)), a=min(1, uq * 2))
    un = (t - tn) / 0.3
    if un > 0:   # risco vermelho + "NO"
        d = ImageDraw.Draw(im); L = 640 * min(1, un * 1.5); d.line((PW / 2 - 320, 408, PW / 2 - 320 + L, 392), fill=RED, width=12)
        st = chip('NO', font('Fredoka-Bold.ttf', 70), RED, WHITE, pad=(40, 10), r=26)
        put(im, st, PW / 2 + 330, 330, s=lerp(1.8, 1, ease_out(un)), a=min(1, un * 2), rot=lerp(-30, -12, ease_out(un)))
        xs = [PW / 2 - 250, PW / 2 + 190, PW / 2 - 250, PW / 2 + 190]; ys = [605, 605, 695, 695]
        lab = chip('COSTOS QUE NO VES', font('Nunito-Black.ttf', 30), (40, 20, 35), WHITE, pad=(24, 10))
        put(im, lab, PW / 2, 500, a=min(1, max(0, un - 0.2) * 3))
        for k, (ch, x, yy) in enumerate(zip(CHIPS, xs, ys)):
            u = (t - tn - 0.25 - 0.12 * k) / 0.3
            if u > 0: put(im, ch, x, yy, s=lerp(0.6, 1, back(u)), a=min(1, u * 3))
    return im.convert('RGB')

# ---------------- card final dentro do painel de cima
CBG = light_bg(5).crop((PX, 400, PX + PW, 400 + DH)); HERO = M.HERO; SEAL = M.SEAL; BTN = M.BTN
SEAL_S = SEAL.resize((int(SEAL.width * 0.82), int(SEAL.height * 0.82)), Image.LANCZOS)
def card_panel(t):
    u = t - M.CARD_T0; im = CBG.copy()
    sc = lerp(0.72, 1.0, back(u / 0.5)); w = int(720 * sc); h = int(HERO.height * w / HERO.width)
    hh = HERO.resize((w, h), Image.LANCZOS)
    if u < 0.12: hh.putalpha(hh.split()[3].point(lambda v: int(v * u / 0.12)))
    cx, cy = PW / 2 - 30, 330 + 6 * math.sin(u * 2.4); im.alpha_composite(hh, (int(cx - w / 2), int(cy - h / 2)))
    us = u - 0.30
    if us > 0:
        s = back(us / 0.45); ang = lerp(-160, -8, ease_out(us / 0.45))
        put(im, SEAL_S, cx + 290, cy - 150, s=max(0.02, s), rot=ang)
    return im.convert('RGB')
M.SEAL_T = M.CARD_T0 + 0.30

# ---------------- apresentadora (UGC): leitura sequencial ou por tempo
UGC = os.path.join(M.ROOT, CFG['ugc_arquivo']); UCY = CFG.get('ugc_cy', 0.03)
UVF = f'scale={PW}:-2,crop={PW}:{UH}:0:(ih-{UH})*{UCY}'
class UgcReader:
    def __init__(self): self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', UGC, '-vf', UVF + f',fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); self.last = None
    def next(self):
        b = self.p.stdout.read(PW * UH * 3)
        if len(b) == PW * UH * 3: self.last = Image.frombuffer('RGB', (PW, UH), b)
        return self.last
def ugc_at(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{min(t, M.VOZ_DUR - 0.05):.3f}', '-i', UGC, '-frames:v', '1', '-vf', UVF, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.frombuffer('RGB', (PW, UH), b[:PW * UH * 3])

# ---------------- quadro
FRAMES = {}
def demo_at(t):
    if t >= M.CARD_T0: return card_panel(t)
    k = next(i for i, c in enumerate(SC) if c['t0'] <= t < c['t1']); c = SC[k]
    def raw(c, t):
        if c.get('grafico'): return grafico(t)
        fr = FRAMES[id(c)]; return fr[min(len(fr) - 1, int(round((t - c['t0']) * FPS)))]
    im = raw(c, t); u = t - c['t0']
    z = 1.0 + 0.05 * min(1, u / max(0.5, c['t1'] - c['t0']))                       # aproximação lenta dentro de cada cena
    if c['t0'] > 0 and not c.get('grafico'): z *= 1 + 0.06 * (1 - ease_out(min(1, u / 0.35)))
    if z != 1:
        cw, ch = PW / z, DH / z; im = im.crop((int((PW - cw) / 2), int((DH - ch) / 2), int((PW + cw) / 2), int((DH + ch) / 2))).resize((PW, DH), Image.BICUBIC)
    if k > 0 and u < 0.16 and not SC[k - 1].get('grafico'):                         # fusão curta com a cena anterior
        prev = raw(SC[k - 1], t).convert('RGB'); im = Image.blend(prev, im.convert('RGB'), ease(u / 0.16))
    return im

def compose(t, ugc):
    im = BG.copy(); im.alpha_composite(SHADOW)
    a = ease_out(min(1, t / 0.35)); dy = int(lerp(28, 0, a))                        # entrada suave dos painéis
    for img, y0, m, off in ((demo_at(t), DY0, MASK_D, -dy), (ugc, UY0, MASK_U, dy)):
        p = img.convert('RGBA'); p.putalpha(m if a >= 1 else m.point(lambda v: int(v * lerp(0.35, 1, a))))
        im.alpha_composite(p, (PX, y0 + off))
    im.alpha_composite(OUTLINE)
    im.alpha_composite(TOP_INI if INI and t < INI['ate_s'] else TOP, (0, 0))
    if t >= M.CARD_T0:                                                              # botão na parte de baixo do painel de cima (sem cobrir o rosto)
        ub = t - M.CARD_T0 - 0.55
        if ub > 0:
            s = 0.92 * back(ub / 0.35) * (1 + 0.04 * math.sin(2 * math.pi * 1.7 * ub)); put(im, BTN, VW / 2, DY0 + DH - 92, s=max(0.02, s))
    cap = M.caption_at(t)
    if cap is not None: im.alpha_composite(cap, (0, CAP_Y - cap.height // 2))
    return im.convert('RGB')

def prep(times=None):
    for c in SC:
        if c.get('card') or c.get('grafico'): continue
        if times is None or any(c['t0'] - 0.2 <= t < c['t1'] + 0.2 for t in times): FRAMES[id(c)] = load_demo(c)

if __name__ == '__main__':
    V = M.V
    if '--quadros' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--quadros') + 1].split(',')]; prep(ts)
        ims = [compose(t, ugc_at(t)).resize((360, 640), Image.LANCZOS) for t in ts]
        cols = min(5, len(ims)); rows = math.ceil(len(ims) / cols)
        sheet = Image.new('RGB', (cols * 370 + 10, rows * 680 + 10), (40, 40, 40)); d = ImageDraw.Draw(sheet)
        for i, (im, t) in enumerate(zip(ims, ts)):
            x, y = 10 + (i % cols) * 370, 10 + (i // cols) * 680; sheet.paste(im, (x, y)); d.text((x + 6, y + 646), f't={t:.2f}s', fill=(255, 255, 255), font=font('Nunito-ExtraBold.ttf', 24))
        p = os.path.join(V, 'prancha_teste.png'); sheet.save(p); print(p)
        if os.environ.get('QDIR'):
            for t in ts: compose(t, ugc_at(t)).save(os.path.join(os.environ['QDIR'], f'q_{t:.2f}.png'))
        sys.exit()
    ATE = float(sys.argv[sys.argv.index('--ate') + 1]) if '--ate' in sys.argv else None
    if ATE: M.T = ATE; M.CUTS = [c for c in M.CUTS if c < ATE]
    NF = int(round(M.T * FPS)); prep([f / FPS for f in range(NF)] if ATE else None)
    mudo = os.path.join(V, 'video_sem_audio.mp4'); rd = UgcReader()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', mudo], stdin=subprocess.PIPE)
    for f in range(NF): p.stdin.write(compose(f / FPS, rd.next()).tobytes())
    p.stdin.close(); p.wait(); rd.p.kill()
    aud = M.mix(); final = os.path.join(V, f'previa_{int(ATE)}s_precio_rentable_{sys.argv[1]}.mp4' if ATE else f'criativo_precio_rentable_{sys.argv[1]}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-t', f'{M.T:.3f}', '-movflags', '+faststart', final], check=True)
    print('ok', final, f'{M.T:.2f}s', 'cortes:', [round(c, 2) for c in M.CUTS], 'card:', round(M.CARD_T0, 2))
