#!/usr/bin/env python3
"""Uso: transcrever.py bruto.mp4 palavras.json [--modelo small|medium|large-v3]
Transcreve no próprio computador, com o tempo de cada palavra."""
import argparse

from comum import gravar

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("saida")
ap.add_argument("--modelo", default="medium")
a = ap.parse_args()

from faster_whisper import WhisperModel

modelo = WhisperModel(a.modelo, device="auto", compute_type="int8")
segmentos, _ = modelo.transcribe(a.video, language="pt", word_timestamps=True,
                                 condition_on_previous_text=False, vad_filter=True)
palavras = []
for s in segmentos:
    for p in s.words:
        palavras.append({"p": p.word.strip(), "i": round(p.start, 3), "f": round(p.end, 3)})
    print(f"[{s.start:7.2f}] {s.text.strip()}")
gravar(a.saida, {"palavras": palavras})
print(f"{len(palavras)} palavras em {a.saida}")
