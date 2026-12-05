import sys, json
from faster_whisper import WhisperModel
m = WhisperModel('/tmp/claude-0/wsp/small', device='cpu', compute_type='int8', cpu_threads=4)
import subprocess, numpy as np
raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
audio=np.frombuffer(raw,np.float32)
segs, info = m.transcribe(audio, word_timestamps=True, beam_size=5, vad_filter=False)
print('idioma:', info.language, round(info.language_probability, 2))
words = []
for s in segs:
    print(f'[{s.start:6.2f}-{s.end:6.2f}] {s.text}')
    for w in s.words: words.append({'palavra': w.word.strip(), 'ini': round(w.start, 3), 'fim': round(w.end, 3)})
json.dump(words, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
