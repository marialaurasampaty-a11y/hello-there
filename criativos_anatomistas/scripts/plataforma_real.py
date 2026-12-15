"""Cenas com as gravações reais da plataforma (gravacoes/plataforma_pc_*.mp4, filmadas na vertical, de um notebook e de um celular).
Recorta só a tela, clareia, e coloca dentro de uma moldura de notebook (ou de celular) no fundo lilás da marca.
Uso: python3 plataforma_real.py   -> gera gravacoes/g_pc_*.mp4 e g_cel_*.mp4 (7 s cada)
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from graficos import BG, VW, VH, ROOT
GR = os.path.join(ROOT, 'gravacoes'); TMP = os.path.join(GR, '_tmp'); os.makedirs(TMP, exist_ok=True)
EQ = 'eq=brightness=0.05:contrast=1.18:saturation=1.3:gamma=1.15,unsharp=5:5:0.9'

# notebook: tela 980 x 781 (recorte 464x370 da gravação), em x=50, y=560
SX, SY, SW, SH = 50, 560, 980, 782
def moldura_note():
    bg = BG.copy(); d = ImageDraw.Draw(bg)
    sh = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((SX - 26, SY - 26 + 24, SX + SW + 26, SY + SH + 70 + 24), 40, fill=(40, 10, 80, 120))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    fr = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); f = ImageDraw.Draw(fr)
    f.rounded_rectangle((SX - 22, SY - 22, SX + SW + 22, SY + SH + 22), 34, fill=(34, 30, 44, 255))
    f.ellipse((VW / 2 - 5, SY - 15, VW / 2 + 5, SY - 5), fill=(80, 80, 95, 255))
    f.rectangle((SX, SY, SX + SW - 1, SY + SH - 1), fill=(0, 0, 0, 0))
    f.rounded_rectangle((SX - 70, SY + SH + 22, SX + SW + 70, SY + SH + 58), 18, fill=(205, 200, 220, 255))
    f.rounded_rectangle((VW / 2 - 90, SY + SH + 22, VW / 2 + 90, SY + SH + 36), 7, fill=(170, 165, 190, 255))
    bg.convert('RGB').save(os.path.join(TMP, 'note_bg.png')); fr.save(os.path.join(TMP, 'note_fr.png'))

# celular: recorte 226x432 da gravação, altura 1000 na tela
CW, CH = 524, 1000; CX, CY = (VW - CW) // 2, 520
def moldura_cel():
    bg = BG.copy()
    sh = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX, CY + 24, CX + CW, CY + CH + 24), 60, fill=(40, 10, 80, 120))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); bg.convert('RGB').save(os.path.join(TMP, 'cel_bg.png'))
    fr = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); m = Image.new('L', (VW, VH), 255)
    ImageDraw.Draw(m).rounded_rectangle((CX, CY, CX + CW, CY + CH), 60, fill=0)
    fr = BG.copy(); fr.putalpha(m); ImageDraw.Draw(fr).rounded_rectangle((CX, CY, CX + CW, CY + CH), 60, outline=(255, 255, 255, 255), width=8)
    fr.save(os.path.join(TMP, 'cel_fr.png'))

def render(nome, src, ss, tipo='note', dur=7.0):
    out = os.path.join(GR, f'g_{nome}.mp4'); s = os.path.join(GR, src)
    if tipo == 'note':
        crop, W, H, X, Y, b, fr = f"464:370:0:{166 if src.endswith('_2.mp4') else 146}", SW, SH, SX, SY, 'note_bg.png', 'note_fr.png'
    else:
        crop, W, H, X, Y, b, fr = '226:432:150:212', CW, CH, CX, CY, 'cel_bg.png', 'cel_fr.png'
    fc = (f'[1:v]fps=30,crop={crop},scale={W}:{H}:flags=lanczos,{EQ},zoompan=z=\'min(1+0.0009*on,1.06)\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d=1:s={W}x{H}:fps=30[s];'
          f'[0:v][s]overlay={X}:{Y}[a];[a][2:v]overlay=0:0,format=yuv420p')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', os.path.join(TMP, b), '-ss', str(ss), '-i', s, '-loop', '1', '-i', os.path.join(TMP, fr),
                    '-filter_complex', fc, '-t', str(dur), '-r', '30', '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', out], check=True)
    print('ok', out)

CENAS = [('pc_inicio', 'plataforma_pc_2.mp4', 0.0, 'note'),        # "Pequenos Anatomistas — Área de atividades"
         ('pc_atividades', 'plataforma_pc_1.mp4', 0.8, 'note'),    # lista de módulos rolando
         ('pc_pulmoes', 'plataforma_pc_1.mp4', 6.8, 'note'),       # atividade "Pulmões, estômago e fígado"
         ('pc_desenhar', 'plataforma_pc_2.mp4', 6.0, 'note'),      # "Vamos desenhar: Cérebro" com botão Baixar para imprimir
         ('cel_progresso', 'plataforma_pc_1.mp4', 13.6, 'cel')]    # celular: "Seu progresso 0 de 45", Começar
if __name__ == '__main__':
    moldura_note(); moldura_cel()
    for n, src, ss, tp in CENAS:
        if len(sys.argv) == 1 or n in sys.argv[1:]: render(n, src, ss, tp)
