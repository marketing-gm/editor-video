"""Funções usadas por todos os scripts."""
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def rodar(args, **kw):
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"Falhou: {' '.join(map(str, args))}\n{r.stderr[-2000:]}")
    return r


def sondar(video):
    """Largura e altura (já com a rotação do celular), fps, duração e se há áudio."""
    d = json.loads(rodar(["ffprobe", "-v", "error", "-print_format", "json",
                          "-show_streams", "-show_format", video]).stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    rot = 0
    for sd in v.get("side_data_list", []):
        rot = int(sd.get("rotation", rot))
    w, h = v["width"], v["height"]
    if abs(rot) in (90, 270):
        w, h = h, w
    num, den = v.get("avg_frame_rate", "30/1").split("/")
    fps = float(num) / float(den) if float(den) else 30.0
    return {"w": w, "h": h, "fps": fps, "dur": float(d["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def ler(caminho):
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def gravar(caminho, dados):
    Path(caminho).write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")


def livre(caminho):
    """Nunca sobrescreve: devolve nome-v2, nome-v3..."""
    p = Path(caminho)
    n = 2
    novo = p
    while novo.exists():
        novo = p.with_name(f"{p.stem}-v{n}{p.suffix}")
        n += 1
    return novo
