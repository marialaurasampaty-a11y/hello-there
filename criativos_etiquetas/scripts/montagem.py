"""Monta o criativo final 1080x1920 (tela cheia) + mixagem de áudio.
Uso:
  python3 montagem.py v1 --quadros 0.5,2.5,3.6,5.0,6.2,6.9,8.0,9.8,11.8   -> prancha de teste (não renderiza vídeo)
  python3 montagem.py v1 --ate 15                                           -> prévia dos primeiros 15 s
  python3 montagem.py v1                                                    -> vídeo final
"""
import os, sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from util import light_bg, ease, ease_out, lerp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, 'video', sys.argv[1]); FT = os.path.join(ROOT, 'fontes'); MK = os.path.join(ROOT, 'mockups')
VW, VH, FPS = 1080, 1920, 30
CFG = json.load(open(os.path.join(V, 'cenas.json'))); WORDS = json.load(open(os.path.join(V, 'palavras.json')))
VOZ_DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(V, 'narracao_cortada.wav')], capture_output=True, text=True).stdout)
T = VOZ_DUR + CFG['cauda_s']; NF = int(round(T * FPS))
PURPLE = tuple(CFG.get('cor_caixa', (128, 24, 98))); YELLOW = (255, 214, 0); WHITE = (255, 255, 255); GREEN = (40, 185, 100); RED = (232, 46, 60)
font = lambda n, s: ImageFont.truetype(os.path.join(FT, n), s)

# ---------------- cenas
for c in CFG['cenas']:
    assert WORDS[c['palavra_idx']]['palavra'] == c['palavra'], (c, WORDS[c['palavra_idx']])
    c['t0'] = 0.0 if c['palavra_idx'] == 0 else WORDS[c['palavra_idx']]['ini']
for c in CFG['cenas']:
    if c.get('ugc'): c['ss'] = c['t0']   # vídeo da UGC já cortado igual à narração: mesmo tempo = sincronia labial
for a, b in zip(CFG['cenas'], CFG['cenas'][1:]): a['t1'] = b['t0']
CFG['cenas'][-1]['t1'] = T
CARD_T0 = next(c['t0'] for c in CFG['cenas'] if c.get('card'))
CUTS = [c['t0'] for c in CFG['cenas'][1:]]

def load_frames(c):
    path = os.path.join(ROOT, c['arquivo']); n = int(math.ceil((c['t1'] - c['t0']) * FPS)) + 2
    z, cy, cx = c.get('zoom', 1.0), c.get('cy', 0.5), c.get('cx', 0.5)   # zoom/recorte vertical por cena (esconder legenda/rosto do clipe)
    vf = f'scale={int(VW * z)}:{int(VH * z)}:force_original_aspect_ratio=increase,crop={VW}:{VH}:(iw-{VW})*{cx}:(ih-{VH})*{cy},fps={FPS}'
    d = int(c.get('desce', 0))   # desce o quadro d px (rosto abaixo da frase do topo); o topo é completado com a faixa de cima desfocada
    if d: vf += f',split[a][b];[b]crop={VW}:160:0:0,scale={VW}:{d},gblur=sigma=18[t];[a]pad={VW}:{VH + d}:0:{d}[p];[p][t]overlay=0:0,crop={VW}:{VH}:0:0'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(c['ss']), '-i', path, '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = [Image.frombuffer('RGB', (VW, VH), raw[i:i + VW * VH * 3]) for i in range(0, len(raw) - VW * VH * 3 + 1, VW * VH * 3)]
    assert fr, path; return fr

# ---------------- frase fixa do topo
def top_box(linhas=None):
    l1, l2 = linhas or CFG['frase_topo']; f = font('Fredoka-Bold.ttf', 74)
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1))); w = max(d0.textlength(l1, f), d0.textlength(l2, f))
    while w > 900: f = font('Fredoka-Bold.ttf', f.size - 2); w = max(d0.textlength(l1, f), d0.textlength(l2, f))
    bw, bh = int(w + 90), 214; cy = 380
    im = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); x0, y0 = (VW - bw) // 2, cy - bh // 2
    sh = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x0 + bw, y0 + bh + 10), 38, fill=(0, 0, 0, 95))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 38, fill=PURPLE)
    d.text((VW / 2, cy - 46), l1, font=f, fill=WHITE, anchor='mm'); d.text((VW / 2, cy + 48), l2, font=f, fill=YELLOW, anchor='mm')
    return im
TOP = top_box()
# frase de abertura opcional na caixa do topo (ex.: gancho nos primeiros segundos), depois volta à frase fixa
INI = CFG.get('frase_inicio'); TOP_INI = top_box(INI['linhas']) if INI else None

# ---------------- legenda (blocos de até 3 palavras, quebra na pontuação)
def blocks():
    phrases, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(i)
        if w['palavra'][-1] in ',.:;!?': phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    out = []
    for ph in phrases:
        n = len(ph); k = math.ceil(n / 3); sizes = [n // k + (1 if j < n % k else 0) for j in range(k)]; p = 0
        for s in sizes: out.append(ph[p:p + s]); p += s
    return out
BLOCKS = blocks()
clean = lambda s: s.strip(',.:;!?¿¡').upper()
_cap_cache = {}
def caption(bi, active):
    key = (bi, active)
    if key in _cap_cache: return _cap_cache[key]
    ws = [clean(WORDS[i]['palavra']) for i in BLOCKS[bi]]; size = 98
    f = font('Fredoka-Bold.ttf', size); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    while d0.textlength(' '.join(ws), f) > 960: size -= 4; f = font('Fredoka-Bold.ttf', size)
    sp = d0.textlength(' ', f); tot = d0.textlength(' '.join(ws), f)
    H_ = 220; im = Image.new('RGBA', (VW, H_), (0, 0, 0, 0)); sh = Image.new('RGBA', (VW, H_), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh); x = (VW - tot) / 2
    for i, w in zip(BLOCKS[bi], ws):
        ds.text((x, H_ / 2 + 8), w, font=f, fill=(0, 0, 0, 170), anchor='lm', stroke_width=10, stroke_fill=(0, 0, 0, 170))
        d.text((x, H_ / 2), w, font=f, fill=YELLOW if i == active else WHITE, anchor='lm', stroke_width=10, stroke_fill=(0, 0, 0))
        x += d0.textlength(w, f) + sp
    out = sh.filter(ImageFilter.GaussianBlur(6)); out.alpha_composite(im); _cap_cache[key] = out; return out

def caption_at(t):
    for bi, b in enumerate(BLOCKS):
        s = WORDS[b[0]]['ini']; e = WORDS[BLOCKS[bi + 1][0]]['ini'] if bi + 1 < len(BLOCKS) else T
        if s - 0.02 <= t < e:
            act = None
            for j, i in enumerate(b):
                ne = WORDS[b[j + 1]]['ini'] if j + 1 < len(b) else (WORDS[i]['fim'] + 0.25)
                if WORDS[i]['ini'] - 0.02 <= t < ne: act = i
            return caption(bi, act)
    return None

# ---------------- card final
CARD_BG = light_bg(5)
HERO = Image.open(os.path.join(MK, CFG.get('hero', 'mockup_hero.png'))).convert('RGBA')
def seal(r=165):
    S = 2; n = r * 2 * S + 40 * S; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2; R = r * S
    for k in range(28):
        a = math.radians(k * 360 / 28); x, y = c + (R - 4 * S) * math.cos(a), c + (R - 4 * S) * math.sin(a); rr = 26 * S
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=RED)
    d.ellipse((c - R, c - R, c + R, c + R), fill=RED); d.ellipse((c - R + 14 * S, c - R + 14 * S, c + R - 14 * S, c + R - 14 * S), outline=WHITE, width=5 * S)
    d.text((c, c - 82 * S), CFG['selo_linha1'], font=font('Fredoka-Bold.ttf', 44 * S), fill=WHITE, anchor='mm')
    fp = font('Fredoka-Bold.ttf', 96 * S)
    while d.textlength(CFG['preco'], fp) > 2 * R * 0.80: fp = font('Fredoka-Bold.ttf', fp.size - 4 * S)
    d.text((c, c + 4 * S), CFG['preco'], font=fp, fill=YELLOW, anchor='mm', stroke_width=3 * S, stroke_fill=(120, 10, 20))
    d.text((c, c + 84 * S), CFG['selo_linha3'], font=font('Nunito-Black.ttf', 25 * S), fill=WHITE, anchor='mm')
    return im.resize((n // S, n // S), Image.LANCZOS)
SEAL = seal()
def button():
    w, h = 880, 150; im = Image.new('RGBA', (w + 40, h + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 34, 20 + w, 34 + h), 75, fill=(0, 0, 0, 90)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((20, 26, 20 + w, 26 + h), 75, fill=(24, 130, 70)); d.rounded_rectangle((20, 14, 20 + w, 14 + h), 75, fill=GREEN)
    f = font('Fredoka-Bold.ttf', 66)
    while d.textlength(CFG['botao'], f) > w - 190: f = font('Fredoka-Bold.ttf', f.size - 2)
    tw = d.textlength(CFG['botao'], f); x0 = 20 + (w - tw - 70) / 2
    d.text((x0, 14 + h / 2), CFG['botao'], font=f, fill=WHITE, anchor='lm')
    ax = x0 + tw + 30; ay = 14 + h / 2; d.polygon([(ax, ay - 26), (ax + 40, ay), (ax, ay + 26)], fill=WHITE)
    return im
BTN = button()
def back(x, s=1.70158): x = min(1, max(0, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1

def card(t):
    u = t - CARD_T0; im = CARD_BG.copy()
    # mockup entra com leve salto
    sc = lerp(0.72, 1.0, back(u / 0.5)); w = int(1000 * sc); h = int(HERO.height * w / HERO.width)
    hh = HERO.resize((w, h), Image.LANCZOS)
    if u < 0.12: hh.putalpha(hh.split()[3].point(lambda v: int(v * u / 0.12)))
    cx, cy = VW / 2, 925 + 6 * math.sin(u * 2.4); im.alpha_composite(hh, (int(cx - w / 2), int(cy - h / 2)))
    # selo do preço com leve giro, sobre o canto superior direito do mockup
    us = u - 0.30
    if us > 0:
        s = back(us / 0.45); ang = lerp(-160, -8, ease_out(us / 0.45)); sz = max(2, int(SEAL.width * s))
        ss = SEAL.resize((sz, sz), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(ss, (int(cx + 340 - ss.width / 2), int(cy - 300 - ss.height / 2)))
    # botão pulsando
    ub = u - 0.55
    if ub > 0:
        s = back(ub / 0.35) * (1 + 0.045 * math.sin(2 * math.pi * 1.7 * ub))
        bb = BTN.resize((max(2, int(BTN.width * s)), max(2, int(BTN.height * s))), Image.LANCZOS)
        im.alpha_composite(bb, (int(VW / 2 - bb.width / 2), int(1590 - bb.height / 2)))
    return im
SEAL_T = CARD_T0 + 0.30

# ---------------- quadro
FRAMES = {}
def frame(t):
    if t >= CARD_T0:
        im = card(t); cap_y = 1360
    else:
        c = next(c for c in CFG['cenas'] if c['t0'] <= t < c['t1'])
        fr = FRAMES[id(c)]; base = fr[min(len(fr) - 1, int(round((t - c['t0']) * FPS)))]
        z = 1 + 0.06 * t / T
        if c['t0'] > 0: z *= 1 + 0.08 * max(0, 1 - (t - c['t0']) / 0.18)
        cw, ch = VW / z, VH / z
        im = base.crop((int((VW - cw) / 2), int((VH - ch) / 2), int((VW + cw) / 2), int((VH + ch) / 2))).resize((VW, VH), Image.BICUBIC).convert('RGBA')
        cap_y = CFG.get('legenda_y', 1290)
    im.alpha_composite(TOP_INI if INI and t < INI['ate_s'] else TOP)
    cap = caption_at(t)
    if cap is not None: im.alpha_composite(cap, (0, cap_y - cap.height // 2))
    return im.convert('RGB')

def prep(times=None):
    for c in CFG['cenas']:
        if c.get('card'): continue
        if times is None or any(c['t0'] <= t < c['t1'] for t in times): FRAMES[id(c)] = load_frames(c)

# ---------------- áudio
def lufs(path):
    out = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = out[out.rfind('Summary:'):]
    I = float(s.split('I:')[1].split('LUFS')[0]); tp = float(s.split('Peak:')[1].split('dBFS')[0]); return I, tp

def norm(src, dst, I=-16, TP=-1.5):
    m = subprocess.run(['ffmpeg', '-nostats', '-i', src, '-af', f'loudnorm=I={I}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(m[m.rfind('{'):m.rfind('}') + 1])
    af = (f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-ar', '48000', dst], check=True)

def mix():
    voz = os.path.join(V, 'voz_norm.wav'); norm(os.path.join(V, 'narracao_cortada.wav'), voz)
    I_m, _ = lufs(os.path.join(V, 'musica.wav')); g_m = (-16 - 18) - I_m          # música ~18 dB abaixo da voz
    sfx = [(t, 'whoosh.wav', -15) for t in CUTS] + ([(SEAL_T - 0.02, 'chaching.wav', -9)] if SEAL_T < T and not CFG.get('sem_chaching') else [])
    inputs = ['-i', voz, '-i', os.path.join(V, 'musica.wav')]
    for _, f, _ in sfx: inputs += ['-i', os.path.join(V, f)]
    fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={T:.3f},asplit=2[v][sc]",
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{T:.3f},volume={g_m:.2f}dB,afade=t=in:d=0.6,afade=t=out:st={T - 1.2:.3f}:d=1.2[m]",
          "[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=350:makeup=1[md]"]
    lab = ['[v]', '[md]']
    for k, (t, f, db) in enumerate(sfx):
        fc.append(f"[{k + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={int(max(0, t - 0.12) * 1000)}|{int(max(0, t - 0.12) * 1000)}[s{k}]")
        lab.append(f'[s{k}]')
    fc.append(''.join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=first,atrim=0:{T:.3f}[out]")
    pre = os.path.join(V, 'mix_pre.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', pre], check=True)
    fin = os.path.join(V, 'mix_final.wav'); norm(pre, fin); return fin

if __name__ == '__main__':
    if '--quadros' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--quadros') + 1].split(',')]; prep(ts)
        ims = [frame(t).resize((360, 640), Image.LANCZOS) for t in ts]
        cols = min(5, len(ims)); rows = math.ceil(len(ims) / cols)
        sheet = Image.new('RGB', (cols * 370 + 10, rows * 680 + 10), (40, 40, 40)); d = ImageDraw.Draw(sheet)
        for i, (im, t) in enumerate(zip(ims, ts)):
            x, y = 10 + (i % cols) * 370, 10 + (i // cols) * 680; sheet.paste(im, (x, y)); d.text((x + 6, y + 646), f't={t:.2f}s', fill=(255, 255, 255), font=font('Nunito-ExtraBold.ttf', 24))
        p = os.path.join(V, 'prancha_teste.png'); sheet.save(p); print(p)
        for t in ts: frame(t).save(os.path.join(os.environ.get('QDIR', '/tmp'), f'q_{t:.2f}.png'))
        sys.exit()
    ATE = float(sys.argv[sys.argv.index('--ate') + 1]) if '--ate' in sys.argv else None
    if ATE: T = ATE; NF = int(round(T * FPS)); CUTS = [c for c in CUTS if c < T]
    prep([f / FPS for f in range(NF)] if ATE else None)
    mudo = os.path.join(V, 'video_sem_audio.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', mudo], stdin=subprocess.PIPE)
    for f in range(NF): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    aud = mix(); final = os.path.join(V, f'previa_{int(ATE)}s_etiquetas_{sys.argv[1]}.mp4' if ATE else f'criativo_etiquetas_{sys.argv[1]}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-t', f'{T:.3f}', '-movflags', '+faststart', final], check=True)
    print('ok', final, f'{T:.2f}s', 'cortes:', [round(c, 2) for c in CUTS], 'card:', round(CARD_T0, 2))
