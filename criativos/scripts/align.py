import sys, json, re, subprocess
from pocketsphinx import Decoder
wav, txt, out = sys.argv[1:4]
text = open(txt).read().strip()
disp = text.split()                                   # words as shown (with punctuation)
norm = [re.sub(r"[^a-z']", '', w.lower()) for w in disp]
raw = subprocess.run(['ffmpeg','-v','error','-i',wav,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
d = Decoder(samprate=16000, bestpath=False)
d.set_align_text(' '.join(norm))
d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
segs = [s for s in d.seg() if s.word not in ('<s>','</s>','<sil>','[NOISE]')]
segs = [s for s in segs if re.sub(r'\(\d+\)','',s.word) != '']
assert len(segs) == len(disp), (len(segs), len(disp), [s.word for s in segs])
res = []
for w, s in zip(disp, segs):
    assert re.sub(r'\(\d+\)','',s.word) == re.sub(r"[^a-z']", '', w.lower()), (w, s.word)
    res.append({'palavra': w, 'ini': round(s.start_frame/100, 3), 'fim': round((s.end_frame+1)/100, 3)})
json.dump(res, open(out,'w'), indent=1, ensure_ascii=False)
for r in res: print(f"{r['ini']:6.2f}-{r['fim']:6.2f} {r['palavra']}")
