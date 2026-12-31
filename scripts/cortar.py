#!/usr/bin/env python3
"""cortar.py propor palavras.json cortes.json
   cortar.py aplicar bruto.mp4 cortes.json base.mp4 palavras-base.json [--vel 1.1] [--vertical]
cortes.json: {"manter": [[ini, fim], ...]} em segundos do bruto."""
import argparse
import tempfile
from pathlib import Path

from comum import gravar, ler, livre, rodar, sondar

HESITACOES = {"ééé", "éé", "hum", "hmm", "ahn", "ãã", "ã", "éh", "hã"}
PAUSA = 0.45   # silêncio maior que isto vira corte
ANTES, DEPOIS = 0.08, 0.15


def propor(a):
    palavras = ler(a.entrada)["palavras"]
    manter, motivos, ant = [], [], None
    for p in palavras:
        if p["p"].lower().strip(".,!?…") in HESITACOES:
            motivos.append({"t": p["i"], "trecho": p["p"], "motivo": "hesitação"})
            ant = None
            continue
        ini, fim = max(0, p["i"] - ANTES), p["f"] + DEPOIS
        if ant is not None and p["i"] - ant < PAUSA:
            manter[-1][1] = fim
        else:
            if manter:
                ini = max(ini, manter[-1][1])
                motivos.append({"t": round(manter[-1][1], 2), "trecho": f"{ini - manter[-1][1]:.1f}s", "motivo": "pausa"})
            manter.append([ini, fim])
        ant = p["f"]
    manter = [[round(i, 3), round(f, 3)] for i, f in manter]
    gravar(a.saida, {"manter": manter, "motivos": motivos})
    total = sum(f - i for i, f in manter)
    for m in motivos:
        print(f"{m['t']:8.2f}  {m['motivo']:10}  {m['trecho']}")
    print(f"Duração final: {total:.1f}s ({total / 1.1:.1f}s em 1.1x)")


def aplicar(a):
    manter = ler(a.cortes)["manter"]
    info = sondar(a.video)
    if not info["audio"]:
        raise SystemExit("O vídeo não tem áudio.")
    vf = f"setpts=(PTS-STARTPTS)/{a.vel}"
    if a.vertical:
        vf += ",scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    fps = round(info["fps"], 3)
    with tempfile.TemporaryDirectory() as tmp:
        lista = Path(tmp) / "lista.txt"
        partes = []
        for n, (ini, fim) in enumerate(manter):
            parte = Path(tmp) / f"{n:04d}.mkv"
            dur = (fim - ini) / a.vel
            rodar(["ffmpeg", "-y", "-ss", ini, "-t", fim - ini, "-i", a.video,
                   "-vf", f"{vf},fps={fps}",
                   "-af", f"asetpts=PTS-STARTPTS,atempo={a.vel},afade=t=in:d=0.02,"
                          f"afade=t=out:st={max(0, dur - 0.02):.3f}:d=0.02",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                   "-c:a", "pcm_s16le", "-ar", "48000", parte])
            partes.append(parte)
        lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
        saida = livre(a.saida)
        rodar(["ffmpeg", "-f", "concat", "-safe", "0", "-i", lista,
               "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", saida])

    # Leva a hora de cada palavra para o vídeo cortado e acelerado
    origem = ler(a.palavras_origem)["palavras"]
    novas, base = [], 0.0
    for ini, fim in manter:
        for p in origem:
            meio = (p["i"] + p["f"]) / 2
            if ini <= meio <= fim:
                novas.append({"p": p["p"], "i": round(base + max(0, p["i"] - ini) / a.vel, 3),
                              "f": round(base + (min(p["f"], fim) - ini) / a.vel, 3)})
        base += (fim - ini) / a.vel
    destino = livre(a.palavras_saida)
    gravar(destino, {"palavras": novas})
    print(f"{saida} ({sondar(saida)['dur']:.1f}s)\n{destino}")


ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest="cmd", required=True)
p = sub.add_parser("propor")
p.add_argument("entrada")
p.add_argument("saida")
q = sub.add_parser("aplicar")
q.add_argument("video")
q.add_argument("cortes")
q.add_argument("saida")
q.add_argument("palavras_saida")
q.add_argument("--palavras-origem", default="palavras.json")
q.add_argument("--vel", type=float, default=1.1)
q.add_argument("--vertical", action="store_true")
args = ap.parse_args()
(propor if args.cmd == "propor" else aplicar)(args)
