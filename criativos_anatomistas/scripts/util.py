"""Funções compartilhadas: easing, fundo claro, mockup do produto e gravação mockup_hero.mp4."""
import os, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'pagina_imgs'); MK = os.path.join(ROOT, 'mockups'); GR = os.path.join(ROOT, 'gravacoes')
VW, VH, FPS = 1080, 1920, 30
ease = lambda x: 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, x)))
def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
lerp = lambda a, b, t: a + (b - a) * t

def light_bg(seed=2):
    """fundo claro rosado (cor da marca) com confetes discretos"""
    y, x = np.mgrid[0:VH, 0:VW].astype(np.float32)
    r = np.sqrt((x - VW / 2) ** 2 + (y - 900) ** 2) / 1300
    c0, c1 = np.array([252, 248, 255]), np.array([226, 212, 252])
    img = Image.fromarray((c0 + (c1 - c0) * r[..., None].clip(0, 1)).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img); rng = random.Random(seed)
    cols = [(232, 71, 79), (242, 140, 40), (124, 92, 224), (43, 168, 160), (59, 111, 216), (224, 85, 154)]
    for _ in range(40):
        x0, y0 = rng.randint(0, VW), rng.randint(0, VH); s = rng.randint(8, 16); c = rng.choice(cols) + (120,)
        if rng.random() < 0.5: d.ellipse((x0, y0, x0 + s, y0 + s), fill=c)
        else: d.rounded_rectangle((x0, y0, x0 + s * 2, y0 + s * 0.8), 4, fill=c)
    return img

def rounded(img, r):
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), r, fill=255)
    o = img.convert('RGBA'); o.putalpha(m); return o

def shadow(layer, blur=26, off=(16, 26), alpha=105):
    a = layer.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh = Image.new('RGBA', layer.size, (60, 10, 40, 0)); sh.putalpha(a); sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new('RGBA', layer.size, (0, 0, 0, 0)); out.alpha_composite(sh, off); return out

def phone(scr, w=360):
    s = Image.open(os.path.join(IMG, scr)).convert('RGB'); h = int(w * s.height / s.width); bez = 16
    t = Image.new('RGBA', (w + 2 * bez, h + 2 * bez), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, t.width - 1, t.height - 1), 58, fill=(28, 26, 34, 255))
    d.rounded_rectangle((3, 3, t.width - 4, t.height - 4), 56, outline=(120, 110, 125, 255), width=3)
    t.alpha_composite(rounded(s.resize((w, h), Image.LANCZOS), 44), (bez, bez))
    d = ImageDraw.Draw(t); d.rounded_rectangle((t.width / 2 - 52, bez + 10, t.width / 2 + 52, bez + 38), 14, fill=(28, 26, 34, 255))
    return t

def laptop(scr, w=1000):
    s = Image.open(os.path.join(IMG, scr)).convert('RGB'); h = int(w * s.height / s.width); bez = 24
    lid = Image.new('RGBA', (w + 2 * bez, h + 2 * bez + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(lid)
    d.rounded_rectangle((0, 0, lid.width - 1, lid.height - 1), 30, fill=(30, 28, 36, 255))
    lid.alpha_composite(rounded(s.resize((w, h), Image.LANCZOS), 8), (bez, bez + 6))
    base_h = 46; out = Image.new('RGBA', (lid.width + 160, lid.height + base_h), (0, 0, 0, 0)); out.alpha_composite(lid, (80, 0))
    d = ImageDraw.Draw(out)
    d.polygon([(40, lid.height), (out.width - 40, lid.height), (out.width, lid.height + base_h - 14), (0, lid.height + base_h - 14)], fill=(205, 200, 210, 255))
    d.rounded_rectangle((0, lid.height + base_h - 18, out.width, lid.height + base_h), 10, fill=(170, 164, 176, 255))
    d.rounded_rectangle((out.width / 2 - 110, lid.height, out.width / 2 + 110, lid.height + 12), 6, fill=(170, 164, 176, 255))
    return out

def hero(canvas=(1600, 1250)):
    out = Image.new('RGBA', canvas, (0, 0, 0, 0))
    L = Image.new('RGBA', canvas, (0, 0, 0, 0)); lp = laptop('img04.png', 1120); L.alpha_composite(lp, (0, 120))
    out.alpha_composite(shadow(L)); out.alpha_composite(L)
    for scr, x, y, ang, w in [('img07.png', 1000, 260, -4, 330), ('img01.png', 1180, 330, 4, 360)]:
        p = phone(scr, w).rotate(ang, resample=Image.BICUBIC, expand=True)
        L = Image.new('RGBA', canvas, (0, 0, 0, 0)); L.alpha_composite(p, (min(x, canvas[0] - p.width), y)); out.alpha_composite(shadow(L)); out.alpha_composite(L)
    return out.crop(out.getbbox())

def mockup_hero_mp4(dur=4.0):
    os.makedirs(MK, exist_ok=True); h = hero(); h.save(os.path.join(MK, 'mockup_hero.png'))
    bg = light_bg(); path = os.path.join(GR, 'mockup_hero.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for f in range(int(dur * FPS)):
        t = f / FPS; z = 1.0 + 0.10 * ease(t / dur); w = int(1000 * z); hh = h.resize((w, int(h.height * w / h.width)), Image.LANCZOS)
        im = bg.copy(); im.alpha_composite(hh, (int(VW / 2 - w / 2), int(880 - hh.height / 2 + 8 * math.sin(t * 2.2))))
        p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('ok', path)

if __name__ == '__main__':
    mockup_hero_mp4()
