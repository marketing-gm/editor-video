#!/usr/bin/env python3
"""instalar.py [--pasta CAMINHO] [--verificar]
Baixa as fontes (licença livre, Google Fonts) e o modelo que separa a pessoa do fundo, cria as pastas de trabalho e confere o ambiente."""
import argparse
import importlib.util
import shutil
import sys
import urllib.request
from pathlib import Path

from comum import RAIZ

BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTES = {
    "Montserrat.ttf": "montserrat/Montserrat%5Bwght%5D.ttf",
    "Montserrat-Italic.ttf": "montserrat/Montserrat-Italic%5Bwght%5D.ttf",
    "PlayfairDisplay.ttf": "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "Oswald.ttf": "oswald/Oswald%5Bwght%5D.ttf",
    "InstrumentSans.ttf": "instrumentsans/InstrumentSans%5Bwdth%2Cwght%5D.ttf",
}
# Robust Video Matting (GPL-3.0), usado só pelo fundo.py. Não vem no repositório.
MODELO = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"

ap = argparse.ArgumentParser()
ap.add_argument("--pasta", default=str(Path.home() / "EdicaoDeVideo"))
ap.add_argument("--verificar", action="store_true", help="só confere, não grava nada")
a = ap.parse_args()
pasta = Path(a.pasta).expanduser()

if not a.verificar:
    (RAIZ / "fontes").mkdir(exist_ok=True)
    (RAIZ / "perfis").mkdir(exist_ok=True)
    for nome, url in FONTES.items():
        destino = RAIZ / "fontes" / nome
        if not destino.exists():
            urllib.request.urlretrieve(BASE + url, destino)
            print("Baixada:", nome)
    modelo = RAIZ / "modelo" / "rvm.onnx"
    if not modelo.exists():
        modelo.parent.mkdir(exist_ok=True)
        parcial = modelo.with_suffix(".parcial")
        urllib.request.urlretrieve(MODELO, parcial)
        parcial.replace(modelo)
        print("Baixado: modelo do fundo")
    for sub in ("brutos", "fotos", "musicas", "projetos", "exportados"):
        (pasta / sub).mkdir(parents=True, exist_ok=True)
    notas = pasta / "aprendizados.md"
    if not notas.exists():
        notas.write_text("# Aprendizados\n\n", encoding="utf-8")

itens = [
    ("Python 3.10 ou mais novo", sys.version_info >= (3, 10)),
    ("FFmpeg", bool(shutil.which("ffmpeg"))),
    ("FFprobe", bool(shutil.which("ffprobe"))),
    ("Pillow", bool(importlib.util.find_spec("PIL"))),
    ("NumPy", bool(importlib.util.find_spec("numpy"))),
    ("OpenCV", bool(importlib.util.find_spec("cv2"))),
    ("ONNX Runtime", bool(importlib.util.find_spec("onnxruntime"))),
    ("faster-whisper", bool(importlib.util.find_spec("faster_whisper"))),
    ("Fontes", all((RAIZ / "fontes" / n).exists() for n in FONTES)),
    ("Modelo do fundo", (RAIZ / "modelo" / "rvm.onnx").exists()),
    (f"Pasta de trabalho ({pasta})", (pasta / "brutos").is_dir()),
]
for nome, ok in itens:
    print("OK    " if ok else "FALTA ", nome)
sys.exit(0 if all(ok for _, ok in itens) else 1)
