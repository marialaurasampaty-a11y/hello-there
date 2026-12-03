"""Grava as cenas próprias (1080x1920, 30 fps) a partir do entregável real.
Saída em criativos/gravacoes/: cena_atividade, cena_pintando, cena_jogo, cena_impressora, cena_cartas,
pdf_rolagem, mockup_hero (.mp4)
Uso: python3 cenas.py [nome ...]   (sem argumentos = todas)
"""
import os, sys, json, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PG = os.path.join(ROOT, 'entregavel'); OUT = os.path.join(ROOT, 'gravacoes'); os.makedirs(OUT, exist_ok=True)
FT = os.path.join(ROOT, 'fontes'); MK = os.path.join(ROOT, 'mockups')
VW, VH, FPS = 1080, 1920, 30
ANS = json.load(open(os.path.join(PG, 'respostas.json')))
page = lambda n: Image.open(os.path.join(PG, f'pagina_{n:02d}.png')).convert('RGBA')
INK = (40, 36, 64)

class Writer:
    def __init__(self, name):
        self.path = os.path.join(OUT, name + '.mp4')
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                                   '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', self.path], stdin=subprocess.PIPE)
    def add(self, im): self.p.stdin.write(im.convert('RGB').tobytes())
    def close(self): self.p.stdin.close(); self.p.wait(); print('ok', self.path)

ease = lambda x: 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, x)))
def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
lerp = lambda a, b, t: a + (b - a) * t

def wood(w, h, seed=1):
    rng = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    plank = (x // 360).astype(int); off = rng.uniform(0, 100, plank.max() + 1)[plank]
    g = np.sin((x + 9 * np.sin(y * 0.006 + off) + off * 3) * 0.09) * 0.5 + np.sin((x + off) * 0.021 + y * 0.0015) * 0.5
    n = rng.normal(0, 1, (h // 8 + 1, w // 8 + 1)); n = np.kron(n, np.ones((8, 8)))[:h, :w]
    v = 0.55 + 0.18 * g + 0.05 * n + rng.uniform(-0.06, 0.06, plank.max() + 1)[plank]
    c0, c1 = np.array([176, 128, 82]), np.array([232, 196, 150])
    img = (c0 + (c1 - c0) * v[..., None].clip(0, 1)).clip(0, 255).astype(np.uint8)
    edge = (x % 360) < 3; img[edge] = (img[edge] * 0.75).astype(np.uint8)
    return Image.fromarray(img).convert('RGBA')

def drop_shadow(layer, blur=20, off=(14, 22), alpha=95):
    a = layer.split()[3].point(lambda v: alpha if v > 10 else 0)
    sh = Image.new('RGBA', layer.size, (25, 15, 5, 0)); sh.putalpha(a); return sh.filter(ImageFilter.GaussianBlur(blur)), off

class Desk:
    """Página real sobre a mesa; tinta desenhada em coordenadas da página; câmera em coordenadas da página."""
    def __init__(self, n, pw=1500, angle=-2.0, seed=1):
        self.page = page(n); self.sc = pw / self.page.width
        self.base = self.page.resize((pw, int(self.page.height * self.sc)), Image.LANCZOS)
        self.ang = angle; self.WW, self.WH = pw + 900, int(self.base.height) + 1100
        self.wood = wood(self.WW, self.WH, seed); self.cx, self.cy = self.WW / 2, self.WH / 2
        rot = self.base.rotate(angle, resample=Image.BICUBIC, expand=True)
        sh, off = drop_shadow(rot); self.bg = self.wood.copy()
        self.bg.alpha_composite(sh, (int(self.cx - rot.width / 2 + off[0]), int(self.cy - rot.height / 2 + off[1])))
    def w(self, px, py):        # página -> mundo
        x, y = px * self.sc - self.base.width / 2, py * self.sc - self.base.height / 2
        a = math.radians(self.ang); return (self.cx + x * math.cos(a) + y * math.sin(a), self.cy - x * math.sin(a) + y * math.cos(a))
    def frame(self, ink=None, cam=(850, 1100), zoom=1.0, extras=None):
        layer = self.base.copy()
        if ink is not None: layer.alpha_composite(ink.resize(layer.size, Image.BILINEAR) if ink.size != layer.size else ink)
        rot = layer.rotate(self.ang, resample=Image.BICUBIC, expand=True)
        world = self.bg.copy(); world.alpha_composite(rot, (int(self.cx - rot.width / 2), int(self.cy - rot.height / 2)))
        if extras: extras(world)
        cx, cy = self.w(*cam); cw, ch = 1000 / zoom, 1000 / zoom * VH / VW
        return world.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((VW, VH), Image.LANCZOS)

def pencil_layer(world, tip, ang=-62, L=640, col=(255, 200, 61)):
    """lápis desenhado no mundo com a ponta em tip; ang = direção da ponta -> borracha (graus)."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; w = 26
    tx, ty = tip; bx, by = tx + ux * 90, ty + uy * 90
    lay = Image.new('RGBA', world.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    body = [(bx + nx * w, by + ny * w), (bx + ux * L + nx * w, by + uy * L + ny * w), (bx + ux * L - nx * w, by + uy * L - ny * w), (bx - nx * w, by - ny * w)]
    shadow = Image.new('RGBA', world.size, (0, 0, 0, 0)); ImageDraw.Draw(shadow).polygon([(x + 40, y + 55) for x, y in body] + [], fill=(20, 10, 0, 90))
    world.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
    d.polygon(body, fill=col, outline=INK, width=4)
    d.line([(bx + ux * 10, by + uy * 10), (bx + ux * L, by + uy * L)], fill=tuple(int(c * 0.85) for c in col), width=8)
    d.polygon([(bx + nx * w, by + ny * w), (tx, ty), (bx - nx * w, by - ny * w)], fill=(245, 214, 165), outline=INK, width=4)
    d.polygon([(tx + ux * 30 + nx * 9, ty + uy * 30 + ny * 9), (tx, ty), (tx + ux * 30 - nx * 9, ty + uy * 30 - ny * 9)], fill=INK)
    ex, ey = bx + ux * L, by + uy * L
    d.polygon([(ex + nx * w, ey + ny * w), (ex + ux * 26 + nx * w, ey + uy * 26 + ny * w), (ex + ux * 26 - nx * w, ey + uy * 26 - ny * w), (ex - nx * w, ey - ny * w)], fill=(190, 190, 200), outline=INK, width=4)
    d.polygon([(ex + ux * 26 + nx * w, ey + uy * 26 + ny * w), (ex + ux * 80 + nx * w, ey + uy * 80 + ny * w), (ex + ux * 80 - nx * w, ey + uy * 80 - ny * w), (ex + ux * 26 - nx * w, ey + uy * 26 - ny * w)], fill=(255, 140, 170), outline=INK, width=4)
    world.alpha_composite(lay)

# ------------------------------------------------------------------ A: fazendo a atividade (lápis escrevendo)
def cena_atividade(dur=4.0):
    D = Desk(4, angle=-2.5, seed=2); sc = D.sc
    hand = ImageFont.truetype(os.path.join(FT, 'GochiHand-Regular.ttf'), int(120 * sc))
    res = ANS['pizza']['respostas']
    # cada resposta escrita em 0.55 s, com 0.25 s entre elas
    sched = [(0.25 + i * 0.85, x, y, a) for i, (x, y, a) in enumerate(res)]
    cams = [(560, 1100), (1150, 1150), (600, 1720), (1150, 1760)]
    wr = Writer('cena_atividade')
    for f in range(int(dur * FPS)):
        t = f / FPS; ink = Image.new('RGBA', D.base.size, (0, 0, 0, 0)); tip = None
        for (t0, x, y, a) in sched:
            p = (t - t0) / 0.55
            if p <= 0: continue
            txt = Image.new('RGBA', D.base.size, (0, 0, 0, 0)); ImageDraw.Draw(txt).text((x * sc, y * sc), a, font=hand, fill=(55, 55, 75, 235), anchor='mm')
            bb = txt.getbbox(); pp = min(1, p)
            cut = bb[0] + (bb[2] - bb[0]) * pp
            m = Image.new('L', D.base.size, 0); ImageDraw.Draw(m).rectangle((0, 0, cut, D.base.height), fill=255)
            ink.alpha_composite(Image.composite(txt, Image.new('RGBA', D.base.size, (0, 0, 0, 0)), m))
            if p < 1.25:
                yy = (bb[1] + bb[3]) / 2 + (bb[3] - bb[1]) * 0.35 * math.sin(pp * 14)
                tip = ((cut) / sc, yy / sc) if p < 1 else ((bb[2] + 30 * (p - 1) * 4) / sc, (bb[1] + bb[3]) / 2 / sc - 40 * (p - 1) * 4)
        # câmera: parada em cada resposta enquanto escreve, desliza para a próxima entre elas
        tg = [(x - 80, y - 330) for (x, y, a) in res]; cam = tg[0]
        for i in range(3):
            a0 = 0.25 + i * 0.85 + 0.55
            if t >= a0: cam = (lerp(tg[i][0], tg[i + 1][0], ease((t - a0) / 0.3)), lerp(tg[i][1], tg[i + 1][1], ease((t - a0) / 0.3)))
        if tip is None: tip = (cam[0] + 120, cam[1] + 260)
        wt = D.w(*tip)
        im = D.frame(ink, cam=cam, zoom=1.0 + 0.03 * t / dur, extras=lambda wd: pencil_layer(wd, wt))
        wr.add(im)
    wr.close()

# ------------------------------------------------------------------ B: pintando as frações (giz de cera)
def crayon_layer(world, tip, col, ang=-58, L=420):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; w = 30
    tx, ty = tip; bx, by = tx + ux * 70, ty + uy * 70
    sh = Image.new('RGBA', world.size, (0, 0, 0, 0)); body = [(bx + nx * w, by + ny * w), (bx + ux * L + nx * w, by + uy * L + ny * w), (bx + ux * L - nx * w, by + uy * L - ny * w), (bx - nx * w, by - ny * w)]
    ImageDraw.Draw(sh).polygon([(x + 36, y + 50) for x, y in body], fill=(20, 10, 0, 90)); world.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(world)
    d.polygon(body, fill=col, outline=INK, width=4)
    for s0, s1 in ((0.18, 0.78),):
        d.polygon([(bx + ux * L * s0 + nx * w, by + uy * L * s0 + ny * w), (bx + ux * L * s1 + nx * w, by + uy * L * s1 + ny * w), (bx + ux * L * s1 - nx * w, by + uy * L * s1 - ny * w), (bx + ux * L * s0 - nx * w, by + uy * L * s0 - ny * w)], fill=(255, 255, 255), outline=INK, width=3)
    d.polygon([(bx + nx * w, by + ny * w), (tx + nx * 8, ty + ny * 8), (tx - nx * 8, ty - ny * 8), (bx - nx * w, by - ny * w)], fill=col, outline=INK, width=4)

def cena_pintando(dur=4.0):
    D = Desk(5, angle=1.8, seed=3); sc = D.sc; regs = ANS['fracoes']['regioes']
    jobs = []
    for i, r in enumerate(regs[:4]):
        m = Image.new('L', D.base.size, 0); dm = ImageDraw.Draw(m)
        if r['tipo'] == 'circle':
            cx, cy, R = r['cx'] * sc, r['cy'] * sc, r['R'] * sc
            dm.pieslice((cx - R, cy - R, cx + R, cy + R), -90, -90 + r['k'] * 360 / r['n'], fill=255); box = (cx - R, cy - R, cx + R, cy + R)
        else:
            x0, y0, w, h = r['x0'] * sc, r['y0'] * sc, r['w'] * sc, r['h'] * sc
            dm.rectangle((x0, y0, x0 + w * r['k'] / r['n'], y0 + h), fill=255); box = m.getbbox()
        box = m.getbbox(); rng = random.Random(i)
        pts = []; yy = box[1] + 4; flip = 0
        while yy < box[3]:
            pts.append((box[0] - 6 + rng.uniform(0, 8), yy) if flip == 0 else (box[2] + 6 - rng.uniform(0, 8), yy)); flip ^= 1; yy += 15 * sc * 1.25
        jobs.append((m, pts, tuple(r['cor'])))
    starts = [0.15, 1.15, 2.15, 3.1]; dd = 0.9
    cams = [(330, 820), (850, 820), (1370, 820), (330, 1420)]
    wr = Writer('cena_pintando')
    for f in range(int(dur * FPS)):
        t = f / FPS; ink = Image.new('RGBA', D.base.size, (0, 0, 0, 0)); tip = None; tc = None
        for (m, pts, col), t0 in zip(jobs, starts):
            p = (t - t0) / dd
            if p <= 0: continue
            p = min(1, p); n = max(2, int(len(pts) * p) + 1); seg = pts[:n]
            if n <= len(pts) and p < 1:
                fr = len(pts) * p - (n - 1); a, b = pts[n - 2], pts[min(n - 1, len(pts) - 1)]; seg = pts[:n - 1] + [(lerp(a[0], b[0], fr), lerp(a[1], b[1], fr))]
            s = Image.new('RGBA', D.base.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
            ds.line(seg, fill=col + (215,), width=int(24 * sc), joint='curve')
            ink.alpha_composite(Image.composite(s, Image.new('RGBA', D.base.size, (0, 0, 0, 0)), m))
            if p < 1: tip = (seg[-1][0] / sc, seg[-1][1] / sc); tc = col
        k = min(3, max(0, int((t - 0.15) // 1.0))); fr = ease(max(0, (t - 0.15 - k * 1.0 - 0.85) / 0.2)); k2 = min(3, k + 1)
        cam = (lerp(cams[k][0], cams[k2][0], fr), lerp(cams[k][1], cams[k2][1], fr))
        if tip is None: tip = (cam[0] + 160, cam[1] + 200); tc = tc or (255, 107, 107)
        wt = D.w(*tip)
        wr.add(D.frame(ink, cam=cam, zoom=1.05 + 0.03 * t / dur, extras=lambda wd: crayon_layer(wd, wt, tc)))
    wr.close()

# ------------------------------------------------------------------ C: jogo de tabuleiro com dado (longe das telas)
def draw_die(size, n, rot):
    S = 2; s = size * S; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, s - 4, s - 4), int(s * 0.2), fill=(255, 255, 255), outline=INK, width=int(6 * S))
    o = s * 0.26; r = s * 0.085; c = s / 2
    spots = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
             5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[n]
    for dx, dy in spots: d.ellipse((c + dx * o - r, c + dy * o - r, c + dx * o + r, c + dy * o + r), fill=(230, 60, 80) if n == 1 else INK)
    return im.resize((size, size), Image.LANCZOS).rotate(rot, resample=Image.BICUBIC, expand=True)

def pawn(col, size=120):
    S = 2; im = Image.new('RGBA', (size * S, int(size * 1.5) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = size * S
    d.ellipse((w * 0.1, w * 0.95, w * 0.9, w * 1.45), fill=col, outline=INK, width=8)
    d.polygon([(w * 0.28, w * 1.15), (w * 0.4, w * 0.6), (w * 0.6, w * 0.6), (w * 0.72, w * 1.15)], fill=col, outline=INK)
    d.ellipse((w * 0.25, w * 0.15, w * 0.75, w * 0.65), fill=col, outline=INK, width=8)
    d.ellipse((w * 0.36, w * 0.24, w * 0.48, w * 0.36), fill=(255, 255, 255, 170))
    return im.resize((size, int(size * 1.5)), Image.LANCZOS)

def cena_jogo(dur=4.0):
    D = Desk(3, angle=-1.5, seed=4); casas = ANS['corrida']['casas']
    pb, pr = pawn((61, 139, 253)), pawn((255, 107, 107)); rng = random.Random(5)
    faces = [rng.randint(1, 6) for _ in range(40)]
    wr = Writer('cena_jogo')
    for f in range(int(dur * FPS)):
        t = f / FPS
        def ex(world):
            # peão vermelho parado na casa 2
            rx, ry = D.w(*casas[2]); world.alpha_composite(pb if False else pr, (int(rx - 60 + 70), int(ry - 170)))
            # peão azul: anda 4 casas a partir de t=1.35
            hops = 4; t0 = 1.35; hd = 0.32; k = int(max(0, min(hops, (t - t0) / hd))); fr = max(0, min(1, (t - t0) / hd - k)) if t > t0 and k < hops else 0
            a = D.w(*casas[k]); b = D.w(*casas[min(k + 1, 23)])
            x, y = lerp(a[0], b[0], ease(fr)), lerp(a[1], b[1], ease(fr)) - 110 * math.sin(math.pi * fr)
            sh = Image.new('RGBA', world.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((x - 60, lerp(a[1], b[1], ease(fr)) + 40, x + 60, lerp(a[1], b[1], ease(fr)) + 80), fill=(0, 0, 0, 80)); world.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
            world.alpha_composite(pb, (int(x - 60 - 30), int(y - 170)))
            # dado rolando até parar em 4
            dp = ease_out(min(1, t / 1.1)); sx, sy = D.w(1450, 1900); ex_, ey_ = D.w(1050, 1180)
            x, y = lerp(sx + 500, ex_, dp), lerp(sy + 400, ey_, dp) - abs(math.sin(dp * math.pi * 3)) * 120 * (1 - dp)
            face = 4 if t >= 1.0 else faces[int(t * 14) % 40]; rot = (1 - dp) * 720 + 12
            dd = draw_die(190, face, rot)
            sh = Image.new('RGBA', world.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((x - 100 + 25, y - 40 + 70, x + 100 + 25, y + 40 + 70), fill=(0, 0, 0, 90)); world.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
            world.alpha_composite(dd, (int(x - dd.width / 2), int(y - dd.height / 2)))
        cam = (lerp(760, 820, t / dur), lerp(1050, 1000, t / dur))
        wr.add(D.frame(None, cam=cam, zoom=1.0 + 0.04 * t / dur, extras=ex))
    wr.close()

# ------------------------------------------------------------------ D: impressora imprimindo
def printer_scene_bg():
    bg = Image.new('RGBA', (VW, VH)); d = ImageDraw.Draw(bg)
    for y in range(VH):
        c = (lerp(246, 232, y / VH), lerp(238, 224, y / VH), lerp(255, 250, y / VH)); d.line([(0, y), (VW, y)], fill=tuple(int(v) for v in c))
    desk = wood(VW, 760, 7); bg.alpha_composite(desk, (0, VH - 760))
    d.rectangle((0, VH - 770, VW, VH - 760), fill=(150, 105, 65))
    # plantinha e lápis num pote para dar contexto de casa
    d.rounded_rectangle((70, 1000, 230, 1180), 24, fill=(108, 60, 225));
    for k, c in enumerate([(255, 200, 61), (255, 107, 107), (46, 191, 107)]):
        d.rounded_rectangle((95 + k * 40, 860 + k * 20, 120 + k * 40, 1010), 8, fill=c, outline=INK, width=3)
    d.ellipse((860, 930, 1000, 1070), fill=(46, 191, 107)); d.ellipse((900, 880, 1030, 1010), fill=(34, 160, 90)); d.rounded_rectangle((890, 1040, 990, 1180), 18, fill=(255, 146, 43))
    return bg

def printer_front(t):
    S = 2; w, h = 860, 520; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = lambda *v: [x * S for x in v]
    d.rounded_rectangle(s(0, 80, w, h), 60 * S, fill=(238, 240, 248), outline=INK, width=6 * S)
    d.rounded_rectangle(s(30, 0, w - 30, 150), 40 * S, fill=(214, 218, 232), outline=INK, width=6 * S)
    d.rounded_rectangle(s(90, 220, w - 90, 262), 20 * S, fill=(60, 58, 80))                       # fenda de saída
    d.rounded_rectangle(s(w - 250, 320, w - 70, 410), 20 * S, fill=(70, 74, 100))                 # visor
    d.text((s(w - 160, 365)[0], s(0, 365)[1]), 'PRINT', font=ImageFont.truetype(os.path.join(FT, 'Fredoka-Bold.ttf'), 34 * S), fill=(140, 240, 190), anchor='mm')
    on = int(t * 4) % 2 == 0
    d.ellipse(s(90, 335, 140, 385), fill=(46, 210, 120) if on else (30, 120, 70), outline=INK, width=4 * S)
    d.ellipse(s(170, 335, 220, 385), fill=(255, 200, 61), outline=INK, width=4 * S)
    return im.resize((w, h), Image.LANCZOS)

def cena_impressora(dur=4.0):
    bg = printer_scene_bg(); pages = [page(2), page(5), page(8)]; pw = 640
    pr = [p.resize((pw, int(p.height * pw / p.width)), Image.LANCZOS) for p in pages]
    back = page(7).resize((620, int(2200 * 620 / 1700)), Image.LANCZOS)
    px, py = (VW - 860) // 2, 820         # topo da impressora
    slot_y = py + 241
    wr = Writer('cena_impressora')
    for f in range(int(dur * FPS)):
        t = f / FPS; im = bg.copy()
        # folhas em branco na bandeja de trás
        tray = Image.new('RGBA', (620, 300), (255, 255, 255, 255)); ImageDraw.Draw(tray).rectangle((0, 0, 619, 299), outline=(200, 200, 215), width=3)
        im.alpha_composite(tray.rotate(0), ((VW - 620) // 2, py - 230))
        shake = 2 * math.sin(t * 60)
        pf = printer_front(t)
        # folha saindo: avança com pequenos solavancos
        per = 1.25; k = int(t / per) % 3; p = (t % per) / 1.0
        prog = min(1, p) ; prog = prog - 0.02 * math.sin(prog * 40) * (prog < 1)
        pg = pr[k]; outlen = int(pg.height * min(1, max(0, prog)) * 0.82)
        # pilha já impressa embaixo
        stack_y = py + 480
        for j in range(min(3, int(t / per))):
            sp = pr[j].crop((0, 0, pw, 300)).rotate(0)
            im.alpha_composite(sp, ((VW - pw) // 2 + 6 * j - 6, stack_y + 330 - j * 6))
        im.alpha_composite(pf, (px, int(py + shake)))
        if outlen > 0:
            vis = pg.crop((0, pg.height - outlen, pw, pg.height)) if False else pg.crop((0, 0, pw, outlen))
            # a folha sai da fenda em direção ao espectador (cai para baixo da fenda)
            sh = Image.new('RGBA', (pw + 60, outlen + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 40, pw + 30, outlen + 40), fill=(0, 0, 0, 70))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), ((VW - pw) // 2 - 30, int(slot_y - 10 + shake)))
            im.alpha_composite(vis, ((VW - pw) // 2, int(slot_y + shake)))
        z = 1.10 + 0.05 * t / dur; cw, ch = VW / z, VH / z; cx, cy = VW / 2, 1040
        wr.add(im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((VW, VH), Image.LANCZOS))
    wr.close()

# ------------------------------------------------------------------ E: cartas sendo distribuídas na mesa
def cena_cartas(dur=4.0):
    p10 = page(10); cards = ANS['cartas']['cartas']; desk = wood(1500, 2400, 9)
    imgs = []
    for (bx, by, cw, ch) in cards[:8]:
        c = p10.crop((int(bx + 24), int(by + 24), int(bx + cw - 24), int(by + ch - 24))).resize((360, 255), Image.LANCZOS); imgs.append(c)
    rng = random.Random(4)
    spots = [(470, 760, -14), (980, 720, 10), (430, 1130, 8), (1010, 1110, -9), (720, 940, 3), (520, 1500, -6), (990, 1480, 12), (750, 1300, -3)]
    wr = Writer('cena_cartas')
    for f in range(int(dur * FPS)):
        t = f / FPS; world = desk.copy()
        for i, (img, (x, y, a)) in enumerate(zip(imgs, spots)):
            t0 = 0.05 + i * 0.22; p = ease_out((t - t0) / 0.35)
            if t < t0: continue
            sx, sy = 750 + (1 if i % 2 else -1) * 900, -300
            cx, cy = lerp(sx, x, p), lerp(sy, y, p); ang = lerp(a + (200 if i % 2 else -200), a, p); sc = lerp(1.25, 1.0, p)
            c = img.resize((int(360 * sc), int(255 * sc)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
            sh = Image.new('RGBA', world.size, (0, 0, 0, 0)); off = int(lerp(60, 14, p))
            sh.alpha_composite(Image.new('RGBA', c.size, (0, 0, 0, 0)), (0, 0))
            a_ = c.split()[3].point(lambda v: 90 if v > 10 else 0); s_ = Image.new('RGBA', c.size, (20, 10, 0, 0)); s_.putalpha(a_)
            world.alpha_composite(s_.filter(ImageFilter.GaussianBlur(10)), (int(cx - c.width / 2 + off), int(cy - c.height / 2 + off)))
            world.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
        z = 1.0 + 0.05 * t / dur; cw, ch = 1080 / z * 1.2, 1920 / z * 1.2 * 0.83; cx, cy = 750, 1120
        wr.add(world.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((VW, VH), Image.LANCZOS))
    wr.close()

# ------------------------------------------------------------------ F: PDF rolando (como no celular)
def pdf_rolagem(hold=0.45, move=0.35):
    pw = 1000; gap = 36; top = 0
    pgs = [page(n).resize((pw, int(2200 * pw / 1700)), Image.LANCZOS) for n in range(1, 11)]; ph = pgs[0].height
    strip = Image.new('RGBA', (VW, len(pgs) * (ph + gap) + VH), (236, 236, 242, 255))
    for i, p in enumerate(pgs):
        y = 300 + i * (ph + gap); sh = Image.new('RGBA', (pw + 40, ph + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((20, 26, pw + 20, ph + 26), fill=(0, 0, 0, 60))
        strip.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), ((VW - pw) // 2 - 20, y - 20)); strip.alpha_composite(p, ((VW - pw) // 2, y))
    stops = [300 + i * (ph + gap) + ph / 2 - VH / 2 for i in range(len(pgs))]
    bar = Image.new('RGBA', (VW, 150), (255, 255, 255, 245)); db = ImageDraw.Draw(bar)
    db.text((VW / 2, 92), '3rd_Grade_Math_Games.pdf', font=ImageFont.truetype(os.path.join(FT, 'Nunito-ExtraBold.ttf'), 40), fill=INK, anchor='mm')
    db.line([(0, 149), (VW, 149)], fill=(210, 210, 220), width=2)
    T = len(stops) * hold + (len(stops) - 1) * move + 0.3
    wr = Writer('pdf_rolagem')
    for f in range(int(T * FPS)):
        t = f / FPS; seg = hold + move; i = int(t // seg); r = t - i * seg
        if i >= len(stops) - 1: off = stops[-1]
        else: off = stops[i] if r < hold else lerp(stops[i], stops[i + 1], ease((r - hold) / move))
        fr = strip.crop((0, int(off), VW, int(off) + VH)); fr.alpha_composite(bar, (0, 0))
        n = min(10, int(round((off - stops[0]) / (ph + gap))) + 1)
        db2 = ImageDraw.Draw(fr); db2.rounded_rectangle((VW / 2 - 90, VH - 150, VW / 2 + 90, VH - 90), 30, fill=(40, 36, 64, 200))
        db2.text((VW / 2, VH - 120), f'{n} / 10', font=ImageFont.truetype(os.path.join(FT, 'Nunito-ExtraBold.ttf'), 34), fill=(255, 255, 255), anchor='mm')
        wr.add(fr)
    wr.close()

# ------------------------------------------------------------------ G: mockup com zoom lento
def light_bg(seed=2):
    y, x = np.mgrid[0:VH, 0:VW].astype(np.float32)
    r = np.sqrt((x - VW / 2) ** 2 + (y - 900) ** 2) / 1300
    c0, c1 = np.array([255, 252, 240]), np.array([250, 232, 205])
    img = Image.fromarray((c0 + (c1 - c0) * r[..., None].clip(0, 1)).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    cols = [(255, 107, 107), (61, 139, 253), (46, 191, 107), (255, 200, 61), (108, 60, 225), (255, 146, 43)]
    for _ in range(46):
        x0, y0 = rng.randint(0, VW), rng.randint(0, VH); s = rng.randint(8, 18); c = rng.choice(cols) + (150,)
        if rng.random() < 0.5: d.ellipse((x0, y0, x0 + s, y0 + s), fill=c)
        else: d.rounded_rectangle((x0, y0, x0 + s * 2, y0 + s * 0.8), 4, fill=c)
    return img

def mockup_hero(dur=4.0):
    bg = light_bg(); hero = Image.open(os.path.join(MK, 'mockup_hero.png')).convert('RGBA')
    wr = Writer('mockup_hero')
    for f in range(int(dur * FPS)):
        t = f / FPS; z = 1.0 + 0.10 * ease(t / dur); w = int(900 * z); h = int(hero.height * w / hero.width)
        im = bg.copy(); hh = hero.resize((w, h), Image.LANCZOS)
        im.alpha_composite(hh, (int(VW / 2 - w / 2), int(870 - h / 2 + 8 * math.sin(t * 2.2))))
        wr.add(im)
    wr.close()

ALL = {'cena_atividade': cena_atividade, 'cena_pintando': cena_pintando, 'cena_jogo': cena_jogo, 'cena_impressora': cena_impressora,
       'cena_cartas': cena_cartas, 'pdf_rolagem': pdf_rolagem, 'mockup_hero': mockup_hero}
if __name__ == '__main__':
    for n in (sys.argv[1:] or ALL): ALL[n]()
