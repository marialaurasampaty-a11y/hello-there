import sys, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro('/tmp/claude-0/tts/kokoro-q8.onnx', '/tmp/claude-0/tts/voices.npz')
text = open(sys.argv[1]).read().strip()
voice, speed, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
s, sr = k.create(text, voice=voice, speed=speed, lang='en-us')
sf.write(out, s, sr); print(out, len(s)/sr, sr)
