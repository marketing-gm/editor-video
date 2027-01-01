#!/usr/bin/env python3
"""Videos de apoio (b-roll) de banco gratuito, na mesma cor do video principal.
  broll.py baixar 4933712 broll/                     baixa do Pexels pelo numero que aparece no endereco da pagina
  broll.py ver broll/4933712.mp4                     folha com 12 quadros e os tempos, para escolher o trecho
  broll.py tratar broll/4933712.mp4 broll/montanha.mp4 --inicio 3.5 --dur 3.4 [--vel 1.2] [--foco 0.7,0.5]
          [--formato 4:5] [--sat 0.85] [--gama 1.1] [--brilho 0] [--temp 6500] [--pe 0.4]
--temp abaixo de 6500 esquenta, acima esfria (ceu branco fica rosa se esquentar demais). --pe escurece embaixo, para o texto branco ler.
Anote a pagina de cada video usado. So use material com licenca livre para uso comercial."""
import argparse, json, os, subprocess, sys, urllib.request
import neutro
def info(v):
    o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", v])); s = o["streams"][0]
    w, h = s["width"], s["height"]; r = next((d["rotation"] for d in s.get("side_data_list", []) if "rotation" in d), 0)
    return (h, w, float(o["format"]["duration"])) if abs(int(r)) in (90, 270) else (w, h, float(o["format"]["duration"]))
def baixar(n, pasta):
    os.makedirs(pasta, exist_ok=True); d = os.path.join(pasta, f"{n}.mp4")
    if os.path.exists(d): print("ja existe:", d); return
    q = urllib.request.Request(f"https://www.pexels.com/download/video/{n}/", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(q, timeout=120) as r, open(d + ".parcial", "wb") as f:
        while b := r.read(1 << 20): f.write(b)
    try: w, h, t = info(d + ".parcial")
    except Exception: os.remove(d + ".parcial"); sys.exit(f"o que veio de {n} nao e um video; confira o numero")
    os.replace(d + ".parcial", d); print(f"{d}  {w}x{h}  {t:.1f}s  fonte: https://www.pexels.com/video/{n}/")
def ver(v):
    w, h, t = info(v); d = os.path.splitext(v)[0] + "-folha.jpg"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"fps={12 / t:.5f},scale=300:-2,tile=6x2", "-frames:v", "1", d]); print(d, "| um quadro a cada", f"{t / 12:.2f} s, da esquerda para a direita")
def tratar(o):
    w, h, t = info(o.video); a, b = map(float, o.formato.split(":")); fx, fy = map(float, o.foco.split(","))
    if o.inicio + o.dur * o.vel > t + .05: sys.exit(f"o trecho passa do fim: o video tem {t:.1f}s e voce pediu ate {o.inicio + o.dur * o.vel:.1f}s")
    cw = min(w, h * a / b); ch = cw * b / a; cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2; x, y = int(min(max(fx * w - cw / 2, 0), w - cw)), int(min(max(fy * h - ch / 2, 0), h - ch)); W = 1080 if a <= b else 1920; H = round(W * b / a / 2) * 2
    f = [f"crop={cw}:{ch}:{x}:{y}", f"setpts=(PTS-STARTPTS)/{o.vel}", "fps=30", f"scale={W}:{H}:flags=lanczos", "setsar=1"]
    if o.temp != 6500: f.append(f"colortemperature={o.temp}")
    f += [f"eq=saturation={o.sat}:gamma={o.gama}:brightness={o.brilho}", neutro.filtro(neutro.caminho())]
    if o.pe: f += ["format=gbrp", "geq=" + ":".join(f"{c}='{c}(X,Y)*(1-{o.pe}*clip((Y/H-.5)/.3,0,1))'" for c in "rgb")]
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-ss", str(o.inicio), "-t", f"{o.dur * o.vel + .3:.3f}", "-i", o.video, "-an", "-vf", ",".join(f + ["format=yuv420p"]), "-t", str(o.dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", o.saida]); print(o.saida)
if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="c", required=True)
    q = s.add_parser("baixar"); q.add_argument("numero", type=int); q.add_argument("pasta"); q = s.add_parser("ver"); q.add_argument("video"); q = s.add_parser("tratar"); q.add_argument("video"); q.add_argument("saida")
    q.add_argument("--inicio", type=float, default=0); q.add_argument("--dur", type=float, default=3); q.add_argument("--vel", type=float, default=1); q.add_argument("--foco", default="0.5,0.5"); q.add_argument("--formato", default="4:5")
    for n, v in (("sat", .85), ("gama", 1.), ("brilho", 0.), ("pe", 0.)): q.add_argument("--" + n, type=float, default=v)
    q.add_argument("--temp", type=int, default=6500); o = p.parse_args()
    baixar(o.numero, o.pasta) if o.c == "baixar" else ver(o.video) if o.c == "ver" else tratar(o)
