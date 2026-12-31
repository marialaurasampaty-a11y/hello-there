"""Cenas com as gravações reais do gerador: tela do computador (gerador_computador.mov, 2050x1080) dentro de um notebook
e o celular filmado (gerador_whatsapp.mp4, 464x832) dentro de uma moldura de celular, no fundo azul claro.
Corta a barra do navegador (endereço e caminho de arquivo). Uso: python3 gerador_real.py [nome ...]
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from graficos import BG, VW, VH, ROOT
GR = os.path.join(ROOT, 'gravacoes'); TMP = os.path.join(GR, '_tmp'); os.makedirs(TMP, exist_ok=True)

SX, SY, SW, SH = 40, 660, 1000, 612          # tela do notebook
def moldura_note():
    bg = BG.copy()
    sh = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((SX - 20, SY + 4, SX + SW + 20, SY + SH + 90), 40, fill=(20, 30, 80, 110))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    fr = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); f = ImageDraw.Draw(fr)
    f.rounded_rectangle((SX - 18, SY - 18, SX + SW + 18, SY + SH + 18), 30, fill=(34, 34, 44, 255))
    f.ellipse((VW / 2 - 5, SY - 13, VW / 2 + 5, SY - 3), fill=(80, 80, 95, 255))
    f.rectangle((SX, SY, SX + SW - 1, SY + SH - 1), fill=(0, 0, 0, 0))
    f.rounded_rectangle((SX - 40, SY + SH + 18, SX + SW + 40, SY + SH + 50), 16, fill=(200, 205, 220, 255))
    f.rounded_rectangle((VW / 2 - 90, SY + SH + 18, VW / 2 + 90, SY + SH + 30), 6, fill=(165, 170, 190, 255))
    bg.convert('RGB').save(os.path.join(TMP, 'note_bg.png')); fr.save(os.path.join(TMP, 'note_fr.png'))

CW, CH = 600, 1076; CX, CY = (VW - CW) // 2, 470   # celular
def moldura_cel():
    bg = BG.copy(); sh = Image.new('RGBA', (VW, VH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((CX, CY + 24, CX + CW, CY + CH + 24), 60, fill=(20, 30, 80, 110))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); bg.convert('RGB').save(os.path.join(TMP, 'cel_bg.png'))
    m = Image.new('L', (VW, VH), 255); ImageDraw.Draw(m).rounded_rectangle((CX, CY, CX + CW, CY + CH), 60, fill=0)
    fr = BG.copy(); fr.putalpha(m); ImageDraw.Draw(fr).rounded_rectangle((CX, CY, CX + CW, CY + CH), 60, outline=(255, 255, 255, 255), width=8)
    fr.save(os.path.join(TMP, 'cel_fr.png'))

def render(nome, src, ss, tipo, dur=6.0, crop=None, zoom='min(1+0.0008*on,1.05)'):
    out = os.path.join(GR, f'g_{nome}.mp4'); s = os.path.join(GR, src)
    if tipo == 'note': W, H, X, Y, b, fr, eq = SW, SH, SX, SY, 'note_bg.png', 'note_fr.png', 'unsharp=3:3:0.4'
    else: W, H, X, Y, b, fr, eq = CW, CH, CX, CY, 'cel_bg.png', 'cel_fr.png', 'eq=brightness=0.03:contrast=1.08:saturation=1.15,unsharp=5:5:0.8'
    fc = (f"[1:v]fps=30,crop={crop},scale={W}:{H}:flags=lanczos,{eq},zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30[s];"
          f'[0:v][s]overlay={X}:{Y}[a];[a][2:v]overlay=0:0,format=yuv420p')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', os.path.join(TMP, b), '-ss', str(ss), '-i', s, '-loop', '1', '-i', os.path.join(TMP, fr),
                    '-filter_complex', fc, '-t', str(dur), '-r', '30', '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', out], check=True)
    print('ok', out)

PC = '1590:973:200:107'          # site do gerador, sem a barra do navegador
CENAS = [('pc_nome', 'gerador_computador.mov', 0.0, 'note', PC),          # digita "Maria"
         ('pc_tema', 'gerador_computador.mov', 4.0, 'note', PC),          # troca de tema, prévia muda
         ('pc_galeria', 'gerador_computador.mov', 8.0, 'note', PC),       # galeria de temas trocando
         ('pc_pdf', 'gerador_computador.mov', 28.3, 'note', PC),          # PDF da folha pronta
         ('cel_gerador', 'gerador_whatsapp.mp4', 0.0, 'cel', '464:832:0:0')]   # celular: escolhe tema da Helena
if __name__ == '__main__':
    moldura_note(); moldura_cel()
    for n, src, ss, tp, cr in CENAS:
        if len(sys.argv) == 1 or n in sys.argv[1:]: render(n, src, ss, tp, crop=cr)
