#!/usr/bin/env python3
"""Desfoca o fundo atras da pessoa, em tres niveis. Rode depois do cortar.py, sobre o base.mp4. O som nao muda.
  fundo.py base.mp4 base-fundo.mp4 --nivel leve            leve = sutil; medio = padrao para fundo desfocado; forte = fundo sumindo
  fundo.py ... --cadeira                                   cadeira escura contra fundo claro: fica nitida junto com a pessoa
  fundo.py base.mp4 base-fundo.mp4 --nivel forte --quadros 2,8,15      so imagens de conferencia (fundo_002.0.png)
  fundo.py ... --parte 1/4   e no fim   --juntar 4          para video longo, em comandos curtos
Depois aponte o plano.json para o arquivo novo ("base" ou "video", conforme o plano). Imagem normal: nao rode este script."""
import os, sys, json, subprocess, argparse
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = AQUI if os.path.isdir(os.path.join(AQUI, "fontes")) else os.path.dirname(AQUI); NIVEL = {"leve": .0060, "medio": .0115, "forte": .0240}
def info(v):
    s = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets", "-of", "json", v]))["streams"][0]
    a, b = map(int, s["r_frame_rate"].split("/")); return s["width"], s["height"], a / b, s["r_frame_rate"], int(s["nb_read_packets"])
class Pessoa:
    """mascara de quem aparece, estavel de um quadro para o outro"""
    def __init__(s, W, H):
        import onnxruntime as ort
        m = os.path.join(RAIZ, "modelo", "rvm.onnx")
        if not os.path.exists(m): sys.exit(f"falta o modelo {m}")
        o = ort.SessionOptions(); o.intra_op_num_threads = max(1, os.cpu_count() or 2); o.log_severity_level = 3; s.s = ort.InferenceSession(m, o, providers=["CPUExecutionProvider"])
        e = 720 / min(W, H); s.t = (round(W * e / 2) * 2, round(H * e / 2) * 2); s.r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; s.d = np.array([.4], np.float32); s.wh = (W, H)
    def __call__(s, f):
        x = cv2.cvtColor(cv2.resize(f, s.t, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).transpose(2, 0, 1)[None].astype(np.float32) / 255
        _, a, *s.r = s.s.run(None, {"src": x, "r1i": s.r[0], "r2i": s.r[1], "r3i": s.r[2], "r4i": s.r[3], "downsample_ratio": s.d}); return cv2.resize(a[0, 0], s.wh)
def cadeira(f, a):
    """soma a cadeira a mascara: o recorte da pessoa pega so parte dela e o desfoque falha no contorno. So serve para cadeira escura e fundo claro"""
    H, W = f.shape[:2]; t = (W // 2, H // 2); topo = int(t[1] * .36); g = cv2.GaussianBlur(cv2.resize(f, t, interpolation=cv2.INTER_AREA), (0, 0), 1.2).astype(np.int16); p = cv2.resize(a, t)
    l = g.max(2); verde = g[..., 1] - np.maximum(g[..., 0], g[..., 2]); rb = g[..., 2] - g[..., 0]; m = ((l < 90) | ((l < 160) & (rb < 20)) | ((verde > 7) & (l < 200))).astype(np.uint8); m[:topo] = 0; m = np.maximum(m, (p > .5).astype(np.uint8))
    elip = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, elip(15)); n, r, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return a
    m = (r == 1 + np.argmax(st[1:, 4])).astype(np.uint8); q = np.pad(m, 1); q[-1] = 1; z = np.zeros((q.shape[0] + 2, q.shape[1] + 2), np.uint8); cv2.floodFill(q, z, (0, 0), 1); m = cv2.morphologyEx(m | (1 - q[1:-1, 1:-1]), cv2.MORPH_OPEN, elip(7))
    b = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.3); b[:topo] = 0; return np.maximum(a, cv2.resize(b, (W, H)))
def desfocar(f, a, nivel):
    H, W = f.shape[:2]; q = 2 if nivel == "leve" else 4; sg = NIVEL[nivel] * min(W, H) / q; t = (W // q, H // q)
    p = cv2.resize(f, t, interpolation=cv2.INTER_AREA).astype(np.float32); k = 1 - np.clip(cv2.dilate(cv2.resize(a, t, interpolation=cv2.INTER_AREA), np.ones((5, 5))) * 1.3, 0, 1)
    # so o fundo entra no desfoque: a pessoa nao deixa sombra em volta dela
    n = cv2.GaussianBlur(p * k[..., None], (0, 0), sg); d = cv2.GaussianBlur(k, (0, 0), sg)[..., None]; g = cv2.GaussianBlur(p, (0, 0), sg); c = np.clip(d * 12, 0, 1)
    b = cv2.resize(n / np.maximum(d, 1e-3) * c + g * (1 - c), (W, H), interpolation=cv2.INTER_LINEAR); a = a[..., None]; return np.clip(f * a + b * (1 - a), 0, 255).astype(np.uint8)
def ler(v, W, H, ini, n, fps):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(ini / fps - .001, 0):.5f}", "-i", v, "-an", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()
def main():
    p = argparse.ArgumentParser(); p.add_argument("video"); p.add_argument("saida"); p.add_argument("--nivel", choices=list(NIVEL), required=True); p.add_argument("--quadros"); p.add_argument("--parte"); p.add_argument("--juntar", type=int); p.add_argument("--cadeira", action="store_true"); o = p.parse_args()
    W, H, fps, fr, N = info(o.video); pasta = os.path.dirname(os.path.abspath(o.saida)); nome = lambda k, n: f"{os.path.abspath(o.saida)[:-4]}.p{k:02d}de{n:02d}.mp4"
    if o.quadros:
        for t in map(float, o.quadros.split(",")):
            P = Pessoa(W, H); i = min(int(t * fps), N - 1); v = max(0, i - 8)      # alguns quadros antes, para a mascara assentar
            for f in ler(o.video, W, H, v, i - v + 1, fps): a = P(f)
            if o.cadeira: a = cadeira(f, a)
            cv2.imwrite(os.path.join(pasta, f"fundo_{t:05.1f}.png"), desfocar(f, a, o.nivel))
        return
    k, n = map(int, o.parte.split("/")) if o.parte else (1, 1)
    if not o.juntar:
        A, B = N * (k - 1) // n, N * k // n; v = max(0, A - 8); P = Pessoa(W, H)
        e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", fr, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-g", "30", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", nome(k, n)], stdin=subprocess.PIPE)
        for i, f in enumerate(ler(o.video, W, H, v, B - v, fps)):
            a = P(f)
            if o.cadeira: c = cadeira(f, a); ant = c if i == 0 else .5 * ant + .5 * c; a = np.maximum(a, ant)
            if v + i >= A: e.stdin.write(desfocar(f, a, o.nivel).tobytes())
        e.stdin.close()
        if e.wait(): sys.exit("falhou ao gravar")
        if o.parte: print("ok", o.parte); return
    n = o.juntar or 1; l = os.path.join(pasta, "fundo-lista.txt")
    with open(l, "w", encoding="utf-8") as f: f.writelines(f"file '{nome(k, n)}'\n" for k in range(1, n + 1))
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", l, "-i", o.video, "-map", "0:v", "-map", "1:a?", "-c", "copy", "-movflags", "+faststart", o.saida]); print("pronto:", o.saida)
if __name__ == "__main__": main()
