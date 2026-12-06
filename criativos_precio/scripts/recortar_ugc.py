"""Recorta a pessoa do vídeo da UGC com RobustVideoMatting (ONNX, recorrente: bordas estáveis entre quadros).
Saída: <saida>_alpha.mp4 (máscara em tons de cinza) e <saida>_fgr.mp4 (cor do primeiro plano, sem o fundo vazando no cabelo).
Uso: python3 recortar_ugc.py gravacoes/ugc3_cortado.mp4 gravacoes/ugc3 /caminho/rvm_mobilenetv3_fp32.onnx"""
import sys, subprocess, numpy as np, onnxruntime as ort
src, out, model = sys.argv[1:4]
w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(','))
fps = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession(model, so, providers=['CPUExecutionProvider'])
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = lambda path, pf, s: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', pf, '-s', s, '-r', fps, '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'medium', '-pix_fmt', 'yuv420p' if pf == 'rgb24' else 'gray', path], stdin=subprocess.PIPE)
pa, pf_ = enc(out + '_alpha.mp4', 'gray', f'{w}x{h}'), enc(out + '_fgr.mp4', 'rgb24', f'{w}x{h}')
rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4; dr = np.array([0.4], np.float32); n = 0
while True:
    b = rd.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    x = np.frombuffer(b, np.uint8).reshape(h, w, 3).transpose(2, 0, 1)[None].astype(np.float32) / 255
    fgr, pha, *rec = sess.run(None, {'src': x, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': dr})
    pa.stdin.write((pha[0, 0] * 255).clip(0, 255).astype(np.uint8).tobytes())
    pf_.stdin.write((fgr[0].transpose(1, 2, 0) * 255).clip(0, 255).astype(np.uint8).tobytes()); n += 1
    if n % 300 == 0: print(n, flush=True)
for p in (pa, pf_): p.stdin.close(); p.wait()
print('quadros', n)
