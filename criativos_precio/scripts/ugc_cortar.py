"""Aplica no vídeo da UGC os mesmos cortes de silêncio da narração (mantém a sincronia labial).
Uso: python3 ugc_cortar.py video/v2/narracao_original.wav gravacoes/ugc_original.mp4 gravacoes/ugc_cortado.mp4 [offset_s]
offset_s: quanto o áudio do vídeo está adiantado em relação ao wav (medido por correlação: 0.038)."""
import sys, re, subprocess, numpy as np, soundfile as sf
src, vin, vout = sys.argv[1:4]; off = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
TH, MIN, KEEP = '-42dB', 0.14, 0.07   # mesmos parâmetros de cut_silence.py
log = subprocess.run(['ffmpeg','-nostats','-i',src,'-af',f'silencedetect=noise={TH}:d={MIN}','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
a, sr = sf.read(src); dur=len(a)/sr
if len(en)<len(st): en.append(dur)
thr=10**(-42/20); idx=np.where(np.abs(a)>thr)[0]; s0=max(0,idx[0]/sr-0.05); s1=min(dur,idx[-1]/sr+0.10)
keep=[]; cur=s0
for s,e in zip(st,en):
    if s<=s0 or e>=s1: continue
    keep.append((cur, s+KEEP/2)); cur=e-KEEP/2
keep.append((cur,s1))
fc=[]
for i,(x,y) in enumerate(keep):
    x=max(0,x-off); y=y-off
    fc.append(f'[0:v]trim=start={x:.4f}:end={y:.4f},setpts=PTS-STARTPTS,fps=30[v{i}]')
fc.append(''.join(f'[v{i}]' for i in range(len(keep)))+f'concat=n={len(keep)}:v=1:a=0[out]')
subprocess.run(['ffmpeg','-v','error','-y','-i',vin,'-filter_complex',';'.join(fc),'-map','[out]','-an','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',vout],check=True)
print('segmentos', len(keep), 'duração esperada', round(sum(y-x for x,y in keep),3))
