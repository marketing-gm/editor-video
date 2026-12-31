"""CTA sobre os ultimos segundos do video, que continua em movimento. Usado pelo montar.py.
Organico:     "cta": "apelido"       perfil com o botao Seguir (cadastro em perfis/)
Trafego pago: "cta": {"tipo": "anuncio", "titulo": "Sua vaga comeca\\nem uma conversa", "acao": "Toque em Saiba mais"}
              opcionais: "apoio" (linha pequena), "cor" (da faixa), "logo" (PNG), "dur" (3 s), "base" (0.655 da altura), "seta" (false tira)"""
import os, json
import numpy as np, cv2
from PIL import Image, ImageColor, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = AQUI if os.path.isdir(os.path.join(AQUI, "fontes")) else os.path.dirname(AQUI); DUR = 1.7; TOQUE = .52
def ease(x): x = min(max(x, 0.), 1.); return 1 - (1 - x) ** 3
def fonte(peso, px):
    """peso: Bold ou Medium. Arquivo de um peso so, ou a fonte variavel InstrumentSans.ttf"""
    q = os.path.join(RAIZ, "fontes", f"InstrumentSans-{peso}.ttf")
    if os.path.exists(q): return ImageFont.truetype(q, int(px))
    f = ImageFont.truetype(os.path.join(RAIZ, "fontes", "InstrumentSans.ttf"), int(px)); f.set_variation_by_name(peso); return f
def perfil(quem):
    """perfis/perfis.json com todas as pessoas, ou um arquivo perfis/<apelido>.json para cada uma"""
    d = os.path.join(RAIZ, "perfis"); t, u = os.path.join(d, "perfis.json"), os.path.join(d, f"{quem}.json"); P = {}
    if os.path.exists(t): P = json.load(open(t, encoding="utf-8"))
    if quem not in P and os.path.exists(u): P[quem] = json.load(open(u, encoding="utf-8"))
    if quem not in P: raise SystemExit(f'perfil "{quem}" nao cadastrado em {d}. Cadastrados: {", ".join(P) or "nenhum"}')
    p = P[quem]; p["arq"] = os.path.join(d, p["foto"])
    if not os.path.exists(p["arq"]): raise SystemExit(f'falta a foto de {p["nome"]}: {p["arq"]}')
    return p
def mola(x): x = min(max(x, 0.), 1.); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2       # passa um pouco e assenta
def camada(W, H): im = Image.new("RGBA", (W, H)); return im, ImageDraw.Draw(im)
class Cta:
    dur = DUR; sons = [("clique", TOQUE)]
    def __init__(s, quem, W, H):
        p = perfil(quem); s.W, s.H = W, H; m = s.m = min(W, H); S = 2; w, h = s.w, s.h = int(m * .62), int(m * .50); C = w * S // 2; u = lambda v: int(m * v * S)
        def np_(im): a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32); return a[..., 2::-1], a[..., 3] / 255
        D = u(.215); foto = Image.open(p["arq"]).convert("RGB").resize((D, D), Image.LANCZOS); mk = Image.new("L", (D, D)); ImageDraw.Draw(mk).ellipse((0, 0, D - 1, D - 1), fill=255)
        im, d = camada(w * S, h * S); y = u(.02); g = u(.006); d.ellipse((C - D // 2 - g, y - g, C + D // 2 + g, y + D + g), fill=(255,) * 4); im.paste(foto, (C - D // 2, y), mk)
        y += D + u(.060); d.text((C, y), p["nome"], font=fonte("Bold", m * .048 * S), fill=(255,) * 4, anchor="ms"); y += u(.044); d.text((C, y), p["arroba"], font=fonte("Medium", m * .036 * S), fill=(228, 230, 235, 255), anchor="ms")
        s.card = np_(im); by = y + u(.062); bw, bh = u(.150), u(.036); s.cb = (w / 2, by / S)
        def botao(seg):
            im, d = camada(w * S, h * S); f = fonte("Bold", m * .037 * S); d.rounded_rectangle((C - bw, by - bh, C + bw, by + bh), u(.018), fill=(48, 50, 58, 255) if seg else (0, 122, 255, 255))
            if seg:
                L = d.textlength("Seguindo", font=f); q = m * .013 * S; X = C - u(.018); x = X + L / 2 + u(.030); d.text((X, by), "Seguindo", font=f, fill=(255,) * 4, anchor="mm"); d.line([(x - q, by), (x - q * .25, by + q * .75), (x + q * 1.1, by - q * .75)], fill=(255,) * 4, width=u(.006), joint="curve")
            else: d.text((C, by), "Seguir", font=f, fill=(255,) * 4, anchor="mm")
            return np_(im)
        s.b0, s.b1 = botao(0), botao(1); s.X0, s.Y0 = (W - w) // 2, int(H * (.755 if H > W else .97)) - int(by / S + bh / S)
        s.sombra = [cv2.GaussianBlur(a, (0, 0), m * .012) for a in (s.card[1], s.b0[1])]
        y = np.arange(H, dtype=np.float32); q = np.clip((y - (s.Y0 - m * .16)) / (m * .30), 0, 1); s.masc = (q * q * (3 - 2 * q))[:, None, None]      # so a parte de baixo suaviza
    def _poe(s, f, c, a, e, centro, op=1.):
        if e != 1: M = np.float32([[e, 0, centro[0] * (1 - e)], [0, e, centro[1] * (1 - e)]]); c = cv2.warpAffine(c, M, (s.w, s.h), borderMode=cv2.BORDER_REPLICATE); a = cv2.warpAffine(a, M, (s.w, s.h))
        k = (a * op)[..., None]; r = f[s.Y0:s.Y0 + s.h, s.X0:s.X0 + s.w]; k = k[:r.shape[0]]; r[:] = r * (1 - k) + c[:r.shape[0]] * k
    def aplicar(s, f, t):
        """f: quadro float BGR ja montado; t: segundos desde o comeco do CTA"""
        m = s.m; k = ease(t / .20); b = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (s.W // 2, s.H // 2), interpolation=cv2.INTER_AREA), (0, 0), m * .0032), (s.W, s.H)) * .66; q = s.masc * k; f = f * (1 - q) + b * q
        e = .72 + .28 * mola(t / .24); op = min(t / .09 + .3, 1); meio = (s.w / 2, s.h / 2); z = np.zeros_like(s.card[0])
        s._poe(f, z, s.sombra[0], e, meio, .45 * op); s._poe(f, *s.card, e, meio, op)
        ap = e * (1 - .09 * max(0, 1 - abs(t - TOQUE) / .08)) * (1 + .05 * max(0, 1 - abs(t - TOQUE - .14) / .08)); c0 = s.cb if t > .3 else meio
        s._poe(f, z, s.sombra[1], ap, c0, .40 * op); s._poe(f, *(s.b1 if t >= TOQUE else s.b0), ap, c0, op)
        c = ease((t - .24) / (TOQUE - .24)); g = min(max((t - TOQUE - .08) / .18, 0), 1)                              # dedo: chega, toca e some
        if t > .24 and g < 1:
            x, y = s.X0 + s.cb[0] + m * .055 + (1 - c) * m * .15, s.Y0 + s.cb[1] + m * .010 + (1 - c) * m * .13; r = m * (.026 + .020 * g); o = f.copy(); cv2.circle(o, (int(x * 8), int(y * 8)), int(r * 8), (255, 255, 255), -1, cv2.LINE_AA, 3); al = .68 * min(c * 2, 1) * (1 - g); f = f * (1 - al) + o * al
        return f
class Anuncio:
    """Trafego pago: titulo, faixa com a acao e setas que apontam para o botao verdadeiro do anuncio.
    A faixa nao imita botao nem e clicada: a Meta recusa anuncio que mostra funcao que nao existe."""
    def __init__(s, p, W, H, pasta="."):
        if not p.get("titulo") or not p.get("acao"): raise SystemExit('cta de anuncio precisa de "titulo" e "acao", com o objetivo que o anunciante disse')
        s.W, s.H = W, H; m = s.m = min(W, H); s.dur = float(p.get("dur", 3.0)); s.sons = [("sopro", 0.), ("sopro", .45)]; vert = H > W; mx = W * (.84 if vert else .62)
        cor = ImageColor.getrgb(p.get("cor", "#FFD400"))[:3]; lum = .299 * cor[0] + .587 * cor[1] + .114 * cor[2]; tinta = (18, 18, 20) if lum > 140 else (255, 255, 255)
        def cabe(txt, peso, px):
            f = fonte(peso, px); L = f.getlength(txt); return f if L <= mx else fonte(peso, px * mx / L)
        def texto(txt, peso, px, c, som=True):
            f = cabe(txt, peso, px); g = int(f.size * .35); w, h = int(f.getlength(txt)) + 2 * g, int(f.size * 1.25) + 2 * g; im, d = camada(w, h); d.text((w / 2, g + f.size), txt, font=f, fill=c + (255,), anchor="ms"); a = np.asarray(im).astype(np.float32)
            return dict(c=a[..., 2::-1], a=a[..., 3] / 255, w=w, h=h, y0=g + f.size, px=f.size, som=cv2.GaussianBlur(a[..., 3] / 255, (0, 0), f.size * .10) if som else None)
        T = [texto(l, "Bold", m * .080, (255, 255, 255)) for l in p["titulo"].split("\n")[:3]]; t = min(q["px"] for q in T); T = [texto(l, "Bold", t, (255, 255, 255)) for l in p["titulo"].split("\n")[:3]]
        A = texto(p["acao"], "Bold", m * .056, tinta, False); s.cor = np.float32(cor[::-1]); s.fw, s.fh = int(A["w"] - .7 * A["px"] + m * .06), int(A["px"] * 1.75)
        base = H * p.get("base", .655 if vert else .90); s.seta = p.get("seta", True); alt = m * .075 if s.seta else 0; s.sy = base - alt * .55; fy = base - alt - s.fh; s.fx, s.fy = int((W - s.fw) / 2), int(fy); s.itens = []      # (camada, linha de base, inicio)
        y = fy - m * .052
        if p.get("apoio"): q = texto(p["apoio"], "Medium", m * .042, (236, 238, 242)); s.itens.append((q, y, .30)); y -= q["px"] * 1.0 + m * .030
        for i in range(len(T) - 1, -1, -1): s.itens.append((T[i], y, .06 + .11 * i)); y -= T[i]["px"] * 1.08
        s.acao = (A, fy + s.fh / 2 + A["px"] * .35, .45); s.topo = y; s.logo = None
        if p.get("logo"):
            im = Image.open(os.path.join(pasta, p["logo"])).convert("RGBA"); e = min(m * .34 / im.width, m * .12 / im.height); a = np.asarray(im.resize((max(1, int(im.width * e)), max(1, int(im.height * e))), Image.LANCZOS)).astype(np.float32)
            s.logo = dict(c=a[..., 2::-1], a=a[..., 3] / 255, w=a.shape[1], h=a.shape[0], y0=a.shape[0], som=None); s.itens.append((s.logo, y - m * .02, 0.)); s.topo = y - a.shape[0]
        q = np.clip((np.arange(H, dtype=np.float32) - (s.topo - m * .22)) / (m * .34), 0, 1); s.masc = (q * q * (3 - 2 * q))[:, None, None]
        if s.topo < H * .14: print("AVISO: o CTA do anuncio ficou alto demais; use menos linhas")
    def _cola(s, f, q, y, op, dx=0, corte=None):
        x, y = int((s.W - q["w"]) / 2 + dx), int(y - q["y0"]); x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + q["w"], s.W if corte is None else int(corte)), min(y + q["h"], s.H)
        if x1 <= x0 or y1 <= y0: return
        r = f[y0:y1, x0:x1]; r2 = (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
        if q["som"] is not None: r *= 1 - (.55 * op * q["som"][r2])[..., None]
        k = (q["a"][r2] * op)[..., None]; r[:] = r * (1 - k) + q["c"][r2] * k
    def aplicar(s, f, t):
        m = s.m; k = ease(t / .30); b = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (s.W // 2, s.H // 2), interpolation=cv2.INTER_AREA), (0, 0), m * .0032), (s.W, s.H)) * .42; q = s.masc * k; f = f * (1 - q) + b * q
        for c, y, i in s.itens:
            if t > i: k = ease((t - i) / .28); s._cola(f, c, y + (1 - k) * m * .05, min((t - i) / .14, 1))
        c, y, i = s.acao
        if t > i:      # a faixa abre da esquerda, como marca-texto, e revela a acao
            k = ease((t - i) / .32); x1 = s.fx + int(s.fw * k); f[max(s.fy, 0):s.fy + s.fh, max(s.fx, 0):x1] = s.cor; s._cola(f, c, y, 1., corte=x1)
        if s.seta and t > i + .3:      # setas em cascata, para baixo
            L = m * .024
            for j in range(2):
                w = .5 + .5 * np.cos(2 * np.pi * ((t - i) * 1.25 - j * .22)); y = s.sy + (j - .5) * m * .028 + w * m * .006; P = np.array([[s.W / 2 - L, y - L * .5], [s.W / 2, y + L * .5], [s.W / 2 + L, y - L * .5]]); o2 = f.copy(); cv2.polylines(o2, [np.int32(P * 8)], False, (255, 255, 255), max(2, int(m * .008)), cv2.LINE_AA, 3); a = (.45 + .55 * w) * min((t - i - .3) / .2, 1); f = f * (1 - a) + o2 * a
        return f
def criar(p, W, H, pasta="."):
    if isinstance(p, str): return Cta(p, W, H)
    if p.get("tipo") == "anuncio": return Anuncio(p, W, H, pasta)
    raise SystemExit('cta: use o apelido do perfil (organico) ou {"tipo": "anuncio", "titulo": ..., "acao": ...} (trafego pago)')
