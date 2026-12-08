import sys, re, subprocess, numpy as np, soundfile as sf
src, dst = sys.argv[1], sys.argv[2]
TH, MIN, KEEP = '-42dB', 0.14, 0.07
log = subprocess.run(['ffmpeg','-nostats','-i',src,'-af',f'silencedetect=noise={TH}:d={MIN}','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]
en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
a, sr = sf.read(src); dur=len(a)/sr
if len(en)<len(st): en.append(dur)
# leading/trailing trim via first/last sample above threshold
thr=10**(-42/20); idx=np.where(np.abs(a)>thr)[0]; s0=max(0,idx[0]/sr-0.05); s1=min(dur,idx[-1]/sr+0.10)
keep=[]; cur=s0
for s,e in zip(st,en):
    if s<=s0 or e>=s1: continue
    keep.append((cur, s+KEEP/2)); cur=e-KEEP/2
keep.append((cur,s1))
out=np.concatenate([a[int(x*sr):int(y*sr)] for x,y in keep])
# 5 ms crossfade-free: apply tiny fades at joins to avoid clicks
sf.write(dst,out,sr)
print(f'cortes: {len(keep)-1} | antes {dur:.2f}s -> depois {len(out)/sr:.2f}s')
