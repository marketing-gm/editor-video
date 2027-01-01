"""Cor padrao: contraste de cinema, pretos sem cor, pele quente, verde contido. caminho() devolve o .cube e cria se faltar."""
import os
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = AQUI if os.path.isdir(os.path.join(AQUI, "fontes")) else os.path.dirname(AQUI)
def gerar(arq, n=33):
    g = np.linspace(0, 1, n); B, G, R = np.meshgrid(g, g, g, indexing="ij"); x = np.stack([R.ravel(), G.ravel(), B.ravel()], 1)
    P = np.array([.2126, .7152, .0722]); L = (x @ P)[:, None]; c = np.clip(L, 0, 1); s = c * c * (3 - 2 * c)
    y = x * ((.52 * c + .48 * s) / np.maximum(L, 1e-4)); m = (y @ P)[:, None]; r, v, b = x.T
    pele = (np.clip((r - b) * 3.2, 0, 1) * np.clip((r - v) * 8, 0, 1))[:, None]; verde = np.clip((v - np.maximum(r, b)) * 6, 0, 1)[:, None]; esc = np.clip((.24 - L) / .16, 0, 1)
    sat = (.90 + .16 * pele) * (1 - .30 * verde); sat = sat * (1 - esc) + np.where(pele > .3, .95, .35) * esc
    y = m + (y - m) * sat; y = y + pele * np.array([.018, .002, -.012]) * 4 * c * (1 - c) + esc * np.array([-.001, -.001, .005]) * np.clip(L * 12, 0, 1)
    luz = np.clip((L - .5) / .3, 0, 1) * (1 - pele); y = np.clip(y * (1 + luz * np.array([-.005, -.012, .035])), 0, 1)      # parede e cortina: menos amarelo nas luzes
    os.makedirs(os.path.dirname(arq), exist_ok=True); tmp = f"{arq}.{os.getpid()}"
    with open(tmp, "w") as f: f.write(f"LUT_3D_SIZE {n}\n"); f.writelines("%.5f %.5f %.5f\n" % tuple(q) for q in y)
    os.replace(tmp, arq)
def caminho():
    a = os.path.join(RAIZ, "cores", "neutro.cube")
    if not os.path.exists(a): gerar(a)
    return a
def filtro(arq): return "lut3d='" + arq.replace("\\", "/").replace(":", "\\:") + "'"
