#!/usr/bin/env python3
"""som.py plano.json video.mp4 [--faixas]
Mistura a música abaixo da voz e ajusta o volume para -14 LUFS.
No plano: "musica": {"arquivo": "...", "abaixo_db": 13, "silencio": [ini, fim], "virada": seg}
--faixas cria também a versão 9:16 com faixas pretas (para vídeo horizontal)."""
import argparse
import re
from pathlib import Path

from comum import ler, livre, rodar, sondar

ap = argparse.ArgumentParser()
ap.add_argument("plano")
ap.add_argument("video")
ap.add_argument("--faixas", action="store_true")
a = ap.parse_args()


def volume(arq):
    r = rodar(["ffmpeg", "-i", arq, "-af", "ebur128", "-f", "null", "-"])
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


video = Path(a.video)
mus = ler(a.plano).get("musica")
dur = sondar(video)["dur"]
saida = livre(video.with_name(f"{video.stem}-som.mp4"))
norm = "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"
if mus:
    arq = Path(a.plano).resolve().parent / mus["arquivo"]
    ganho = volume(video) - mus.get("abaixo_db", 13) - volume(arq)
    f = f"[1:a]volume={ganho:.1f}dB,atrim=0:{dur:.3f},afade=t=in:d=0.4,afade=t=out:st={max(0, dur - 0.6):.3f}:d=0.6"
    if "silencio" in mus:
        i, fim = mus["silencio"]
        f += f",volume=0:enable='between(t,{i},{fim})'"
    if "virada" in mus:
        f += f",volume=3dB:enable='gte(t,{mus['virada']})'"
    f += f"[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,{norm}[a]"
    rodar(["ffmpeg", "-i", video, "-stream_loop", "-1", "-i", arq, "-filter_complex", f,
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", dur, saida])
else:
    print("Sem música no plano: só ajustei o volume da voz.")
    rodar(["ffmpeg", "-i", video, "-af", norm, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", saida])
print(f"{saida}  ({volume(saida):.1f} LUFS, {sondar(saida)['dur']:.1f}s)")

if a.faixas:
    v = livre(saida.with_name(f"{saida.stem}-9x16.mp4"))
    rodar(["ffmpeg", "-i", saida, "-vf", "scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black",
           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", v])
    print(v)
