"""Gera o entregável: 10 páginas (capa + 9 jogos) de '3rd Grade Math Games'.
Saída: criativos/entregavel/pagina_XX.png, 3rd_Grade_Math_Games_amostra.pdf, respostas.json
"""
import json, math, random, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'entregavel'); os.makedirs(OUT, exist_ok=True)
FT = os.path.join(ROOT, 'fontes')
W, H, S = 1700, 2200, 2          # letter @200 dpi, desenhado em 2x

PURPLE = (108, 60, 225); YELLOW = (255, 200, 61); CORAL = (255, 107, 107)
TEAL = (34, 184, 167); BLUE = (61, 139, 253); GREEN = (46, 191, 107)
ORANGE = (255, 146, 43); PINK = (255, 122, 182); INK = (40, 36, 64); GREY = (150, 150, 170)
LIGHT = {PURPLE: (240, 234, 255), YELLOW: (255, 247, 220), CORAL: (255, 236, 236), TEAL: (225, 248, 245),
         BLUE: (230, 240, 255), GREEN: (228, 248, 236), ORANGE: (255, 240, 225), PINK: (255, 235, 245)}

def F(name, size): return ImageFont.truetype(os.path.join(FT, name), int(size * S))
TITLE = lambda s: F('Fredoka-Bold.ttf', s)
BODY = lambda s: F('Nunito-ExtraBold.ttf', s)
BLACK = lambda s: F('Nunito-Black.ttf', s)

answers = {}

class Page:
    def __init__(self, bg=(255, 255, 255)):
        self.im = Image.new('RGB', (W * S, H * S), bg); self.d = ImageDraw.Draw(self.im)
    def p(self, *xy): return [v * S for v in xy]
    def rr(self, box, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle(self.p(*box), r * S, fill=fill, outline=outline, width=int(width * S))
    def ell(self, box, fill=None, outline=None, width=0):
        self.d.ellipse(self.p(*box), fill=fill, outline=outline, width=int(width * S))
    def line(self, pts, fill, width):
        self.d.line([v * S for xy in pts for v in xy], fill=fill, width=int(width * S), joint='curve')
    def poly(self, pts, fill=None, outline=None, width=0):
        self.d.polygon([v * S for xy in pts for v in xy], fill=fill, outline=outline, width=int(width * S))
    def text(self, xy, s, font, fill=INK, anchor='la', stroke=0, stroke_fill=None):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font, fill=fill, anchor=anchor,
                    stroke_width=int(stroke * S), stroke_fill=stroke_fill)
    def tw(self, s, font): return self.d.textlength(s, font=font) / S
    def save(self, n):
        im = self.im.resize((W, H), Image.LANCZOS); im.save(os.path.join(OUT, f'pagina_{n:02d}.png')); return im

def star(pg, cx, cy, r, fill, rot=-90):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45; a = math.radians(rot + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pg.poly(pts, fill=fill)

def header(pg, n, title, color, instr):
    pg.rr((60, 60, W - 60, H - 60), 50, outline=color, width=10)
    pg.rr((110, 110, W - 110, 330), 44, fill=color)
    pg.text((W / 2, 205), title, TITLE(92), fill=(255, 255, 255), anchor='mm')
    pg.ell((130, 130, 240, 240), fill=YELLOW); pg.text((185, 187), str(n), TITLE(60), fill=INK, anchor='mm')
    star(pg, W - 185, 220, 52, YELLOW)
    pg.text((140, 360), 'Name: ______________________', BODY(34), fill=GREY)
    pg.text((W - 140, 360), 'Date: ____________', BODY(34), fill=GREY, anchor='ra')
    y = 440
    for ln in instr:
        pg.text((W / 2, y), ln, BODY(40), fill=INK, anchor='mm'); y += 56
    pg.text((W / 2, H - 105), f'3rd Grade Math Games  ·  page {n}', BODY(28), fill=GREY, anchor='mm')

def blank(pg, x, y, w, color=INK):
    pg.line([(x, y), (x + w, y)], fill=color, width=5)

def die(pg, cx, cy, s, n, fill=(255, 255, 255), dot=INK):
    pg.rr((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), s * 0.18, fill=fill, outline=INK, width=5)
    o = s * 0.27; r = s * 0.085
    spots = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
             5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[n]
    for dx, dy in spots: pg.ell((cx + dx * o - r, cy + dy * o - r, cx + dx * o + r, cy + dy * o + r), fill=dot)

def pencil(pg, x, y, L, ang, col):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; w = 22
    body = [(x + nx * w, y + ny * w), (x + ux * L + nx * w, y + uy * L + ny * w), (x + ux * L - nx * w, y + uy * L - ny * w), (x - nx * w, y - ny * w)]
    pg.poly(body, fill=col, outline=INK, width=4)
    tip = [(x + ux * L + nx * w, y + uy * L + ny * w), (x + ux * (L + 70), y + uy * (L + 70)), (x + ux * L - nx * w, y + uy * L - ny * w)]
    pg.poly(tip, fill=(250, 220, 170), outline=INK, width=4)
    pg.poly([(x + ux * (L + 48) + nx * 7, y + uy * (L + 48) + ny * 7), (x + ux * (L + 70), y + uy * (L + 70)), (x + ux * (L + 48) - nx * 7, y + uy * (L + 48) - ny * 7)], fill=INK)
    er = [(x + nx * w, y + ny * w), (x - ux * 40 + nx * w, y - uy * 40 + ny * w), (x - ux * 40 - nx * w, y - uy * 40 - ny * w), (x - nx * w, y - ny * w)]
    pg.poly(er, fill=PINK, outline=INK, width=4)

# ---------------------------------------------------------------- 1 CAPA
def capa(thumbs):
    pg = Page((255, 250, 236))
    for (x, y, r, c) in [(150, 140, 40, CORAL), (W - 140, 1120, 34, TEAL), (120, 1150, 30, BLUE), (W - 150, 2090, 36, ORANGE), (150, 2090, 30, PURPLE)]:
        star(pg, x, y, r, c)
    pg.rr((150, 250, W - 150, 1010), 70, fill=PURPLE)
    pg.rr((360, 190, W - 360, 310), 60, fill=YELLOW)
    pg.text((W / 2, 252), '3RD GRADE', TITLE(78), fill=INK, anchor='mm')
    pg.text((W / 2, 470), 'MATH', TITLE(240), fill=(255, 255, 255), anchor='mm', stroke=6, stroke_fill=INK)
    pg.text((W / 2, 700), 'GAMES', TITLE(240), fill=YELLOW, anchor='mm', stroke=6, stroke_fill=INK)
    pg.text((W / 2, 900), 'Print & Play  ·  Learn by Playing', BODY(54), fill=(255, 255, 255), anchor='mm')
    # leque de páginas reais
    base = pg.im
    for k, (th, ang, cx) in enumerate([(thumbs[0], 12, 560), (thumbs[2], -12, 1140), (thumbs[1], 0, 850)]):
        t = th.resize((int(440 * S), int(570 * S)), Image.LANCZOS).convert('RGBA')
        sh = Image.new('RGBA', (t.width + 40 * S, t.height + 40 * S), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((20 * S, 30 * S, t.width + 20 * S, t.height + 30 * S), 16 * S, fill=(0, 0, 0, 70))
        from PIL import ImageFilter
        sh = sh.filter(ImageFilter.GaussianBlur(12 * S)); sh.alpha_composite(t, (20 * S, 20 * S))
        sh = sh.rotate(ang, resample=Image.BICUBIC, expand=True)
        base.paste(sh, (int(cx * S - sh.width / 2), int(1400 * S - sh.height / 2)), sh)
    pg.d = ImageDraw.Draw(base)
    cx, cy, r = W - 260, 1150, 170
    for k in range(24):
        a = math.radians(k * 15); pg.ell((cx + (r - 8) * math.cos(a) - 30, cy + (r - 8) * math.sin(a) - 30, cx + (r - 8) * math.cos(a) + 30, cy + (r - 8) * math.sin(a) + 30), fill=CORAL)
    pg.ell((cx - r, cy - r, cx + r, cy + r), fill=CORAL, outline=(255, 255, 255), width=10)
    pg.text((cx, cy - 25), '100+', TITLE(110), fill=(255, 255, 255), anchor='mm')
    pg.text((cx, cy + 65), 'GAMES', TITLE(52), fill=YELLOW, anchor='mm')
    die(pg, 250, 1640, 170, 5); die(pg, 1450, 1640, 150, 3, fill=YELLOW)
    chips = [('Multiplication', CORAL), ('Division', BLUE), ('Fractions', GREEN), ('Telling Time', ORANGE),
             ('Money', TEAL), ('Area & Perimeter', PURPLE), ('Place Value', PINK)]
    rows = [chips[:4], chips[4:]]; y = 1745
    for row in rows:
        ws = [pg.tw(t, BODY(44)) + 64 for t, c in row]; x = (W - sum(ws) - 20 * (len(row) - 1)) / 2
        for (t, c), w in zip(row, ws):
            pg.rr((x, y, x + w, y + 80), 40, fill=c); pg.text((x + w / 2, y + 40), t, BODY(44), fill=(255, 255, 255), anchor='mm'); x += w + 20
        y += 98
    pg.rr((260, 1950, W - 260, 2060), 55, fill=GREEN)
    pg.text((W / 2, 2005), 'Ages 8–9  ·  Ready to Print', TITLE(60), fill=(255, 255, 255), anchor='mm')
    pg.text((W / 2, 2120), 'Bingo · Board Games · Card Games · Mazes · Puzzles', BODY(38), fill=INK, anchor='mm')
    return pg.save(1)

# ---------------------------------------------------------------- 2 BINGO
def bingo():
    pg = Page(); header(pg, 2, 'Multiplication Bingo', CORAL,
                        ['Call a fact (like 6 × 7). Find the answer and', 'cover it. Five in a row wins!'])
    nums = [6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 24, 25, 27, 28, 30, 32, 35, 36, 40, 42, 45, 48, 49]
    random.seed(7); random.shuffle(nums)
    x0, y0, c = 300, 600, 220
    for i, L in enumerate('BINGO'):
        pg.rr((x0 + i * c + 8, y0, x0 + (i + 1) * c - 8, y0 + 140), 30, fill=[CORAL, ORANGE, YELLOW, GREEN, BLUE][i])
        pg.text((x0 + i * c + c / 2, y0 + 75), L, TITLE(100), fill=(255, 255, 255), anchor='mm')
    k = 0; cells = []
    for r in range(5):
        for col in range(5):
            bx, by = x0 + col * c, y0 + 155 + r * c
            pg.rr((bx + 8, by + 8, bx + c - 8, by + c - 8), 26, fill=LIGHT[CORAL] if (r + col) % 2 else (255, 255, 255), outline=CORAL, width=5)
            if r == 2 and col == 2:
                star(pg, bx + c / 2, by + c / 2 - 15, 62, YELLOW); pg.text((bx + c / 2, by + c - 45), 'FREE', TITLE(40), fill=CORAL, anchor='mm')
            else:
                pg.text((bx + c / 2, by + c / 2), str(nums[k]), TITLE(96), fill=INK, anchor='mm'); cells.append((bx + c / 2, by + c / 2, nums[k])); k += 1
    pg.rr((200, 1920, W - 200, 2060), 40, fill=LIGHT[YELLOW])
    pg.text((W / 2, 1990), 'Caller cards: 2×3 · 2×4 · 3×3 · 2×5 · 3×4 · 2×7 · 3×5 · 4×4 · 3×6 · 4×5 · 3×7 · 4×6 ...', BODY(30), fill=INK, anchor='mm')
    answers['bingo'] = {'circulos': [(x, y) for x, y, n in cells[:8]]}
    return pg.save(2)

# ---------------------------------------------------------------- 3 CORRIDA
def corrida():
    pg = Page(); header(pg, 3, 'Times Table Race', BLUE,
                        ['Roll the die and move. Say the answer to land!', 'Wrong answer? Go back 1 space.'])
    facts = ['START', '2×6', '3×4', '5×5', '4×7', 'ROLL\nAGAIN', '6×3', '7×7', '8×2', '9×3', 'BACK\n2', '6×6',
             '4×8', '3×9', '7×6', 'ROLL\nAGAIN', '8×5', '9×4', '6×8', 'BACK\n2', '7×8', '9×9', '8×8', 'FINISH']
    cols = [CORAL, ORANGE, YELLOW, GREEN, TEAL, BLUE, PURPLE, PINK]
    c = 250; x0, y0 = 225, 640; pos = []
    for i, f in enumerate(facts):
        r, k = divmod(i, 5); col = k if r % 2 == 0 else 4 - k
        bx, by = x0 + col * c, y0 + r * 230; pos.append((bx + c / 2, by + 105))
    for i in range(len(pos) - 1): pg.line([pos[i], pos[i + 1]], fill=(220, 220, 235), width=40)
    for i, f in enumerate(facts):
        cx, cy = pos[i]
        special = f in ('START', 'FINISH')
        colr = GREEN if f == 'START' else CORAL if f == 'FINISH' else cols[i % len(cols)]
        pg.rr((cx - 110, cy - 95, cx + 110, cy + 95), 36, fill=colr, outline=INK, width=5)
        fnt = TITLE(44) if ('\n' in f or special) else TITLE(70)
        pg.d.multiline_text((cx * S, cy * S), f, font=fnt, fill=(255, 255, 255), anchor='mm', align='center', spacing=4 * S)
    die(pg, 1250, 1900, 170, 4); die(pg, 1460, 1880, 140, 2, fill=YELLOW)
    for i, colr in enumerate([CORAL, BLUE, GREEN]):
        cx = 260 + i * 130; pg.ell((cx - 45, 1850, cx + 45, 1940), fill=colr, outline=INK, width=5); pg.ell((cx - 30, 1780, cx + 30, 1850), fill=colr, outline=INK, width=5)
    pg.text((660, 1895), 'Players: 2–4', BODY(44), fill=INK, anchor='lm')
    answers['corrida'] = {'casas': pos}
    return pg.save(3)

# ---------------------------------------------------------------- 4 PIZZA
def pizza_draw(pg, cx, cy, r, n, seed):
    pg.ell((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=(222, 160, 90), outline=INK, width=5)
    pg.ell((cx - r, cy - r, cx + r, cy + r), fill=(255, 210, 90))
    random.seed(seed)
    for _ in range(int(n * 1.6)):
        a = random.uniform(0, 6.28); d = random.uniform(0.25, 0.8) * r; pr = r * 0.11
        x, y = cx + d * math.cos(a), cy + d * math.sin(a); pg.ell((x - pr, y - pr, x + pr, y + pr), fill=(214, 60, 60))
    for k in range(n):
        a = math.radians(-90 + k * 360 / n); pg.line([(cx, cy), (cx + (r + 10) * math.cos(a), cy + (r + 10) * math.sin(a))], fill=INK, width=5)

def friend(pg, cx, cy, colr):
    pg.ell((cx - 26, cy - 60, cx + 26, cy - 8), fill=(255, 215, 180), outline=INK, width=4)
    pg.rr((cx - 34, cy - 4, cx + 34, cy + 60), 26, fill=colr, outline=INK, width=4)

def pizza():
    pg = Page(); header(pg, 4, 'Division Pizza Party', ORANGE,
                        ['Share the slices fairly! How many slices', 'does each friend get?'])
    probs = [(12, 4), (8, 2), (15, 3), (18, 6)]; res = []
    for i, (sl, fr) in enumerate(probs):
        r_, c_ = divmod(i, 2); bx, by = 140 + c_ * 730, 600 + r_ * 680
        pg.rr((bx, by, bx + 690, by + 640), 40, fill=LIGHT[ORANGE], outline=ORANGE, width=6)
        pizza_draw(pg, bx + 200, by + 230, 150, sl, i)
        for k in range(fr):
            friend(pg, bx + 410 + (k % 3) * 95, by + 140 + (k // 3) * 150, [CORAL, BLUE, GREEN, PURPLE, TEAL, PINK][k])
        pg.text((bx + 345, by + 470), f'{sl} slices ÷ {fr} friends', BODY(44), fill=INK, anchor='mm')
        pg.text((bx + 160, by + 560), '=', TITLE(70), fill=INK, anchor='mm')
        blank(pg, bx + 220, by + 590, 140)
        pg.text((bx + 380, by + 565), 'each', BODY(44), fill=INK, anchor='lm')
        res.append((bx + 290, by + 555, str(sl // fr)))
    pg.rr((200, 1980, W - 200, 2060), 40, fill=LIGHT[YELLOW])
    pg.text((W / 2, 2020), 'Bonus: 24 slices ÷ 8 friends = ____', BODY(40), fill=INK, anchor='mm')
    answers['pizza'] = {'respostas': res}
    return pg.save(4)

# ---------------------------------------------------------------- 5 FRAÇÕES
def frac_label(pg, cx, y, a, b, colr):
    pg.text((cx, y), str(a), TITLE(64), fill=colr, anchor='mm'); pg.line([(cx - 34, y + 42), (cx + 34, y + 42)], fill=colr, width=7)
    pg.text((cx, y + 86), str(b), TITLE(64), fill=colr, anchor='mm')

def fracoes():
    pg = Page(); header(pg, 5, 'Fraction Coloring Fun', GREEN,
                        ['Color the fraction shown under each shape.', 'Use a different color for each one!'])
    shapes = [('circle', 4, 3, CORAL), ('rect', 3, 1, BLUE), ('rect', 6, 5, PURPLE),
              ('circle', 8, 3, ORANGE), ('square', 2, 1, TEAL), ('rect', 4, 2, PINK)]
    regions = []
    for i, (kind, n, k, colr) in enumerate(shapes):
        r_, c_ = divmod(i, 3); cx, cy = 330 + c_ * 520, 760 + r_ * 620
        if kind == 'circle':
            R = 170; pg.ell((cx - R, cy - R, cx + R, cy + R), fill=(255, 255, 255), outline=INK, width=7)
            for j in range(n):
                a = math.radians(-90 + j * 360 / n); pg.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=INK, width=6)
            regions.append({'tipo': 'circle', 'cx': cx, 'cy': cy, 'R': R, 'n': n, 'k': k, 'cor': colr})
        else:
            w, h = (360, 230) if kind == 'rect' else (300, 300)
            x0, y0 = cx - w / 2, cy - h / 2
            pg.rr((x0, y0, x0 + w, y0 + h), 6, fill=(255, 255, 255), outline=INK, width=7)
            for j in range(1, n): pg.line([(x0 + j * w / n, y0), (x0 + j * w / n, y0 + h)], fill=INK, width=6)
            regions.append({'tipo': 'rect', 'x0': x0, 'y0': y0, 'w': w, 'h': h, 'n': n, 'k': k, 'cor': colr})
        frac_label(pg, cx, cy + 220, k, n, colr)
    pg.rr((150, 1960, W - 150, 2060), 40, fill=LIGHT[GREEN])
    pg.text((W / 2, 2010), 'Challenge: Which is bigger, 1/2 or 1/4?  ______', BODY(42), fill=INK, anchor='mm')
    answers['fracoes'] = {'regioes': regions}
    return pg.save(5)

# ---------------------------------------------------------------- 6 LABIRINTO
def labirinto():
    pg = Page(); header(pg, 6, 'Place Value Maze', PURPLE,
                        ['Find the way out! Step only on numbers that', 'have a 7 in the TENS place (like 375).'])
    path = [(0, 0), (1, 0), (1, 1), (1, 2), (2, 2), (3, 2), (3, 1), (4, 1), (5, 1), (5, 2), (5, 3), (4, 3), (4, 4), (4, 5), (5, 5)]
    random.seed(11); grid = {}
    for (r, c) in [(a, b) for a in range(6) for b in range(6)]:
        if (c, r) in path:
            h, o = random.randint(1, 9), random.randint(0, 9); grid[(c, r)] = h * 100 + 70 + o
        else:
            while True:
                h, t, o = random.randint(1, 9), random.randint(0, 9), random.randint(0, 9)
                if t != 7: break
            if random.random() < 0.4: o = 7 if random.random() < 0.5 else o; h = 7 if o != 7 else h
            grid[(c, r)] = h * 100 + t * 10 + o
    c = 220; x0, y0 = (W - 6 * c) / 2, 640; cent = {}
    for (cx_, cy_), v in grid.items():
        bx, by = x0 + cx_ * c, y0 + cy_ * c
        pg.rr((bx + 10, by + 10, bx + c - 10, by + c - 10), 34, fill=LIGHT[PURPLE], outline=PURPLE, width=5)
        pg.text((bx + c / 2, by + c / 2), str(v), TITLE(78), fill=INK, anchor='mm'); cent[(cx_, cy_)] = (bx + c / 2, by + c / 2)
    pg.rr((x0 - 30, y0 - 120, x0 + 230, y0 - 20), 40, fill=GREEN); pg.text((x0 + 100, y0 - 70), 'START', TITLE(52), fill=(255, 255, 255), anchor='mm')
    pg.rr((x0 + 6 * c - 260, y0 + 6 * c + 20, x0 + 6 * c + 30, y0 + 6 * c + 120), 40, fill=CORAL); pg.text((x0 + 6 * c - 115, y0 + 6 * c + 70), 'FINISH', TITLE(52), fill=(255, 255, 255), anchor='mm')
    for (a, b) in path: assert (grid[(a, b)] // 10) % 10 == 7
    answers['labirinto'] = {'caminho': [cent[p] for p in path]}
    return pg.save(6)

# ---------------------------------------------------------------- 7 RELÓGIOS
def relogio(pg, cx, cy, R, hh, mm):
    pg.ell((cx - R - 16, cy - R - 16, cx + R + 16, cy + R + 16), fill=BLUE)
    pg.ell((cx - R, cy - R, cx + R, cy + R), fill=(255, 255, 255), outline=INK, width=5)
    for k in range(60):
        a = math.radians(k * 6 - 90); L = 22 if k % 5 == 0 else 10
        pg.line([(cx + (R - 6) * math.cos(a), cy + (R - 6) * math.sin(a)), (cx + (R - 6 - L) * math.cos(a), cy + (R - 6 - L) * math.sin(a))], fill=INK, width=5 if k % 5 == 0 else 2)
    for k in range(1, 13):
        a = math.radians(k * 30 - 90); pg.text((cx + (R - 58) * math.cos(a), cy + (R - 58) * math.sin(a)), str(k), TITLE(38), fill=INK, anchor='mm')
    am = math.radians(mm * 6 - 90); ah = math.radians((hh % 12 + mm / 60) * 30 - 90)
    pg.line([(cx, cy), (cx + R * 0.5 * math.cos(ah), cy + R * 0.5 * math.sin(ah))], fill=CORAL, width=16)
    pg.line([(cx, cy), (cx + R * 0.78 * math.cos(am), cy + R * 0.78 * math.sin(am))], fill=INK, width=10)
    pg.ell((cx - 16, cy - 16, cx + 16, cy + 16), fill=INK)

def relogios():
    pg = Page(); header(pg, 7, 'What Time Is It?', TEAL,
                        ['Read each clock and write the time.', 'The short red hand shows the hour!'])
    times = [(3, 0), (7, 30), (10, 15), (1, 45), (4, 20), (9, 5)]; res = []
    for i, (h, m) in enumerate(times):
        r_, c_ = divmod(i, 3); cx, cy = 330 + c_ * 520, 790 + r_ * 640
        relogio(pg, cx, cy, 185, h, m)
        blank(pg, cx - 70, cy + 300, 70); pg.text((cx, cy + 270), ':', TITLE(64), fill=INK, anchor='mm'); blank(pg, cx + 10, cy + 300, 70)
        res.append((cx, cy + 262, f'{h}:{m:02d}'))
    answers['relogios'] = {'respostas': res}
    return pg.save(7)

# ---------------------------------------------------------------- 8 ÁREA
def area():
    pg = Page(); header(pg, 8, 'Area & Perimeter Builder', PINK,
                        ['Count the squares to find the AREA.', 'Add the sides to find the PERIMETER.'])
    u = 62; gx0, gy0, gw, gh = 150, 600, 22, 21
    for i in range(gw + 1): pg.line([(gx0 + i * u, gy0), (gx0 + i * u, gy0 + gh * u)], fill=(225, 225, 238), width=2)
    for j in range(gh + 1): pg.line([(gx0, gy0 + j * u), (gx0 + gw * u, gy0 + j * u)], fill=(225, 225, 238), width=2)
    rects = [(1, 1, 4, 3, CORAL), (8, 1, 5, 2, BLUE), (16, 1, 3, 3, GREEN), (1, 8, 6, 4, ORANGE), (11, 8, 7, 2, PURPLE)]
    res = []
    for k, (x, y, w, h, colr) in enumerate(rects):
        X, Y = gx0 + x * u, gy0 + y * u
        pg.d.rectangle(pg.p(X, Y, X + w * u, Y + h * u), fill=LIGHT[colr] if colr in LIGHT else colr, outline=colr, width=7 * S)
        for i in range(1, w): pg.line([(X + i * u, Y), (X + i * u, Y + h * u)], fill=colr, width=2)
        for j in range(1, h): pg.line([(X, Y + j * u), (X + w * u, Y + j * u)], fill=colr, width=2)
        pg.text((X + w * u / 2, Y - 26), f'{w}', BODY(34), fill=colr, anchor='mm'); pg.text((X - 26, Y + h * u / 2), f'{h}', BODY(34), fill=colr, anchor='mm')
        pg.ell((X + 8, Y + 8, X + 58, Y + 58), fill=colr); pg.text((X + 33, Y + 33), 'ABCDE'[k], TITLE(32), fill=(255, 255, 255), anchor='mm')
    y = 1440
    for k, (x, yy, w, h, colr) in enumerate(rects):
        pg.ell((160, y - 30, 220, y + 30), fill=colr); pg.text((190, y), 'ABCDE'[k], TITLE(36), fill=(255, 255, 255), anchor='mm')
        pg.text((260, y), 'Area =', BODY(42), fill=INK, anchor='lm'); blank(pg, 410, y + 26, 130); pg.text((560, y), 'squares', BODY(42), fill=INK, anchor='lm')
        pg.text((850, y), 'Perimeter =', BODY(42), fill=INK, anchor='lm'); blank(pg, 1100, y + 26, 130); pg.text((1250, y), 'units', BODY(42), fill=INK, anchor='lm')
        res.append(((475, y - 6, str(w * h)), (1165, y - 6, str(2 * (w + h))))); y += 120
    answers['area'] = {'respostas': res}
    return pg.save(8)

# ---------------------------------------------------------------- 9 DINHEIRO
def coin(pg, cx, cy, r, label, fill):
    pg.ell((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=INK, width=4)
    pg.ell((cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), outline=(255, 255, 255), width=3)
    pg.text((cx, cy), label, TITLE(r * 0.7), fill=INK, anchor='mm')

def item_icon(pg, kind, cx, cy):
    if kind == 'pencil': pencil(pg, cx - 120, cy + 30, 160, -20, YELLOW)
    elif kind == 'apple':
        pg.ell((cx - 75, cy - 60, cx + 75, cy + 80), fill=CORAL, outline=INK, width=5); pg.line([(cx, cy - 60), (cx + 10, cy - 100)], fill=INK, width=8)
        pg.ell((cx + 10, cy - 105, cx + 60, cy - 75), fill=GREEN, outline=INK, width=4)
    elif kind == 'juice':
        pg.rr((cx - 55, cy - 70, cx + 55, cy + 85), 12, fill=ORANGE, outline=INK, width=5); pg.line([(cx + 20, cy - 70), (cx + 40, cy - 120)], fill=INK, width=8)
        pg.ell((cx - 30, cy - 10, cx + 30, cy + 50), fill=YELLOW)
    elif kind == 'eraser':
        pg.poly([(cx - 90, cy + 10), (cx + 30, cy - 50), (cx + 90, cy - 10), (cx - 30, cy + 50)], fill=PINK, outline=INK, width=5)
    elif kind == 'sticker': star(pg, cx, cy, 80, YELLOW)
    elif kind == 'car':
        pg.rr((cx - 100, cy - 20, cx + 100, cy + 40), 20, fill=BLUE, outline=INK, width=5); pg.rr((cx - 55, cy - 65, cx + 50, cy - 10), 18, fill=BLUE, outline=INK, width=5)
        for dx in (-55, 55): pg.ell((cx + dx - 28, cy + 18, cx + dx + 28, cy + 74), fill=INK)

def dinheiro():
    pg = Page(); header(pg, 9, 'Money Market', TEAL,
                        ['Shop at the market! Add the prices and', 'find your change.'])
    items = [('pencil', 25), ('eraser', 40), ('apple', 55), ('sticker', 15), ('juice', 70), ('car', 85)]
    for i, (k, p) in enumerate(items):
        r_, c_ = divmod(i, 3); bx, by = 160 + c_ * 480, 560 + r_ * 400
        pg.rr((bx, by, bx + 440, by + 360), 36, fill=LIGHT[TEAL], outline=TEAL, width=6)
        item_icon(pg, k, bx + 220, by + 150)
        pg.rr((bx + 120, by + 265, bx + 320, by + 340), 30, fill=YELLOW, outline=INK, width=4)
        pg.text((bx + 220, by + 302), f'{p}¢', TITLE(50), fill=INK, anchor='mm')
    for i, (lab, fill, r) in enumerate([('25¢', (200, 200, 210), 62), ('10¢', (215, 215, 225), 48), ('5¢', (190, 190, 200), 56), ('1¢', (205, 130, 80), 50)]):
        coin(pg, 360 + i * 330, 1430, r, lab, fill)
    qs = [('pencil + eraser =', '65'), ('apple + sticker =', '70'), ('You have $1.00. Buy the juice. Change =', '30'), ('You have $1.00. Buy the car. Change =', '15')]
    y = 1580; res = []
    for q, a in qs:
        pg.text((170, y), q, BODY(44), fill=INK, anchor='lm'); x = 170 + pg.tw(q, BODY(44)) + 20
        blank(pg, x, y + 26, 130); pg.text((x + 140, y), '¢', BODY(44), fill=INK, anchor='lm'); res.append((x + 65, y - 6, a)); y += 105
    answers['dinheiro'] = {'respostas': res}
    return pg.save(9)

# ---------------------------------------------------------------- 10 CARTAS
def scissors(pg, cx, cy):
    pg.ell((cx - 50, cy - 40, cx - 10, cy), outline=INK, width=6); pg.ell((cx - 50, cy + 0, cx - 10, cy + 40), outline=INK, width=6)
    pg.line([(cx - 14, cy - 12), (cx + 50, cy + 18)], fill=INK, width=7); pg.line([(cx - 14, cy + 12), (cx + 50, cy - 18)], fill=INK, width=7)

def cartas():
    pg = Page(); header(pg, 10, 'Multiplication War', PURPLE,
                        ['Cut out the cards. Each player flips one card.', 'The bigger answer wins both cards!'])
    facts = ['3 × 4', '6 × 7', '2 × 9', '5 × 8', '7 × 7', '4 × 6', '8 × 3', '9 × 6', '6 × 6', '7 × 8', '5 × 5', '9 × 9']
    cols = [CORAL, BLUE, GREEN, ORANGE, PURPLE, TEAL]
    cw, ch = 440, 330; x0, y0 = (W - 3 * cw) / 2, 590; cards = []
    for i, f in enumerate(facts):
        r_, c_ = divmod(i, 3); bx, by = x0 + c_ * cw, y0 + r_ * ch; colr = cols[i % 6]
        pg.rr((bx + 24, by + 24, bx + cw - 24, by + ch - 24), 30, fill=colr, outline=INK, width=5)
        pg.rr((bx + 44, by + 44, bx + cw - 44, by + ch - 44), 22, fill=(255, 255, 255))
        pg.text((bx + cw / 2, by + ch / 2), f, TITLE(84), fill=colr, anchor='mm')
        star(pg, bx + 80, by + 80, 22, YELLOW); star(pg, bx + cw - 80, by + ch - 80, 22, YELLOW)
        cards.append((bx, by, cw, ch))
    for k in range(4):   # linhas de corte tracejadas
        yy = y0 + k * ch
        for xx in range(int(x0), int(x0 + 3 * cw), 40): pg.line([(xx, yy), (xx + 22, yy)], fill=GREY, width=4)
    for k in range(5):
        yy = y0 + 4 * ch if k == 4 else None
    for k in range(4):
        xx = x0 + k * cw
        for yy in range(int(y0), int(y0 + 4 * ch), 40): pg.line([(xx, yy), (xx, yy + 22)], fill=GREY, width=4)
    for xx in range(int(x0), int(x0 + 3 * cw), 40): pg.line([(xx, y0 + 4 * ch), (xx + 22, y0 + 4 * ch)], fill=GREY, width=4)
    scissors(pg, x0 - 40, y0 - 10)
    answers['cartas'] = {'cartas': cards}
    return pg.save(10)

if __name__ == '__main__':
    rest = [bingo(), corrida(), pizza(), fracoes(), labirinto(), relogios(), area(), dinheiro(), cartas()]
    pages = [capa([rest[0], rest[3], rest[5]])] + rest
    pdf = os.path.join(OUT, '3rd_Grade_Math_Games_amostra.pdf')
    pages[0].save(pdf, save_all=True, append_images=pages[1:], resolution=200)
    json.dump(answers, open(os.path.join(OUT, 'respostas.json'), 'w'), indent=1)
    print('ok', pdf)
