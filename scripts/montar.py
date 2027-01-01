#!/usr/bin/env python3
"""montar.py plano.json --tempos              avisos e horários
   montar.py plano.json --quadros 1,5,9       imagens para conferir
   montar.py plano.json saida.mp4             renderiza (formato em guias/plano.md)"""
import argparse
import math
import subprocess
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

import cta
import neutro
from comum import RAIZ, ler, livre, sondar

BRANCO = (255, 255, 255, 255)
VIDEOS = (".mp4", ".mov", ".m4v", ".webm")
FONTES = {  # arquivo, peso
    "b": ("Montserrat.ttf", 800), "i": ("Montserrat-Italic.ttf", 500),
    "li": ("Montserrat-Italic.ttf", 300), "bi": ("Montserrat-Italic.ttf", 800),
    "g": ("Montserrat.ttf", 900), "serif": ("PlayfairDisplay.ttf", 700),
    "cond": ("Oswald.ttf", 700),
}
LEGENDAS = {  # fonte, tamanho (fração do menor lado), palavras, cor, destaque
    "pequena": ("b", 0.042, 4, BRANCO, (255, 212, 0, 255)),
    "azul": ("b", 0.052, 3, BRANCO, (66, 153, 255, 255)),
    "negrito": ("g", 0.062, 3, BRANCO, (255, 212, 0, 255)),
    "condensada": ("cond", 0.080, 3, BRANCO, (255, 212, 0, 255)),
    "serifada": ("serif", 0.056, 4, BRANCO, (212, 175, 90, 255)),
}
AVISOS = []
_cache = {}


def fonte(estilo, tam):
    chave = (estilo, int(tam))
    if chave not in _cache:
        arq, peso = FONTES[estilo]
        f = ImageFont.truetype(str(RAIZ / "fontes" / arq), int(tam))
        try:
            f.set_variation_by_axes([peso])
        except OSError:
            pass
        _cache[chave] = f
    return _cache[chave]


def limpo(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if c.isalnum())


def achar(palavras, texto, depois=0.0):
    """Hora em que um trecho é dito (primeira ocorrência depois de 'depois')."""
    alvo = [limpo(x) for x in texto.split() if limpo(x)]
    nomes = [limpo(p["p"]) for p in palavras]
    for n in range(len(nomes) - len(alvo) + 1):
        if nomes[n:n + len(alvo)] == alvo and palavras[n]["i"] >= depois - 0.01:
            return palavras[n]["i"], palavras[n + len(alvo) - 1]["f"]
    AVISOS.append(f"Palavra não achada na fala: {texto!r}")
    return None


def quando(item, palavras, padrao=2.0, depois=0.0):
    """Início e fim de um item: 'em'/'ate' em segundos, ou 'fala'."""
    if "em" in item:
        return float(item["em"]), float(item.get("ate", item["em"] + padrao))
    r = achar(palavras, item["fala"], depois) if "fala" in item else None
    if not r:
        return None
    return r[0], r[0] + item["dur"] if "dur" in item else max(r[1] + 0.25, r[0] + 0.8)


def escrever(img, xy, texto, f, cor, sombra, ancora="la"):
    d = ImageDraw.Draw(img)
    if sombra:
        s = max(2, f.size // 28)
        d.text((xy[0] + s, xy[1] + s), texto, font=f, anchor=ancora, fill=(0, 0, 0, int(255 * min(1, sombra))))
    d.text(xy, texto, font=f, anchor=ancora, fill=cor)


def suave(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


class Montagem:
    def __init__(self, plano_path):
        self.pasta = Path(plano_path).resolve().parent
        self.p = ler(plano_path)
        self.base = self.pasta / self.p["video"]
        self.info = sondar(self.base)
        self.W, self.H = self.p.get("saida", [self.info["w"], self.info["h"]])
        self.M = min(self.W, self.H)
        self.palavras = ler(self.pasta / self.p.get("palavras", "palavras-base.json"))["palavras"]
        self.sombra = self.p.get("sombra_texto", 0.5)
        self.imagens = {}
        self.preparar()

    def abrir(self, nome):
        if nome not in self.imagens:
            self.imagens[nome] = ImageOps.exif_transpose(Image.open(self.pasta / nome)).convert("RGBA")
        return self.imagens[nome]

    def imagem_apoio(self, a, t):
        """Foto, ou o quadro certo de um vídeo de apoio."""
        if not a["arquivo"].lower().endswith(VIDEOS):
            return self.abrir(a["arquivo"])
        import cv2
        v = a.setdefault("_video", {"cap": None, "n": -1, "im": None})
        if v["cap"] is None:
            v["cap"] = cv2.VideoCapture(str(self.pasta / a["arquivo"]))
            v["fps"] = v["cap"].get(cv2.CAP_PROP_FPS) or 30
        alvo = int((t - a["ini"] + a.get("inicio", 0)) * v["fps"] + 0.01)
        if v["n"] < 0 and alvo > 0:
            v["cap"].set(cv2.CAP_PROP_POS_FRAMES, alvo)
            v["n"] = alvo - 1
        while v["n"] < alvo:
            ok, f = v["cap"].read()
            v["n"] += 1
            if not ok:  # acabou antes: segura o último quadro
                break
            v["im"] = Image.fromarray(f[..., ::-1].copy()).convert("RGBA")
        if v["im"] is None:
            raise SystemExit(f"Não consegui ler o vídeo de apoio {a['arquivo']}")
        return v["im"]

    def gancho(self, im, t):
        """Começa em preto e branco e volta à cor entre 'ate' e 'cor_em'."""
        if not self.pb or t >= self.pb[1]:
            return im
        k = min(max((t - self.pb[0]) / (self.pb[1] - self.pb[0]), 0), 1)
        k = k * k * (3 - 2 * k)
        x = np.asarray(im, np.float32)
        n = x @ np.float32([0.38, 0.52, 0.10]) / 255
        cinza = 5 + 246 * (0.62 * n + 0.38 * n * n * (3 - 2 * n))
        return Image.fromarray(np.clip(x * k + cinza[..., None] * (1 - k), 0, 255).astype(np.uint8))

    def preparar(self):
        p, dur = self.p, self.info["dur"]
        self.blocos, fim_ant = [], 0.0
        for b in p.get("blocos", []):
            ini, linhas = None, []
            cursor = fim_ant
            for l in b["linhas"]:
                r = achar(self.palavras, l.get("fala", l["t"]), cursor)
                if r:
                    ini = r[0] if ini is None else ini
                    cursor = r[1]
                linhas.append(dict(l, ini=r[0] if r else cursor))
            ini = b.get("em", ini)
            if ini is None:
                continue
            fim_ant = cursor
            self.blocos.append(dict(b, linhas=linhas, ini=ini, fim=b.get("ate", cursor + 0.35)))
        for a, b in zip(self.blocos, self.blocos[1:]):
            a["fim"] = min(a["fim"], b["ini"])
        for b in self.blocos:
            if b["fim"] - b["ini"] < 0.6:
                AVISOS.append(f"Texto fica pouco tempo em {b['ini']:.1f}s")

        self.legendas = []
        estilo = p.get("legenda")
        if estilo:
            n, grupo = LEGENDAS[estilo][2], []
            trocar = {limpo(k): v for k, v in p.get("trocar", {}).items()}
            for i, w in enumerate(self.palavras):
                grupo.append(dict(w, p=trocar.get(limpo(w["p"]), w["p"])))
                prox = self.palavras[i + 1]["i"] if i + 1 < len(self.palavras) else dur
                if len(grupo) >= n or w["p"][-1:] in ".!?" or prox - w["f"] > 0.4:
                    self.legendas.append({"ini": grupo[0]["i"], "fim": min(prox, w["f"] + 0.4), "p": grupo})
                    grupo = []

        def tempos(lista, padrao):
            out = []
            for x in p.get(lista, []):
                t = quando(x, self.palavras, padrao)
                if t:
                    out.append(dict(x, ini=t[0], fim=t[1]))
            return out

        self.apoios = tempos("apoio", 3.0)
        self.titulos = tempos("titulos", 5.0)
        self.artes = tempos("artes", 1.6)
        z = p.get("zoom", [])
        z = [z] if isinstance(z, dict) else z
        self.zooms = []
        for x in z:
            t = quando(x, self.palavras, dur)
            if t:
                self.zooms.append({"ini": t[0], "z": x.get("z", 1.13), "suave": x.get("suave", False)})
        self.zooms.sort(key=lambda x: x["ini"])
        self.pb, g = None, p.get("gancho_pb")
        if g:
            r = None if "ate" in g else achar(self.palavras, g["fala"])
            if "ate" in g or r:
                ate = float(g["ate"]) if "ate" in g else r[0]
                self.pb = (ate, max(g.get("cor_em", ate + 1.2), ate + 0.1))
        self.cta = None
        if p.get("cta"):
            self.cta = cta.criar(p["cta"], self.W, self.H, str(self.pasta))
            self.cta_em = p.get("cta_em", max(0, dur - self.cta.dur))

    # ---------- desenho de um quadro ----------
    def camera(self, quadro, t):
        z, ant = 1.0, 1.0
        for x in self.zooms:
            if t >= x["ini"]:
                z = ant + (x["z"] - ant) * (suave((t - x["ini"]) / 0.8) if x["suave"] else 1)
                ant = x["z"]
        modo = self.p.get("quadro")
        if modo == "faixa":
            tela = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 255))
            im = ImageOps.contain(quadro, (self.W, self.H))
            tela.paste(im, ((self.W - im.width) // 2, (self.H - im.height) // 2))
            return tela
        if modo == "dois":  # p.centros = posição horizontal (0 a 1) de cada pessoa
            tela = Image.new("RGBA", (self.W, self.H))
            for n, cx in enumerate(self.p.get("centros", [0.25, 0.75])):
                tela.paste(ImageOps.fit(quadro, (self.W, self.H // 2), centering=(cx, 0.35)), (0, n * self.H // 2))
            return tela
        im = ImageOps.fit(quadro, (self.W, self.H), centering=(self.p.get("centro_x", 0.5), 0.4))
        if z > 1.001:
            cw, ch = self.W / z, self.H / z
            x0, y0 = (self.W - cw) / 2, (self.H - ch) * 0.35
            im = im.resize((self.W, self.H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
        return im

    def cor(self, im):
        modo = self.p.get("cor", "neutro")
        if modo in ("nenhuma", "neutro"):  # neutro já entrou na leitura dos quadros
            return im
        forte = modo == "filme"
        im = ImageEnhance.Contrast(im).enhance(1.08 if forte else 1.03)
        return ImageEnhance.Color(im).enhance(0.9 if forte else 0.97)

    def apoio(self, tela, a, t):
        foto = self.imagem_apoio(a, t)
        if a.get("pb"):
            foto = ImageOps.grayscale(foto).convert("RGBA")
        k = 1 if a["arquivo"].lower().endswith(VIDEOS) else 1 + 0.04 * (t - a["ini"]) / max(0.1, a["fim"] - a["ini"])
        onde = a.get("onde", "quadro")
        if onde == "cheia":
            w, h, pos = self.W, self.H, (0, 0)
        elif onde == "topo":
            w, h, pos = self.W, int(self.H * 0.45), (0, 0)
        else:
            w, h = int(self.W * 0.84), int(self.H * (0.55 if onde == "quadro" else 0.34))
            pos = ((self.W - w) // 2, int(self.H * (0.18 if onde == "quadro" else 0.08)))
            if onde == "quadro":
                tela.paste((0, 0, 0, 255), (0, 0, self.W, self.H))
        im = ImageOps.fit(foto, (int(w * k), int(h * k)))
        im = ImageOps.fit(im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width + w) // 2, (im.height + h) // 2)), (w, h))
        mascara = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mascara).rounded_rectangle((0, 0, w - 1, h - 1), 0 if onde in ("cheia", "topo") else self.M // 30, fill=255)
        tela.paste(im, pos, mascara)

    def pilha(self, tela, b, t):
        direita = self.p.get("lado_texto") == "direita"
        horizontal = self.W > self.H
        area = self.W * (0.42 if horizontal else 0.86)
        x0 = self.W * (0.54 if direita else 0.05) if horizontal else self.W * 0.07
        y = self.H * b.get("y", 0.25 if horizontal else 0.62)
        for l in b["linhas"]:
            est = l.get("e", "b")
            tam = self.M * (0.11 if est == "g" else 0.058) * l.get("escala", 1)
            f = fonte(est, tam)
            larg = f.getlength(l["t"])
            if larg > area:
                tam *= area / larg
                f = fonte(est, tam)
                if area / larg < 0.75:
                    AVISOS.append(f"Linha encolheu muito: {l['t']!r}")
            x = x0 + l.get("dx", 0) * self.W
            if t >= l["ini"] - 0.05:
                k = suave((t - l["ini"] + 0.05) / 0.22)
                ent, camada = l.get("entrada", "lado"), Image.new("RGBA", tela.size, (0, 0, 0, 0))
                ox = -(1 - k) * self.W * 0.08 if ent == "lado" else 0
                oy = (1 - k) * tam * 0.8 if ent == "sobe" else -(1 - k) * tam * 2 if ent == "cai" else 0
                texto = l["t"][:max(1, math.ceil(len(l["t"]) * k))] if ent == "letras" else l["t"]
                escrever(camada, (x + ox, y + oy), texto, f, BRANCO, self.sombra)
                if ent == "surge":
                    camada.putalpha(camada.getchannel("A").point(lambda v: int(v * k)))
                tela.alpha_composite(camada)
            y += tam * 1.12

    def legenda(self, tela, g):
        est, frac, _, cor, destaque = LEGENDAS[self.p["legenda"]]
        tam = self.M * frac
        fortes = {limpo(x) for x in self.p.get("destaque", [])}
        texto = " ".join(w["p"] for w in g["p"])
        f = fonte(est, tam)
        if f.getlength(texto) > self.W * 0.9:
            f = fonte(est, tam * self.W * 0.9 / f.getlength(texto))
        y = self.H * self.p.get("legenda_y", 0.82 if self.p.get("quadro") == "faixa" else 0.68)
        x = (self.W - f.getlength(texto)) / 2
        for w in g["p"]:
            escrever(tela, (x, y), w["p"], f, destaque if limpo(w["p"]) in fortes else cor, self.sombra)
            x += f.getlength(w["p"] + " ")

    def titulo(self, tela, x):
        f = fonte(x.get("e", "serif"), self.M * 0.065)
        linhas = x["t"].split("\n")
        y = self.H * x.get("y", 0.1)
        for l in linhas:
            if x.get("caixa"):
                w = f.getlength(l)
                ImageDraw.Draw(tela).rectangle(((self.W - w) / 2 - 20, y - 8, (self.W + w) / 2 + 20, y + f.size * 1.2), fill=x["caixa"])
            escrever(tela, (self.W / 2, y), l, f, BRANCO, self.sombra, "ma")
            y += f.size * 1.35

    def arte(self, tela, a, t):
        escuro = a.get("fundo") == "escuro"
        tela.paste((22, 22, 24, 255) if escuro else (240, 234, 220, 255), (0, 0, self.W, self.H))
        tinta = BRANCO if escuro else (24, 24, 24, 255)
        if a.get("texto"):
            escrever(tela, (self.W / 2, self.H * 0.14), a["texto"], fonte("i", self.M * 0.04), tinta, 0, "ma")
        if a.get("recorte"):
            im = ImageOps.contain(self.abrir(a["recorte"]), (int(self.W * 0.8), int(self.H * 0.5)))
            tela.alpha_composite(im, ((self.W - im.width) // 2, int(self.H * 0.26)))
        chave_em = a["ini"]
        if a.get("chave_em"):
            r = achar(self.palavras, a["chave_em"], a["ini"] - 0.5)
            chave_em = r[0] if r else a["ini"]
        if a.get("chave") and t >= chave_em:
            f = fonte("g", self.M * 0.1)
            w = f.getlength(a["chave"])
            if w > self.W * 0.9:
                f = fonte("g", self.M * 0.1 * self.W * 0.9 / w)
                w = f.getlength(a["chave"])
            y = self.H * 0.8
            k = suave((t - chave_em) / 0.25)
            ImageDraw.Draw(tela).rectangle(((self.W - w) / 2 - 12, y + f.size * 0.45, (self.W - w) / 2 - 12 + (w + 24) * k, y + f.size * 1.15), fill=(255, 212, 0, 255))
            escrever(tela, (self.W / 2, y), a["chave"], f, (24, 24, 24, 255), 0, "ma")

    def quadro(self, bruto, t):
        tela = self.camera(self.gancho(self.cor(bruto.convert("RGB")), t).convert("RGBA"), t).convert("RGBA")
        lado = self.p.get("escurecer_lado", 0)
        if lado:
            g = Image.linear_gradient("L").rotate(90 if self.p.get("lado_texto") == "direita" else -90).resize((self.W, self.H))
            preto = Image.new("RGBA", tela.size, (0, 0, 0, 255))
            preto.putalpha(g.point(lambda v: int(max(0, v - 90) / 165 * 255 * lado)))
            tela.alpha_composite(preto)
        for a in self.apoios:
            if a["ini"] <= t < a["fim"]:
                self.apoio(tela, a, t)
        for a in self.artes:
            if a["ini"] <= t < a["fim"]:
                self.arte(tela, a, t)
                return tela.convert("RGB")
        no_cta = self.cta is not None and t >= self.cta_em
        for x in self.titulos:
            if x["ini"] <= t < x["fim"]:
                self.titulo(tela, x)
        if not no_cta:
            for b in self.blocos:
                if b["ini"] <= t < b["fim"]:
                    self.pilha(tela, b, t)
            for g in self.legendas:
                if g["ini"] <= t < g["fim"]:
                    self.legenda(tela, g)
        else:
            bgr = np.asarray(tela.convert("RGB"))[..., ::-1].astype(np.float32)
            bgr = self.cta.aplicar(bgr, t - self.cta_em)
            return Image.fromarray(np.clip(bgr, 0, 255).astype(np.uint8)[..., ::-1].copy())
        return tela.convert("RGB")


def ler_quadros(video, fps, ss=None, n=None, filtro=""):
    """Quadros do vídeo, já na rotação certa, como imagens."""
    info = sondar(video)
    w, h = info["w"], info["h"]
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", str(video), "-vf", f"fps={fps}" + (f",{filtro}" if filtro else "")]
    cmd += (["-frames:v", str(n)] if n else []) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        dados = p.stdout.read(w * h * 3)
        if len(dados) < w * h * 3:
            break
        yield Image.frombytes("RGB", (w, h), dados)
    p.stdout.close()
    p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plano")
    ap.add_argument("saida", nargs="?")
    ap.add_argument("--tempos", action="store_true")
    ap.add_argument("--quadros")
    a = ap.parse_args()
    m = Montagem(a.plano)
    fps = round(m.info["fps"], 3)
    filtro = neutro.filtro(neutro.caminho()) if m.p.get("cor", "neutro") == "neutro" else ""
    if a.tempos:
        for nome, lista in (("bloco", m.blocos), ("legenda", m.legendas), ("apoio", m.apoios), ("arte", m.artes), ("título", m.titulos)):
            for x in lista:
                rot = " ".join(l["t"] for l in x.get("linhas", [])) or " ".join(w["p"] for w in x.get("p", [])) or x.get("arquivo") or x.get("chave") or x.get("t", "")
                print(f"{x['ini']:7.2f} {x['fim']:7.2f}  {nome}: {rot}")
    elif a.quadros:
        destino = m.pasta / "quadros"
        destino.mkdir(exist_ok=True)
        for t in map(float, a.quadros.split(",")):
            for q in ler_quadros(m.base, fps, ss=t, n=1, filtro=filtro):
                arq = destino / f"q_{t:07.2f}.jpg"
                m.quadro(q, t).save(arq, quality=88)
                print(arq)
    else:
        if not a.saida:
            ap.error("diga o arquivo de saída")
        saida = livre(a.saida)
        saida.parent.mkdir(parents=True, exist_ok=True)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{m.W}x{m.H}", "-r", str(fps), "-i", "-",
                                "-i", str(m.base), "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(saida)], stdin=subprocess.PIPE)
        for n, q in enumerate(ler_quadros(m.base, fps, filtro=filtro)):
            enc.stdin.write(m.quadro(q, n / fps).tobytes())
        enc.stdin.close()
        if enc.wait():
            raise SystemExit("O FFmpeg falhou ao renderizar.")
        print(saida)
    for aviso in dict.fromkeys(AVISOS):
        print("AVISO:", aviso)


if __name__ == "__main__":
    main()
