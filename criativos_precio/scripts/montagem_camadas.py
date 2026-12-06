"""Formato em camadas: vídeo original (desfocado e tingido) no fundo, cartão com conteúdo no meio,
apresentadora recortada (RobustVideoMatting) na frente, menor, no canto de baixo.
Reaproveita gráfico, selo, botão, legenda e mixagem de montagem_split.py / montagem.py.
Uso:
  python3 montagem_camadas.py v5 --quadros 0.5,4,20   -> prancha de teste
  python3 montagem_camadas.py v5 --ate 15             -> prévia
  python3 montagem_camadas.py v5                      -> vídeo final
"""
import os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montagem_split as S
M = S.M
from util import light_bg, ease, ease_out, lerp

VW, VH, FPS = M.VW, M.VH, M.FPS
CFG, WORDS, put, back = M.CFG, M.WORDS, S.put, M.back

# ---------------- geometria
CX0, CY0, CW, CH, CR = 60, 440, 960, 1010, 40     # cartão de conteúdo (camada do meio)
CAP_Y = 336                                       # legenda logo abaixo da frase do topo
PH = 1027; PWd = int(round(768 * PH / 1366))      # apresentadora: altura do quadro recortado (~53% da tela)
P_Y = VH - PH + 70; P_XL, P_XR = -30, VW - PWd + 30    # canto esquerdo / direito (espelhada)
T_SW = WORDS[CFG['troca_canto_palavra']]['ini'] if CFG.get('troca_canto_palavra') is not None else None

# ---------------- fundo: o próprio take, desfocado, escurecido e tingido com a cor da marca
TINT = Image.new('RGB', (VW, VH), (58, 10, 44))
def vignette():
    y, x = np.mgrid[0:VH, 0:VW].astype(np.float32); r = np.sqrt(((x - VW / 2) / (VW * 0.62)) ** 2 + ((y - VH * 0.48) / (VH * 0.6)) ** 2)
    a = (np.clip(r - 0.55, 0, 1) * 200).astype(np.uint8); v = np.zeros((VH, VW, 4), np.uint8); v[..., 3] = a; return Image.fromarray(v, 'RGBA')
VIG = vignette()
BG_VF = f'scale={VW}:{VH}:force_original_aspect_ratio=increase,crop={VW}:{VH},gblur=sigma=34'
def bg_from(b): return Image.blend(Image.frombuffer('RGB', (VW, VH), b), TINT, 0.58).convert('RGBA')

# ---------------- cartão (camada do meio)
CMASK = Image.new('L', (CW, CH), 0); ImageDraw.Draw(CMASK).rounded_rectangle((0, 0, CW - 1, CH - 1), CR, fill=255)
def card_shadow():
    sh = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX0, CY0 + 18, CX0 + CW, CY0 + CH + 18), CR, fill=(0, 0, 0, 160))
    return sh.filter(ImageFilter.GaussianBlur(26))
CSH = card_shadow()
COUT = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(COUT).rounded_rectangle((CX0, CY0, CX0 + CW, CY0 + CH), CR, outline=(255, 255, 255, 80), width=3)
SC = CFG['cenas']
def load_clip(c):
    path = os.path.join(M.ROOT, c['arquivo']); n = int(math.ceil((c['t1'] - c['t0']) * FPS)) + 8
    z, cy, cx = c.get('zoom', 1.0), c.get('cy', 0.5), c.get('cx', 0.5)
    vf = f'scale={int(CW * z)}:{int(CH * z)}:force_original_aspect_ratio=increase,crop={CW}:{CH}:(iw-{CW})*{cx}:(ih-{CH})*{cy},fps={FPS}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(c['ss']), '-i', path, '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    sz = CW * CH * 3; fr = [Image.frombuffer('RGB', (CW, CH), raw[i:i + sz]) for i in range(0, len(raw) - sz + 1, sz)]
    assert fr, path; return fr
GBG = light_bg(7).crop((CX0, 300, CX0 + CW, 300 + CH)).convert('RGB')
def grafico(t):   # gráfico da abertura (1000x760) no alto do cartão; a parte de baixo fica livre para a apresentadora
    g = S.grafico(t).resize((CW, int(760 * CW / 1000)), Image.LANCZOS); im = GBG.copy(); im.paste(g, (0, 30)); return im
CBG = light_bg(5).crop((CX0, CY0, CX0 + CW, CY0 + CH)); HERO, SEAL_S, BTN = M.HERO, S.SEAL_S, M.BTN
def card_final(t):
    u = t - M.CARD_T0; im = CBG.copy()
    sc = lerp(0.72, 1.0, back(u / 0.5)); w = int(780 * sc); h = int(HERO.height * w / HERO.width); hh = HERO.resize((w, h), Image.LANCZOS)
    if u < 0.12: hh.putalpha(hh.split()[3].point(lambda v: int(v * u / 0.12)))
    cx, cy = CW / 2 - 20, 320 + 6 * math.sin(u * 2.4); im.alpha_composite(hh, (int(cx - w / 2), int(cy - h / 2)))
    us = u - 0.30
    if us > 0: put(im, SEAL_S, cx + 300, cy - 165, s=max(0.02, back(us / 0.45)), rot=lerp(-160, -8, ease_out(us / 0.45)))
    ub = u - 0.55
    if ub > 0: put(im, BTN, CW / 2, 650, s=max(0.02, 0.82 * back(ub / 0.35) * (1 + 0.04 * math.sin(2 * math.pi * 1.7 * ub))))
    return im.convert('RGB')
M.SEAL_T = M.CARD_T0 + 0.30
FRAMES = {}
def raw_scene(c, t):
    if c.get('grafico'): return grafico(t)
    fr = FRAMES[id(c)]; return fr[min(len(fr) - 1, int(round((t - c['t0']) * FPS)))]
def card_at(t):
    if t >= M.CARD_T0: return card_final(t)
    k = next(i for i, c in enumerate(SC) if c['t0'] <= t < c['t1']); c = SC[k]; im = raw_scene(c, t); u = t - c['t0']
    z = 1.0 + 0.05 * min(1, u / max(0.5, c['t1'] - c['t0']))
    if c['t0'] > 0 and not c.get('grafico'): z *= 1 + 0.06 * (1 - ease_out(min(1, u / 0.35)))
    cw, ch = CW / z, CH / z; im = im.crop((int((CW - cw) / 2), int((CH - ch) / 2), int((CW + cw) / 2), int((CH + ch) / 2))).resize((CW, CH), Image.BICUBIC)
    if k > 0 and u < 0.16 and not SC[k - 1].get('grafico'): im = Image.blend(raw_scene(SC[k - 1], t).convert('RGB'), im.convert('RGB'), ease(u / 0.16))
    return im

# ---------------- apresentadora recortada (frente)
P_FC = f'[1:v]format=gray,scale={PWd}:{PH}[a];[0:v]scale={PWd}:{PH}[f];[f][a]alphamerge'
FGR, ALP, BGV = (os.path.join(M.ROOT, CFG[k]) for k in ('ugc_fgr', 'ugc_alpha', 'ugc_arquivo'))
class Reader:
    def __init__(self, args, size):
        self.n = size; self.p = subprocess.Popen(['ffmpeg', '-v', 'error'] + args + ['-f', 'rawvideo', '-'], stdout=subprocess.PIPE); self.last = None
    def next(self):
        b = self.p.stdout.read(self.n)
        if len(b) == self.n: self.last = b
        return self.last
def readers():
    return (Reader(['-i', FGR, '-i', ALP, '-filter_complex', P_FC, '-pix_fmt', 'rgba'], PWd * PH * 4),
            Reader(['-i', BGV, '-vf', BG_VF, '-pix_fmt', 'rgb24'], VW * VH * 3))
def at(t):
    ts = f'{min(t, M.VOZ_DUR - 0.05):.3f}'
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', ts, '-i', FGR, '-ss', ts, '-i', ALP, '-filter_complex', P_FC, '-frames:v', '1', '-pix_fmt', 'rgba', '-f', 'rawvideo', '-'], capture_output=True).stdout
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', ts, '-i', BGV, '-vf', BG_VF, '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return p[:PWd * PH * 4], b[:VW * VH * 3]

def person_layer(pb, t):
    p = Image.frombuffer('RGBA', (PWd, PH), pb)
    x, y, flip = P_XL, P_Y, False
    a0 = ease_out(min(1, t / 0.45)); y += int(lerp(160, 0, a0))                     # entra subindo
    if T_SW is not None and t >= T_SW:                                              # troca de canto: sai pela esquerda, entra espelhada pela direita
        u = t - T_SW
        if u < 0.25: x = int(lerp(P_XL, -PWd - 40, ease(u / 0.25)))
        else: flip = True; x = int(lerp(VW + 40, P_XR, ease_out(min(1, (u - 0.25) / 0.35))))
    if flip: p = ImageOps.mirror(p)
    sh = Image.new('RGBA', p.size, (20, 0, 14, 0)); sh.putalpha(p.split()[3].point(lambda v: int(v * 0.55))); sh = sh.filter(ImageFilter.GaussianBlur(18))
    return p, sh, x, y

def compose(t, pb, bb):
    im = bg_from(bb); im.alpha_composite(VIG); im.alpha_composite(CSH)
    a = ease_out(min(1, t / 0.4)); s = lerp(0.94, 1.0, a); fy = 5 * math.sin(t * 1.3)
    card = card_at(t).convert('RGBA'); card.putalpha(CMASK)
    if s != 1: card = card.resize((int(CW * s), int(CH * s)), Image.BICUBIC)
    im.alpha_composite(card, (int(CX0 + (CW - card.width) / 2), int(CY0 + (CH - card.height) / 2 + fy)))
    if s == 1: im.alpha_composite(COUT, (0, int(fy)))
    p, sh, x, y = person_layer(pb, t)
    im.alpha_composite(sh, (x + 14, y + 10)) if 0 <= x + 14 and x + 14 + sh.width <= VW else im.paste(sh, (x + 14, y + 10), sh)
    im.paste(p, (x, y), p)
    im.alpha_composite(S.TOP_INI if S.INI and t < S.INI['ate_s'] else S.TOP, (0, 0))
    cap = M.caption_at(t)
    if cap is not None: im.alpha_composite(cap, (0, CAP_Y - cap.height // 2))
    return im.convert('RGB')

def prep(times=None):
    for c in SC:
        if c.get('card') or c.get('grafico'): continue
        if times is None or any(c['t0'] - 0.2 <= t < c['t1'] + 0.2 for t in times): FRAMES[id(c)] = load_clip(c)

if __name__ == '__main__':
    V = M.V
    if '--quadros' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--quadros') + 1].split(',')]; prep(ts)
        full = [compose(t, *at(t)) for t in ts]; ims = [f.resize((360, 640), Image.LANCZOS) for f in full]
        cols = min(5, len(ims)); rows = math.ceil(len(ims) / cols)
        sheet = Image.new('RGB', (cols * 370 + 10, rows * 680 + 10), (40, 40, 40)); d = ImageDraw.Draw(sheet)
        for i, (im, t) in enumerate(zip(ims, ts)):
            x, y = 10 + (i % cols) * 370, 10 + (i // cols) * 680; sheet.paste(im, (x, y)); d.text((x + 6, y + 646), f't={t:.2f}s', fill=(255, 255, 255), font=M.font('Nunito-ExtraBold.ttf', 24))
        p = os.path.join(V, 'prancha_teste.png'); sheet.save(p); print(p)
        if os.environ.get('QDIR'):
            for f, t in zip(full, ts): f.save(os.path.join(os.environ['QDIR'], f'q_{t:.2f}.png'))
        sys.exit()
    ATE = float(sys.argv[sys.argv.index('--ate') + 1]) if '--ate' in sys.argv else None
    if ATE: M.T = ATE; M.CUTS = [c for c in M.CUTS if c < ATE]
    if T_SW is not None and T_SW < M.T: M.CUTS = sorted(set(M.CUTS))
    NF = int(round(M.T * FPS)); prep([f / FPS for f in range(NF)] if ATE else None)
    mudo = os.path.join(V, 'video_sem_audio.mp4'); rp, rb = readers()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', mudo], stdin=subprocess.PIPE)
    for f in range(NF): p.stdin.write(compose(f / FPS, rp.next(), rb.next()).tobytes())
    p.stdin.close(); p.wait(); rp.p.kill(); rb.p.kill()
    aud = M.mix(); final = os.path.join(V, f'previa_{int(ATE)}s_precio_rentable_{sys.argv[1]}.mp4' if ATE else f'criativo_precio_rentable_{sys.argv[1]}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-t', f'{M.T:.3f}', '-movflags', '+faststart', final], check=True)
    print('ok', final, f'{M.T:.2f}s', 'cortes:', [round(c, 2) for c in M.CUTS], 'card:', round(M.CARD_T0, 2))
