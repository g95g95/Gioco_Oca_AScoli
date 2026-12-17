"""Modelli low-poly delle caselle. Ogni funzione disegna dentro un Builder,
in uno spazio locale di circa 2.1 (x) per 1.5 (y), con il fronte verso sud (-y).
Sono stilizzazioni riconoscibili, non rilievi in scala.
"""
import math

MODELS = {}


def modello(f):
    MODELS[f.__name__] = f
    return f


def fiume(b, y=-0.45, w=2.2, d=0.4):
    b.box(0, y, 0, w, d, 0.025, "acqua")


def auto(b, x, y, mat, rot=0):
    with b.at(x, y, 0, rot=rot):
        b.box(0, 0, 0.02, 0.1, 0.2, 0.05, mat)
        b.box(0, 0.01, 0.07, 0.09, 0.11, 0.04, "vetro")


# ---------------------------------------------------------------- periferia
@modello
def citta_stelle(b):
    b.box(0, -0.42, 0, 2.1, 0.62, 0.015, "asfalto")
    for i, m in enumerate(["rosso", "bianco", "blu", "metallo", "giallo", "nero", "bianco"]):
        auto(b, -0.9 + i * 0.3, -0.5 + (i % 2) * 0.04, m)
    b.box(0, 0.3, 0, 2.0, 0.8, 0.5, "bianco")
    b.box(0, 0.3, 0.5, 2.04, 0.84, 0.09, "blu")
    b.box(0.55, 0.3, 0.59, 0.7, 0.6, 0.14, "bianco")
    b.box(0, -0.13, 0, 0.6, 0.1, 0.42, "vetro")
    b.box(0, -0.2, 0.42, 0.7, 0.2, 0.03, "blu")
    b.cyl(-0.65, -0.05, 0.59, 0.02, 0.5, "metallo", n=5)
    b.stella(-0.65, -0.05, 1.25, 0.2, "oro", t=0.05)
    for sx in (-0.3, 0.0, 0.3):
        b.stella(0.55 + sx, -0.1, 0.36, 0.07, "oro", t=0.02)


@modello
def oasi(b):
    b.box(0, -0.42, 0, 2.1, 0.6, 0.015, "asfalto")
    for i, m in enumerate(["bianco", "rosso", "metallo", "blu"]):
        auto(b, 0.2 + i * 0.26, -0.5, m)
    b.box(0.15, 0.3, 0, 1.6, 0.8, 0.55, "bianco")
    b.box(0.15, 0.3, 0.55, 1.64, 0.84, 0.08, "verde")
    b.box(0.15, -0.12, 0.3, 0.8, 0.04, 0.2, "arancio")
    b.box(0.15, -0.11, 0, 0.5, 0.03, 0.26, "vetro")
    b.cyl(-0.82, -0.3, 0, 0.3, 0.02, "acqua", n=10)       # un'oasi vera: laghetto e palme
    b.albero(-0.9, -0.05, s=1.3, tipo="palma")
    b.albero(-0.62, -0.48, s=1.0, tipo="palma")
    for i in range(3):                                     # carrelli
        b.box(-0.2 + i * 0.07, -0.3, 0.03, 0.05, 0.09, 0.06, "metallo")


@modello
def monticelli(b):
    specs = [(-0.65, 0.25, 0.55, 1.5, "bianco"), (0.0, 0.35, 0.6, 2.0, "trav2"), (0.65, 0.2, 0.55, 1.25, "rosa")]
    for x, y, w, h, m in specs:
        b.box(x, y, 0, w, 0.5, h, m)
        b.box(x, y, h, w + 0.04, 0.54, 0.04, "pietra")
        piani = int(h / 0.24)
        for k in range(piani):
            b.finestre(x - w / 2, x + w / 2, y - 0.25, 0.12 + k * 0.24, 3, 0.09, 0.11)
            b.box(x, y - 0.27, 0.1 + k * 0.24, w * 0.9, 0.04, 0.012, "pietra")
    b.box(0, -0.45, 0, 2.1, 0.3, 0.015, "asfalto")
    b.cyl(0, -0.45, 0, 0.2, 0.03, "erba", n=10)            # rotonda
    b.albero(-0.9, -0.2, s=0.8)
    b.albero(0.95, -0.2, s=0.8)


@modello
def castel_folignano(b):
    b.collina(0, 0.1, 1.0, 0.75, ry=0.7)
    for x, y, m in [(-0.3, 0.0, "trav"), (0.25, 0.05, "trav2"), (0.0, 0.3, "trav"), (-0.1, -0.2, "trav2"), (0.4, -0.2, "trav")]:
        b.casa(x, y + 0.1, 0.62, 0.32, 0.28, 0.25, m)
    b.campanile(0.05, 0.35, 0.6, 0.16, 0.75)
    b.albero(-0.75, -0.25, 0.25, 0.8, "cipresso")
    b.albero(0.8, -0.1, 0.25, 0.8, "cipresso")
    b.albero(-0.6, 0.35, 0.3)


@modello
def villa_pigna(b):
    b.box(0, 0.0, 0, 2.0, 1.4, 0.02, "erba")
    b.box(0.15, 0.25, 0.02, 1.25, 0.7, 0.85, "rosso2")
    b.box(0.15, 0.25, 0.87, 1.33, 0.78, 0.05, "bianco")
    b.pyr(0.15, 0.25, 0.92, 1.25, 0.7, 0.28, "cotto")
    b.box(0.15, -0.2, 0.02, 0.7, 0.24, 0.06, "bianco")
    for i in range(4):
        b.cyl(-0.12 + i * 0.18, -0.26, 0.08, 0.03, 0.52, "bianco", n=8)
    b.box(0.15, -0.2, 0.6, 0.72, 0.26, 0.06, "bianco")
    b.poly_xz([(-0.21, 0.66), (0.51, 0.66), (0.15, 0.86)], -0.3, 0.05, "bianco")
    b.decal(0.15, -0.1, 0.08, 0.14, 0.36, "scuro")
    for x in (-0.3, 0.6):
        for z in (0.18, 0.55):
            b.decal(x, -0.1, z, 0.16, 0.22, "bianco")
            b.decal(x, -0.1, z + 0.02, 0.11, 0.18, "scuro", t=0.03)
    b.albero(-0.75, -0.05, 0.02, 1.7, "ombrello")          # il pino che fa la pigna
    b.albero(-0.9, 0.45, 0.02, 1.2, "ombrello")
    b.box(0.15, -0.5, 0.02, 0.2, 0.4, 0.01, "sabbia")


@modello
def stadio(b):
    b.box(0, 0, 0, 1.3, 0.8, 0.03, "erba")
    b.box(0, 0, 0.03, 0.012, 0.8, 0.003, "bianco")
    b.cyl(0, 0, 0.03, 0.1, 0.003, "bianco", n=12)
    b.cyl(0, 0, 0.031, 0.088, 0.003, "erba", n=12)
    for sy, lati in ((1, 4), (-1, 3)):
        for k in range(lati):
            m = "bianco" if k % 2 == 0 else "nero"
            b.box(0, sy * (0.47 + k * 0.09), 0, 1.5, 0.09, 0.08 + k * 0.09, m)
    for sx in (1, -1):
        for k in range(3):
            m = "nero" if k % 2 == 0 else "bianco"
            b.box(sx * (0.72 + k * 0.09), 0, 0, 0.09, 0.8, 0.08 + k * 0.09, m)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.cyl(sx * 0.98, sy * 0.72, 0, 0.018, 0.9, "metallo", n=4)
            b.box(sx * 0.95, sy * 0.7, 0.86, 0.14, 0.04, 0.1, "bianco")


@modello
def porta_maggiore(b):
    fiume(b, 0.0, 2.2, 0.9)
    b.box(-0.95, 0, 0, 0.3, 1.4, 0.3, "erba2")
    b.box(0.95, 0, 0, 0.3, 1.4, 0.3, "erba2")
    b.arch_wall(0, 0, 0, 1.7, 0.36, 0.42, [(-0.5, 0.4, 0.1), (0, 0.4, 0.1), (0.5, 0.4, 0.1)], "trav2")
    b.box(0, -0.17, 0.42, 1.7, 0.03, 0.05, "trav")
    b.box(0, 0.17, 0.42, 1.7, 0.03, 0.05, "trav")
    with b.at(-0.88, 0, 0.3, rot=90):                      # la porta, in testa al ponte
        b.arch_wall(0, 0, 0, 0.6, 0.22, 0.8, [(0, 0.3, 0.3)], "trav")
        b.merli(0, 0, 0.8, 0.6, 0.22, "trav", s=0.06)
    b.casa(0.95, 0.4, 0.3, 0.3, 0.4, 0.3, "trav")


@modello
def campo_parignano(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.015, "erba")
    b.casa(-0.65, 0.3, 0, 0.5, 0.45, 0.5, "rosa")
    b.casa(-0.1, 0.4, 0, 0.45, 0.4, 0.62, "bianco")
    b.casa(-0.5, -0.3, 0, 0.4, 0.35, 0.36, "trav2", axis="x")
    b.box(0.6, 0.3, 0, 0.6, 0.7, 0.7, "trav")              # chiesa del quartiere
    b.gable(0.6, 0.3, 0.7, 0.64, 0.74, 0.25, "cotto")
    b.finestra_arco(0.6, -0.05, 0, 0.14, 0.3)
    b.disco(0.6, -0.05, 0.55, 0.08, "vetro")
    b.campanile(0.98, 0.5, 0, 0.14, 1.1)
    b.box(0.2, -0.45, 0, 1.3, 0.2, 0.02, "asfalto")
    b.albero(0.1, -0.15)
    b.albero(0.9, -0.3, s=0.9)


@modello
def mozzano(b):
    b.collina(0.2, 0.9, 1.3, 1.1, "bosco", ry=0.6)
    fiume(b, -0.5, 2.2, 0.3)
    b.box(0, -0.25, 0, 2.2, 0.16, 0.03, "asfalto")         # la Salaria
    for i, (x, m) in enumerate([(-0.8, "trav"), (-0.4, "rosa"), (0.0, "trav2"), (0.4, "bianco"), (0.8, "trav")]):
        b.casa(x, 0.1 + (i % 2) * 0.08, 0, 0.32, 0.3, 0.32 + (i % 3) * 0.08, m)
    b.campanile(0.2, 0.42, 0, 0.14, 0.85)
    b.arch_wall(0.75, -0.5, 0, 0.12, 0.3, 0.1, [], "trav2")
    b.albero(-0.6, 0.5, 0.2, 1.0, "pino")
    b.albero(0.7, 0.55, 0.25, 1.1, "pino")


@modello
def castel_trosino(b):
    fiume(b, -0.55, 2.2, 0.25)
    b.roccia(0, 0.2, 0, 0.9, 0.95, "trav3")
    b.cyl(0, 0.15, 0, 0.68, 0.95, "trav3", n=7, r2=0.6)
    b.cyl(0, 0.15, 0.95, 0.6, 0.03, "erba", n=7)
    for x, y, m in [(-0.28, 0.0, "trav"), (0.05, -0.05, "trav2"), (0.32, 0.05, "trav"), (-0.1, 0.3, "trav2"), (0.25, 0.33, "trav")]:
        b.casa(x, y + 0.1, 0.98, 0.28, 0.26, 0.26, m)
    b.campanile(-0.3, 0.4, 0.98, 0.13, 0.6)
    with b.at(0.72, -0.2, 0):
        b.arch_wall(0, 0, 0, 0.3, 0.12, 0.4, [(0, 0.16, 0.14)], "trav2")
    b.albero(-0.85, -0.2, 0, 1.0)
    b.albero(0.9, 0.35, 0, 0.9)


@modello
def colle_san_marco(b):
    b.cyl(0, 0.05, 0, 1.0, 0.3, "pietra", n=9, r2=0.9)
    b.cyl(0, 0.05, 0.3, 0.9, 0.05, "erba", n=9)
    for x, y, s in [(-0.6, 0.3, 1.4), (-0.3, 0.5, 1.2), (0.45, 0.45, 1.5), (0.65, 0.1, 1.2), (-0.65, -0.15, 1.1), (0.2, 0.6, 1.1)]:
        b.albero(x, y, 0.35, s, "pino")
    b.box(0, -0.1, 0.35, 0.3, 0.2, 0.05, "trav")           # sacrario dei caduti
    b.box(0, -0.1, 0.4, 0.09, 0.09, 0.55, "trav")
    b.pyr(0, -0.1, 0.95, 0.09, 0.09, 0.1, "trav")
    b.bandiera(0.35, -0.2, 0.35, 0.6, "verde", "rosso")


@modello
def eremo_san_marco(b):
    b.box(0, 0.4, 0, 1.9, 0.7, 2.0, "pietra")
    b.roccia(-0.7, 0.2, 0, 0.5, 2.2, "pietra")
    b.roccia(0.75, 0.25, 0, 0.5, 2.6, "pietra2")
    b.roccia(0.1, 0.5, 1.4, 0.9, 1.6, "pietra")
    b.box(0, 0.0, 0.75, 0.75, 0.16, 0.85, "trav")
    b.box(0, 0.0, 1.6, 0.8, 0.2, 0.04, "trav2")
    b.finestra_arco(0, -0.08, 0.75, 0.13, 0.26)
    for z in (1.1, 1.36):
        b.bifora(-0.2, -0.08, z, 0.2, 0.16)
        b.bifora(0.2, -0.08, z, 0.2, 0.16)
    for k in range(6):                                     # la scalinata
        b.box(-0.05 - k * 0.02, -0.14 - k * 0.07, 0, 0.3, 0.08, 0.75 - k * 0.125, "trav3")
    b.albero(-0.8, -0.45, 0, 1.1)
    b.albero(0.7, -0.4, 0, 1.0)
    b.albero(0.35, -0.55, 0, 0.8)


# ------------------------------------------------------------- ponti e porte
@modello
def ponte_solesta(b):
    b.box(0, 0, 0, 0.9, 1.4, 0.025, "acqua")
    for sx in (-1, 1):
        b.box(sx * 0.82, 0, 0, 0.56, 1.4, 0.55, "pietra")
        b.box(sx * 0.82, 0, 0.55, 0.56, 1.4, 0.03, "erba2")
    b.arch_wall(0, 0, 0, 1.7, 0.34, 0.9, [(0, 1.0, 0.25)], "trav2", seg=10)
    b.box(0, -0.16, 0.9, 1.7, 0.03, 0.06, "trav")
    b.box(0, 0.16, 0.9, 1.7, 0.03, 0.06, "trav")
    with b.at(0.85, 0, 0.58, rot=90):                      # Porta Solesta'
        b.arch_wall(0, 0, 0, 0.5, 0.2, 0.75, [(0, 0.26, 0.3)], "trav")
        b.merli(0, 0, 0.75, 0.5, 0.2, "trav", s=0.06)
    b.casa(-0.85, 0.42, 0.58, 0.32, 0.3, 0.3, "trav")
    b.albero(-0.9, -0.4, 0.58, 0.9)


@modello
def ponte_cecco(b):
    b.box(0, 0, 0, 1.3, 1.4, 0.025, "acqua")
    for sx in (-1, 1):
        b.box(sx * 0.85, 0, 0, 0.5, 1.4, 0.4, "erba2")
    b.arch_wall(0, 0, 0, 1.9, 0.3, 0.8, [(-0.28, 0.85, 0.2), (0.55, 0.36, 0.3)], "trav3", seg=10)
    b.box(0, -0.14, 0.8, 1.9, 0.03, 0.06, "trav2")
    b.box(0, 0.14, 0.8, 1.9, 0.03, 0.06, "trav2")
    b.merli(0, 0, 0.86, 1.9, 0.3, "trav2", s=0.05, lati="ns")
    with b.at(-0.85, 0, 0.8, rot=90):
        b.arch_wall(0, 0, 0, 0.42, 0.18, 0.5, [(0, 0.2, 0.2)], "trav2")
        b.merli(0, 0, 0.5, 0.42, 0.18, "trav2", s=0.05)


@modello
def porta_tufilla(b):
    fiume(b, 0.55, 2.2, 0.3)
    b.box(0, -0.2, 0, 0.4, 1.0, 0.012, "pietra")
    b.arch_wall(0, 0.1, 0, 0.8, 0.5, 0.85, [(0, 0.42, 0.3)], "trav2")
    b.box(0, 0.1, 0.85, 0.86, 0.56, 0.04, "trav")
    b.box(0, 0.1, 0.89, 0.8, 0.5, 0.35, "trav")           # loggetta
    b.finestre(-0.36, 0.36, -0.15, 0.95, 4, 0.11, 0.22, arco=True)
    b.gable(0, 0.1, 1.24, 0.88, 0.58, 0.2, "cotto", axis="x")
    for sx in (-1, 1):
        b.box(sx * 0.75, 0.15, 0, 0.7, 0.2, 0.55, "trav3")
        b.merli(sx * 0.75, 0.15, 0.55, 0.7, 0.2, "trav3", s=0.06, lati="ns")
    b.albero(0.8, -0.35, 0, 0.9)


@modello
def porta_gemina(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.012, "erba")
    for cx in (-0.33, 0.33):
        b.box(cx, -0.1, 0.012, 0.36, 1.2, 0.008, "pietra")  # il basolato della Salaria
    b.arch_wall(0, 0.1, 0, 1.5, 0.4, 0.95, [(-0.33, 0.42, 0.42), (0.33, 0.42, 0.42)], "trav3", seg=8)
    for x, w, h in [(-0.62, 0.22, 0.14), (-0.35, 0.2, 0.07), (0.1, 0.3, 0.1), (0.55, 0.3, 0.2)]:
        b.box(x, 0.1, 0.95, w, 0.4, h, "trav3")            # il coronamento, in rovina
    b.box(-0.95, 0.15, 0, 0.4, 0.3, 0.5, "pietra")
    b.box(0.98, 0.15, 0, 0.3, 0.3, 0.3, "pietra")
    b.albero(0.9, -0.4, 0, 1.0, "cipresso")


# ------------------------------------------------------------ centro storico
@modello
def tempietto_rosso(b):
    b.cyl(0, 0.1, 0, 0.62, 0.05, "trav", n=8)
    b.cyl(0, 0.1, 0.05, 0.48, 0.85, "rosso2", n=8)
    b.cyl(0, 0.1, 0.9, 0.53, 0.06, "trav", n=8)
    b.cono(0, 0.1, 0.96, 0.52, 0.32, "cotto", n=8)
    b.cyl(0, 0.1, 1.22, 0.09, 0.14, "trav", n=8)
    b.cono(0, 0.1, 1.36, 0.11, 0.12, "cotto", n=8)
    b.decal(0, -0.345, 0.05, 0.22, 0.5, "trav")
    b.finestra_arco(0, -0.35, 0.05, 0.15, 0.44, t=0.03)
    b.disco(0, -0.345, 0.7, 0.07, "scuro")
    b.albero(-0.8, 0.3, 0, 1.0)
    b.albero(0.8, -0.2, 0, 0.9, "cipresso")


@modello
def meletti(b):
    b.box(0, 0.3, 0, 1.8, 0.7, 1.15, "rosa")
    b.arcata(0, -0.14, 0, 1.8, 0.2, 0.5, 5, "trav", pil=0.25, imposta=0.45)
    b.box(0, -0.14, 0.5, 1.84, 0.24, 0.04, "bianco")
    for x in (-0.72, -0.36, 0, 0.36, 0.72):
        b.decal(x, -0.05, 0.64, 0.19, 0.32, "bianco")
        b.decal(x, -0.05, 0.66, 0.13, 0.26, "scuro", t=0.03)
    b.box(0, 0.3, 1.15, 1.88, 0.78, 0.05, "bianco")
    b.merli(0, 0.3, 1.2, 1.84, 0.74, "bianco", s=0.04)
    b.box(0, -0.25, 0.56, 0.7, 0.03, 0.09, "oro")          # l'insegna
    for x in (-0.55, 0.0, 0.55):                           # i tavolini in piazza
        b.cyl(x, -0.5, 0, 0.012, 0.13, "metallo", n=4)
        b.cyl(x, -0.5, 0.13, 0.09, 0.015, "bianco", n=8)


@modello
def loggia_mercanti(b):
    b.box(0, 0.42, 0, 2.0, 0.4, 1.55, "trav2")             # il fianco di San Francesco
    for x in (-0.6, 0, 0.6):
        b.finestra_arco(x, 0.22, 0.95, 0.12, 0.42)
    b.box(0, -0.08, 0, 1.9, 0.62, 0.05, "trav")
    b.arcata(0, -0.33, 0.05, 1.8, 0.1, 0.72, 5, "trav", pil=0.2, imposta=0.5)
    for sx in (-1, 1):
        b.arch_wall(sx * 0.85, -0.05, 0.05, 0.1, 0.5, 0.72, [], "trav")
    b.box(0, -0.06, 0.77, 1.9, 0.66, 0.05, "trav")
    b.merli(0, -0.06, 0.82, 1.9, 0.66, "trav", s=0.05, lati="sew")
    for x in (-0.5, 0.5):                                  # banchi dei mercanti
        b.box(x, -0.08, 0.05, 0.3, 0.14, 0.12, "legno")
        b.box(x, -0.08, 0.17, 0.1, 0.1, 0.05, "oro")


@modello
def chiostro(b):
    b.box(0, 0, 0, 1.9, 1.4, 0.02, "trav")
    b.box(0, 0, 0.02, 1.0, 0.75, 0.01, "erba")
    W, D, h = 1.6, 1.2, 0.5
    b.arcata(0, -D / 2, 0.02, W, 0.07, h, 5, "trav", pil=0.2)
    b.arcata(0, D / 2, 0.02, W, 0.07, h + 0.25, 5, "trav2", pil=0.2, imposta=0.33)
    for sx in (-1, 1):
        with b.at(sx * W / 2, 0, 0.02, rot=90):
            b.arcata(0, 0, 0, D, 0.07, h, 4, "trav", pil=0.2)
    b.box(0, -D / 2 + 0.12, h + 0.02, W + 0.1, 0.3, 0.04, "cotto")
    b.box(0, D / 2 - 0.12, h + 0.27, W + 0.1, 0.3, 0.04, "cotto")
    for sx in (-1, 1):
        b.box(sx * (W / 2 - 0.12), 0, h + 0.02, 0.3, D - 0.4, 0.04, "cotto")
    b.cyl(0, 0, 0.03, 0.14, 0.16, "trav2", n=8)            # il pozzo
    b.cyl(0, 0, 0.14, 0.1, 0.06, "scuro", n=8)
    for sx in (-1, 1):
        b.box(sx * 0.13, 0, 0.19, 0.025, 0.025, 0.26, "metallo")
    b.box(0, 0, 0.45, 0.3, 0.025, 0.025, "metallo")
    b.box(0, 0, 0.3, 0.05, 0.05, 0.06, "legno")


@modello
def rua_stelle(b):
    b.box(0, 0, 0, 0.3, 1.4, 0.015, "pietra")
    for sx, w, h, m in ((-1, 0.8, 1.45, "trav2"), (1, 0.8, 1.25, "trav")):
        x = sx * (0.15 + w / 2)
        b.box(x, 0.05, 0, w, 1.2, h, m)
        b.gable(x, 0.05, h, w + 0.06, 1.26, 0.22, "cotto")
        for z in (0.5, 0.9):
            b.finestre(x - w / 2, x + w / 2, -0.55, z, 2, 0.11, 0.17)
        b.decal(x - sx * 0.2, -0.55, 0, 0.13, 0.28, "legno")
    b.arch_wall(0, -0.2, 0.75, 0.32, 0.25, 0.3, [(0, 0.26, 0.02)], "trav3")
    b.arch_wall(0, 0.35, 0.6, 0.32, 0.2, 0.3, [(0, 0.26, 0.02)], "trav2")
    for x, z, r in ((-0.55, 2.0, 0.13), (0.0, 1.75, 0.16), (0.5, 1.95, 0.11), (0.85, 1.65, 0.08), (-0.9, 1.7, 0.07)):
        b.cyl(x, -0.3, 1.2, 0.006, z - 1.2, "metallo", n=3)
        b.stella(x, -0.3, z, r, "oro", t=0.03)


@modello
def torri_gemelle(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.012, "pietra")
    for x, h in ((-0.75, 2.1), (-0.35, 1.9)):
        b.box(x, 0.3, 0, 0.26, 0.26, h, "trav2")
        b.box(x, 0.3, h, 0.3, 0.3, 0.04, "trav")
        for z in (0.6, 1.1, 1.6):
            b.decal(x, 0.17, z, 0.04, 0.14, "scuro")
        b.decal(x, 0.17, 0, 0.1, 0.22, "scuro")
    b.casa(-0.55, 0.32, 0, 0.16, 0.24, 0.6, "trav", fin=False)
    b.box(0.5, 0.25, 0, 0.8, 0.9, 0.85, "trav2")           # Sant'Agostino
    b.gable(0.5, 0.25, 0.85, 0.84, 0.94, 0.26, "cotto")
    b.box(0.5, -0.22, 0, 0.86, 0.06, 1.0, "trav")
    b.poly_xz([(0.07, 1.0), (0.93, 1.0), (0.5, 1.2)], -0.22, 0.06, "trav")
    b.finestra_arco(0.5, -0.25, 0, 0.18, 0.4)
    b.disco(0.5, -0.25, 0.72, 0.1, "vetro")
    b.campanile(1.0, 0.6, 0, 0.16, 1.2)


@modello
def torre_ercolani(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.012, "pietra")
    b.box(-0.45, 0.25, 0, 0.36, 0.36, 2.55, "trav2")
    b.box(-0.45, 0.25, 2.55, 0.42, 0.42, 0.05, "trav")
    b.box(-0.45, 0.25, 2.6, 0.3, 0.3, 0.12, "trav2")
    for z in (0.7, 1.2, 1.7, 2.2):
        b.decal(-0.45, 0.07, z, 0.05, 0.16, "scuro")
    b.poly_xz([(-0.55, 0.0), (-0.35, 0.0), (-0.35, 0.3), (-0.45, 0.4), (-0.55, 0.3)], 0.07, 0.03, "scuro")
    b.box(0.3, 0.25, 0, 1.0, 0.55, 0.85, "trav")           # il palazzetto
    b.gable(0.3, 0.25, 0.85, 1.05, 0.6, 0.18, "cotto", axis="x")
    b.poly_xz([(0.0, 0.0), (0.22, 0.0), (0.22, 0.28), (0.11, 0.4), (0.0, 0.28)], -0.02, 0.03, "scuro")
    for x in (0.1, 0.45, 0.68):
        b.bifora(x, -0.025, 0.5, 0.2, 0.2)
    b.decal(0.55, -0.025, 0.05, 0.14, 0.2, "scuro")


@modello
def piazza_ventidio(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.015, "trav")
    b.box(-0.2, 0.35, 0, 0.95, 0.7, 0.8, "trav2")
    b.gable(-0.2, 0.35, 0.8, 1.0, 0.74, 0.22, "cotto")
    b.box(-0.2, -0.02, 0, 1.1, 0.08, 1.2, "trav")          # facciata a schermo
    n, x0, z0, s = 8, -0.68, 0.42, 0.12                     # i riquadri della facciata
    for i in range(n + 1):
        b.decal(x0 + i * s, -0.06, z0, 0.012, n * s * 0.75, "trav3")
    for j in range(7):
        b.decal(-0.2, -0.06, z0 + j * s, n * s, 0.012, "trav3")
    b.decal(-0.2, -0.06, 0, 0.3, 0.38, "trav2")
    b.finestra_arco(-0.2, -0.065, 0, 0.18, 0.34, t=0.03)
    b.campanile(0.6, 0.4, 0, 0.26, 1.55, ch=0.3)
    b.bifora(0.6, 0.27, 0.7, 0.16, 0.2)
    b.albero(0.85, -0.35, 0, 0.9)
    b.cyl(-0.85, -0.4, 0, 0.1, 0.06, "trav2", n=8)


@modello
def teatro_ventidio(b):
    b.box(0, 0.3, 0, 1.5, 0.8, 0.95, "trav2")
    b.box(0, 0.5, 0.95, 1.1, 0.4, 0.35, "trav2")
    b.gable(0, 0.5, 1.3, 1.14, 0.44, 0.14, "cotto", axis="x")
    b.box(0, 0.1, 0.95, 1.54, 0.44, 0.04, "trav")
    for k in range(3):
        b.box(0, -0.25 - k * 0.03, 0, 1.3 + k * 0.08, 0.3, 0.09 - k * 0.03, "trav")
    for i in range(6):
        b.cyl(-0.5 + i * 0.2, -0.3, 0.09, 0.035, 0.5, "trav", n=8)
    b.box(0, -0.27, 0.59, 1.2, 0.2, 0.07, "trav")
    b.poly_xz([(-0.62, 0.66), (0.62, 0.66), (0, 0.9)], -0.27, 0.2, "trav")
    for x in (-0.4, 0, 0.4):
        b.finestra_arco(x, -0.1, 0.09, 0.12, 0.3)
    b.bandiera(-0.7, -0.1, 0.95, 0.4, "rosso")
    b.bandiera(0.62, -0.1, 0.95, 0.4, "verde")


@modello
def piazza_arringo(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.02, "trav_lucido")
    b.box(0, 0.5, 0.02, 2.0, 0.35, 0.7, "trav2")           # il fronte dei palazzi
    b.arcata(0, 0.31, 0.02, 2.0, 0.05, 0.3, 9, "trav", pil=0.25)
    b.finestre(-1.0, 1.0, 0.32, 0.42, 9, 0.09, 0.18)
    b.box(0, 0.5, 0.72, 2.04, 0.4, 0.04, "trav")
    b.pyr(0, 0.5, 0.76, 2.0, 0.35, 0.14, "cotto")
    for x in (-0.5, 0.5):                                  # le due fontane
        b.cyl(x, -0.2, 0.02, 0.24, 0.07, "trav2", n=10)
        b.cyl(x, -0.2, 0.08, 0.2, 0.015, "acqua", n=10)
        b.cyl(x, -0.2, 0.08, 0.035, 0.18, "trav", n=6)
        b.cyl(x, -0.2, 0.26, 0.1, 0.03, "bronzo", n=8, r2=0.13)
        b.sfera(x, -0.2, 0.33, 0.04, "bronzo")
    b.cyl(0, -0.45, 0.02, 0.012, 0.3, "metallo", n=4)
    b.sfera(0, -0.45, 0.34, 0.035, "bianco")


@modello
def cattedrale(b):
    b.box(0, 0.35, 0, 0.9, 0.9, 0.85, "trav2")
    b.gable(0, 0.35, 0.85, 0.94, 0.94, 0.25, "cotto")
    b.cyl(0, 0.55, 0.95, 0.28, 0.25, "trav2", n=8)         # tiburio e cupola
    b.cono(0, 0.55, 1.2, 0.3, 0.22, "cotto", n=8)
    b.cyl(0, 0.55, 1.38, 0.05, 0.1, "trav", n=6)
    b.campanile(-0.62, 0.2, 0, 0.3, 1.35, ch=0.4)          # le due torri
    b.box(0.62, 0.2, 0, 0.3, 0.3, 1.15, "trav2")
    b.finestra_arco(0.62, 0.05, 0.8, 0.13, 0.22)
    b.box(0.62, 0.2, 1.15, 0.34, 0.34, 0.04, "trav")
    b.box(0, -0.15, 0, 1.3, 0.12, 1.0, "trav")             # la facciata rettangolare
    for x in (-0.5, -0.2, 0.2, 0.5):
        b.cyl(x, -0.26, 0.06, 0.05, 0.72, "trav", n=8)
    b.box(0, -0.24, 0, 1.3, 0.18, 0.06, "trav2")
    b.box(0, -0.24, 0.78, 1.34, 0.2, 0.09, "trav")
    b.finestra_arco(0, -0.21, 0.06, 0.2, 0.46)
    for x in (-0.35, 0.35):
        b.finestra_arco(x, -0.21, 0.28, 0.1, 0.24, "trav3")
    for i in range(12):
        b.box(-0.6 + i * 0.109, -0.2, 1.0, 0.03, 0.03, 0.08, "trav")
    b.box(0, -0.2, 1.08, 1.3, 0.04, 0.02, "trav")


@modello
def battistero(b):
    b.cyl(0, 0.1, 0, 0.75, 0.04, "trav", n=8)
    b.box(0, 0.1, 0.04, 0.85, 0.85, 0.62, "trav")
    b.box(0, 0.1, 0.66, 0.9, 0.9, 0.04, "trav2")
    b.cyl(0, 0.1, 0.7, 0.44, 0.38, "trav2", n=8)
    for a in range(8):
        with b.at(0, 0.1, 0.76, rot=a * 45):
            b.finestre(-0.16, 0.16, -0.41, 0, 3, 0.06, 0.2, "trav3", arco=True)
    b.cyl(0, 0.1, 1.08, 0.48, 0.04, "trav", n=8)
    b.cono(0, 0.1, 1.12, 0.47, 0.2, "cotto", n=8)
    b.cyl(0, 0.1, 1.28, 0.06, 0.1, "trav", n=6)
    b.cono(0, 0.1, 1.38, 0.075, 0.08, "cotto", n=6)
    b.finestra_arco(0, -0.33, 0.04, 0.2, 0.42)
    b.decal(0, -0.33, 0.5, 0.3, 0.03, "trav2")


@modello
def palazzo_arengo(b):
    b.box(0, 0.28, 0, 2.0, 0.75, 1.1, "trav")
    b.arcata(0, -0.14, 0, 2.0, 0.12, 0.42, 7, "trav2", pil=0.3, imposta=0.42)
    b.box(0, -0.14, 0.42, 2.04, 0.16, 0.04, "trav2")
    for i in range(7):
        x = -0.857 + i * 0.2857
        b.decal(x, -0.095, 0.56, 0.16, 0.34, "trav2")
        b.decal(x, -0.095, 0.58, 0.1, 0.24, "scuro", t=0.03)
        b.poly_xz([(x - 0.09, 0.9), (x + 0.09, 0.9), (x, 0.96)], -0.105, 0.02, "trav2")
    b.box(0, -0.16, 0.5, 0.5, 0.1, 0.025, "trav2")         # il balcone
    b.box(0, 0.28, 1.1, 2.06, 0.82, 0.05, "trav2")
    b.pyr(0, 0.28, 1.15, 2.0, 0.75, 0.2, "cotto")
    b.bandiera(-0.12, -0.2, 0.52, 0.5, "verde", "bianco")
    b.bandiera(0.1, -0.2, 0.52, 0.5, "blu", "giallo")


@modello
def san_francesco(b, portale=True):
    b.box(0, 0.05, 0, 0.85, 1.2, 1.2, "trav2")
    b.gable(0, 0.05, 1.2, 0.9, 1.24, 0.3, "cotto")
    b.box(0, -0.58, 0, 0.92, 0.08, 1.5, "trav")            # facciata
    b.box(0, -0.58, 1.5, 0.98, 0.12, 0.04, "trav2")
    b.finestra_arco(0, -0.62, 0, 0.22, 0.5)
    b.decal(0, -0.62, 0.5, 0.36, 0.2, "trav2")
    for x in (-0.3, 0.3):
        b.finestra_arco(x, -0.62, 0, 0.1, 0.26)
    b.disco(0, -0.62, 1.05, 0.14, "vetro", n=12)
    b.disco(0, -0.625, 1.05, 0.06, "trav", n=8, t=0.03)
    for x in (-0.36, 0.36):                                # le torri esagonali dell'abside
        b.cyl(x, 0.72, 0, 0.11, 1.95, "trav2", n=6)
        b.cyl(x, 0.72, 1.95, 0.13, 0.04, "trav", n=6)
        b.cono(x, 0.72, 1.99, 0.11, 0.5, "pietra", n=6)
    b.cyl(0, 0.75, 0, 0.3, 1.0, "trav2", n=8)              # abside
    b.cono(0, 0.75, 1.0, 0.3, 0.15, "cotto", n=8)
    b.cyl(0, 0.35, 1.3, 0.26, 0.22, "trav2", n=8)          # cupola
    b.sfera(0, 0.35, 1.52, 0.25, "cotto", sz=0.8, sub=2)
    b.cyl(0, 0.35, 1.7, 0.04, 0.1, "trav", n=6)
    for y in (-0.25, 0.1, 0.4):
        with b.at(0.425, y, 0.55, rot=90):
            b.finestra_arco(0, 0, 0, 0.09, 0.42)
    if portale:                                            # monumento a Giulio II sul fianco
        with b.at(0.43, -0.25, 0, rot=90):
            b.box(0, 0.0, 0, 0.26, 0.08, 0.5, "trav")
            b.finestra_arco(0, -0.04, 0, 0.12, 0.28)
            b.poly_xz([(-0.15, 0.5), (0.15, 0.5), (0, 0.6)], 0.0, 0.08, "trav")


@modello
def palazzo_capitani(b):
    b.box(0, 0.25, 0, 1.8, 0.75, 1.0, "trav2")
    b.box(0, 0.25, 1.0, 1.86, 0.81, 0.04, "trav")
    b.merli(0, 0.25, 1.04, 1.8, 0.75, "trav2", s=0.06)
    b.box(0, 0.2, 1.0, 0.44, 0.44, 0.95, "trav2")          # la torre
    b.box(0, 0.2, 1.95, 0.52, 0.52, 0.05, "trav")
    b.merli(0, 0.2, 2.0, 0.52, 0.52, "trav", s=0.07)
    b.finestra_arco(0, -0.02, 1.55, 0.14, 0.26)
    b.disco(0, -0.02, 1.3, 0.1, "bianco", n=12)            # l'orologio
    b.decal(0, -0.045, 1.3, 0.012, 0.07, "nero")
    b.decal(0, -0.125, 0, 0.44, 0.9, "trav")               # il portale
    b.finestra_arco(0, -0.13, 0, 0.24, 0.45, t=0.03)
    b.decal(0, -0.13, 0.52, 0.2, 0.3, "trav3", t=0.03)
    b.cyl(0, -0.17, 0.56, 0.035, 0.16, "bronzo", n=6)      # la statua di Paolo III
    b.sfera(0, -0.17, 0.75, 0.035, "bronzo")
    for sx in (-1, 1):
        for i in range(3):
            x = sx * (0.36 + i * 0.24)
            b.finestra_arco(x, -0.125, 0.05, 0.14, 0.3)
            b.decal(x, -0.125, 0.55, 0.14, 0.26, "trav")
            b.decal(x, -0.125, 0.57, 0.09, 0.2, "scuro", t=0.03)


@modello
def sant_emidio_grotte(b):
    b.roccia(0.05, 0.6, 0, 0.72, 2.3, "pietra")
    b.roccia(-0.75, 0.55, 0, 0.42, 1.5, "pietra2")
    b.roccia(0.8, 0.6, 0, 0.4, 1.2, "pietra2")
    b.sfera(0.1, 0.65, 1.38, 0.5, "erba2", sz=0.35, jitter=0.1)
    b.box(0, -0.03, 0, 1.15, 0.18, 1.1, "trav")
    for x in (-0.5, -0.24, 0.24, 0.5):
        b.box(x, -0.14, 0, 0.07, 0.05, 1.0, "trav2")
    b.box(0, -0.12, 1.0, 1.2, 0.1, 0.06, "trav2")
    b.disco(0, -0.05, 1.1, 0.42, "trav", n=16, t=0.14, a0=0, a1=180)
    b.finestra_arco(0, -0.125, 0, 0.24, 0.5)
    b.decal(0, -0.125, 0.62, 0.2, 0.22, "scuro")
    b.disco(0, -0.125, 1.22, 0.09, "scuro")
    for k in range(3):
        b.box(0, -0.25 - k * 0.07, 0, 0.7 + k * 0.14, 0.08, 0.09 - k * 0.03, "trav3")
    b.albero(0.85, 0.0, 0, 1.1)
    b.albero(-0.9, -0.3, 0, 0.9, "cipresso")


@modello
def teatro_romano(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.015, "erba")
    for k in range(5):                                     # la cavea
        r0, r1 = 0.28 + k * 0.14, 0.42 + k * 0.14
        pts = [(r1 * math.cos(math.radians(a)), r1 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
        pts += [(r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a))) for a in range(180, -1, -15)]
        with b.at(0, -0.25, 0):
            b.poly_xy(pts, 0, 0.07 + k * 0.08, "trav3" if k % 2 else "trav2")
    b.cyl(0, -0.25, 0.015, 0.28, 0.01, "sabbia", n=12)
    b.box(-0.45, -0.42, 0, 0.5, 0.08, 0.2, "trav3")        # resti della scena
    b.box(0.4, -0.42, 0, 0.6, 0.08, 0.12, "trav3")
    b.cyl(0.85, -0.5, 0, 0.04, 0.3, "trav", n=8)
    b.cyl(-0.9, -0.5, 0, 0.04, 0.16, "trav", n=8)
    b.albero(-0.9, 0.5, 0, 0.9)
    b.albero(0.92, 0.5, 0, 1.0, "cipresso")


@modello
def fortezza_pia(b):
    b.collina(0, 0.1, 1.05, 0.75, ry=0.72)
    b.cyl(0, 0.1, 0.55, 0.55, 0.42, "trav3", n=5)
    for a in range(5):
        ang = math.radians(90 + a * 72)
        b.cyl(0.55 * math.cos(ang), 0.1 + 0.55 * math.sin(ang), 0.5, 0.14, 0.55, "trav2", n=6)
    b.box(0, 0.15, 0.95, 0.3, 0.3, 0.4, "trav2")
    b.merli(0, 0.15, 1.35, 0.3, 0.3, "trav2", s=0.06)
    b.finestra_arco(0, -0.345, 0.6, 0.1, 0.2)
    b.bandiera(0, 0.15, 1.35, 0.4, "rosso", "giallo")
    b.albero(-0.8, -0.2, 0.2, 0.9)
    b.albero(0.8, -0.25, 0.2, 0.8)
    b.albero(0.75, 0.4, 0.25, 0.9, "pino")


@modello
def annunziata(b):
    b.collina(0, 0.15, 1.05, 0.6, "erba", ry=0.75)
    b.box(0.1, 0.25, 0.45, 1.0, 0.4, 0.45, "trav")         # l'ex convento
    b.gable(0.1, 0.25, 0.9, 1.04, 0.44, 0.14, "cotto", axis="x")
    b.finestre(-0.4, 0.6, 0.05, 0.52, 6, 0.08, 0.18, arco=True)
    b.box(-0.5, 0.2, 0.45, 0.36, 0.5, 0.6, "trav2")        # la chiesa
    b.gable(-0.5, 0.2, 1.05, 0.4, 0.54, 0.14, "cotto")
    b.finestra_arco(-0.5, -0.05, 0.47, 0.1, 0.24)
    b.box(-0.5, -0.02, 1.05, 0.2, 0.05, 0.22, "trav2")     # campanile a vela
    b.finestra_arco(-0.5, -0.045, 1.08, 0.08, 0.13)
    for x, y, z, s, t in [(-0.85, -0.2, 0.2, 1.1, "tondo"), (0.8, -0.15, 0.22, 1.2, "tondo"), (0.5, -0.4, 0.15, 1.0, "pino"),
                          (-0.4, -0.45, 0.15, 0.9, "tondo"), (0.85, 0.4, 0.2, 1.1, "cipresso"), (0.05, -0.35, 0.3, 0.8, "cipresso")]:
        b.albero(x, y, z, s, t)


@modello
def cartiera(b):
    b.box(0, -0.5, 0, 2.2, 0.35, 0.025, "acqua")
    b.box(-0.3, 0.2, 0, 1.3, 0.6, 0.75, "trav2")
    b.gable(-0.3, 0.2, 0.75, 1.36, 0.66, 0.2, "cotto", axis="x")
    b.box(0.65, 0.3, 0, 0.6, 0.5, 0.5, "trav3")
    b.gable(0.65, 0.3, 0.5, 0.64, 0.54, 0.16, "cotto")
    b.finestre(-0.9, 0.3, -0.1, 0.45, 5, 0.09, 0.16)
    b.finestre(-0.9, 0.3, -0.1, 0.12, 3, 0.16, 0.2, arco=True)
    with b.at(0.65, -0.12, 0.22, rx=90):                   # la ruota del mulino
        b.cyl(0, 0, 0, 0.22, 0.06, "legno", n=10)
        b.cyl(0, 0, -0.01, 0.15, 0.08, "scuro", n=10)
    b.box(0.65, -0.3, 0, 0.14, 0.3, 0.04, "acqua")
    for i in range(3):                                     # risme di carta
        b.box(-1.0 + i * 0.02, -0.25, i * 0.035, 0.16, 0.12, 0.03, "bianco")


@modello
def forte_malatesta(b):
    b.box(0, -0.55, 0, 2.2, 0.28, 0.025, "acqua")
    b.cyl(0, 0.1, 0, 0.72, 0.6, "trav3", n=6)
    for a in range(6):
        ang = math.radians(a * 60)
        with b.at(0.66 * math.cos(ang), 0.1 + 0.66 * math.sin(ang), 0.6):
            b.box(0, 0, 0, 0.09, 0.09, 0.1, "trav3")
    b.cyl(-0.68, 0.2, 0, 0.24, 0.72, "trav2", n=8)
    b.box(0.62, 0.3, 0, 0.36, 0.4, 0.8, "trav2")
    b.merli(0.62, 0.3, 0.8, 0.36, 0.4, "trav2", s=0.06)
    b.cyl(0, 0.15, 0.6, 0.34, 0.32, "trav2", n=12)         # il corpo centrale
    b.cono(0, 0.15, 0.92, 0.37, 0.16, "cotto", n=12)
    b.finestra_arco(0, -0.525, 0, 0.16, 0.3)
    for x in (-0.22, 0.22):                                # le inferriate
        b.decal(x, -0.525, 0.32, 0.12, 0.14, "scuro")
        for k in (-1, 0, 1):
            b.box(x + k * 0.035, -0.55, 0.32, 0.01, 0.01, 0.14, "metallo")


@modello
def squarcia(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.02, "sabbia")
    for x in (-0.5, 0.5):                                  # l'otto del percorso
        b.cyl(x, -0.1, 0.02, 0.3, 0.012, "erba", n=14)
    for k in range(3):                                     # le tribune
        b.box(0, 0.48 + k * 0.08, 0, 1.9, 0.08, 0.1 + k * 0.09, "trav2")
    for i, m in enumerate(["blu", "rosso", "giallo", "nero", "bianco", "verde"]):
        b.bandiera(-0.8 + i * 0.32, 0.66, 0.28, 0.45, m)
    b.cyl(0, -0.1, 0.02, 0.02, 0.4, "legno", n=5)          # il Moro
    b.box(0, -0.1, 0.42, 0.14, 0.07, 0.18, "notte")
    b.sfera(0, -0.1, 0.66, 0.055, "legno")
    b.box(0.12, -0.14, 0.44, 0.12, 0.02, 0.14, "oro")
    with b.at(-0.6, -0.42, 0.02, rot=-70):                 # il cavaliere
        b.box(0, 0, 0.14, 0.1, 0.3, 0.1, "legno")
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box(sx * 0.035, sy * 0.11, 0, 0.025, 0.03, 0.15, "legno")
        with b.at(0, -0.14, 0.22, rx=35):
            b.box(0, 0, 0, 0.06, 0.07, 0.16, "legno")
        b.box(0, -0.23, 0.33, 0.05, 0.12, 0.05, "legno")
        b.box(0, 0.02, 0.24, 0.08, 0.08, 0.14, "rosso")
        b.sfera(0, 0.02, 0.42, 0.04, "metallo")
        with b.at(0.06, -0.05, 0.3, rx=80):
            b.cyl(0, 0, 0, 0.008, 0.5, "bianco", n=4)


@modello
def dito_diavolo(b):
    b.box(0, 0, 0, 2.1, 1.4, 0.015, "pietra2")
    b.roccia(-0.6, 0.3, 0, 0.5, 0.9, "pietra")
    b.roccia(0.7, 0.35, 0, 0.45, 0.7, "pietra2")
    z, r = 0.0, 0.3
    for k in range(6):                                     # il pinnacolo
        h = 0.36
        b.cyl(0.03 * math.sin(k * 2.1), 0.15 + 0.03 * math.cos(k * 1.3), z, r, h, "pietra" if k % 2 else "trav3", n=6,
              r2=r * 0.86, a0=k * 0.5)
        z += h * 0.93
        r *= 0.86
    b.cono(0, 0.15, z, r, 0.2, "pietra", n=5)
    for sx in (-1, 1):                                     # le corna
        with b.at(sx * 0.06, 0.15, z + 0.08, ry=sx * 30):
            b.cono(0, 0, 0, 0.03, 0.14, "rosso", n=5)
    b.sfera(0.55, -0.35, 0.11, 0.1, "bianco", sub=2)       # teschio
    b.box(0.55, -0.36, 0.0, 0.1, 0.1, 0.06, "bianco")
    for sx in (-1, 1):
        b.sfera(0.55 + sx * 0.04, -0.44, 0.12, 0.025, "nero")
    b.cyl(-0.6, -0.35, 0, 0.025, 0.5, "legno", n=5)        # albero secco
    with b.at(-0.6, -0.35, 0.3, ry=40):
        b.cyl(0, 0, 0, 0.015, 0.25, "legno", n=4)
    with b.at(-0.6, -0.35, 0.4, ry=-50):
        b.cyl(0, 0, 0, 0.012, 0.2, "legno", n=4)


# ------------------------------------------------------------------ piazza
@modello
def piazza_popolo(b):
    """Il diorama centrale: circa 16 x 11 unita'."""
    W, D = 16.2, 11.6
    b.box(0, 0, 0, W, D, 0.06, "trav_lucido")
    for i in range(-7, 8):                                 # le fasce del selciato
        b.box(i * 1.0, -0.6, 0.06, 0.05, D - 2.6, 0.004, "trav3")
    for j in range(-3, 4):
        b.box(0, -0.6 + j * 1.2, 0.06, W - 1.0, 0.05, 0.004, "trav3")
    with b.at(-0.6, 3.5, 0.06, s=2.2):                     # San Francesco chiude il lato nord
        san_francesco(b, portale=False)
    with b.at(-6.0, -0.2, 0.06, rot=90, s=2.4):           # Palazzo dei Capitani a ovest
        palazzo_capitani(b)
    with b.at(-6.2, -4.3, 0.06, rot=90, s=1.5):           # il Meletti, all'angolo
        meletti(b)
    with b.at(6.6, -0.7, 0.06, rot=-90):                    # i portici merlati a est
        L = 9.0
        b.box(0, 0.75, 0, L, 1.3, 1.9, "trav2")
        with b.at(0, 1.4, 0, rot=180):                     # il retro, verso le caselle
            b.finestre(-L / 2, L / 2, 0, 1.0, 12, 0.26, 0.4)
            b.finestre(-L / 2, L / 2, 0, 0.1, 6, 0.4, 0.6, arco=True)
        b.arcata(0, 0.02, 0, L, 0.25, 1.25, 12, "trav", pil=0.22, imposta=0.5)
        b.box(0, 0.0, 1.25, L + 0.1, 0.3, 0.08, "trav")
        b.finestre(-L / 2, L / 2, 0.1, 1.38, 12, 0.3, 0.38)
        b.merli(0, 0.75, 1.9, L, 1.3, "trav", s=0.16, lati="s")
        b.gable(0, 0.95, 1.9, L, 0.9, 0.22, "cotto", axis="x")
    for x in (3.4, 5.0):                                   # palazzetti porticati accanto alla chiesa
        with b.at(x, 4.4, 0.06):
            b.box(0, 0.3, 0, 1.5, 1.2, 2.0, "trav2" if x < 4 else "trav")
            b.arcata(0, -0.32, 0, 1.5, 0.2, 1.0, 2, "trav", pil=0.25)
            b.finestre(-0.75, 0.75, -0.3, 1.3, 2, 0.28, 0.4)
            b.merli(0, 0.3, 2.0, 1.5, 1.2, "trav", s=0.14, lati="s")
    with b.at(0, 1.0, 0.06):                              # il traguardo
        b.cyl(0, 0, 0, 0.9, 0.18, "trav2", n=12)
        b.cyl(0, 0, 0.18, 0.7, 0.14, "trav", n=12)
        with b.at(0, 0, 0.32):
            b.picchio(2.6, "oro", "oro")


# ----------------------------------------------------------------- picchi
@modello
def picchio(b):
    """La casella del picchio (l'oca del gioco classico): un picchio verde al lavoro su un tronco."""
    b.cyl(0.1, 0.1, 0, 0.75, 0.02, "erba", n=11)
    b.cyl(0.42, 0.1, 0, 0.17, 1.75, "legno", n=7, r2=0.12)          # il tronco
    with b.at(0.42, 0.1, 1.05, ry=55):
        b.cyl(0, 0, 0, 0.05, 0.5, "legno", n=5)
    b.sfera(0.9, 0.1, 1.45, 0.24, "bosco", jitter=0.12)
    b.sfera(0.4, 0.15, 1.9, 0.38, "bosco", jitter=0.12)
    b.sfera(0.3, 0.02, 0.62, 0.05, "scuro", sx=0.5)                 # il buco scavato a colpi di becco
    with b.at(0.2, 0.1, 0.42, ry=-90):                              # il ramo su cui sta
        b.cyl(0, 0, 0, 0.04, 0.5, "legno", n=5)
    with b.at(-0.18, 0.1, 0.46, rot=90):                            # il picchio, becco contro il tronco
        b.picchio(1.9, "verde", "rosso")
    b.albero(-0.75, 0.45, 0, 0.8)
    for x, y in ((-0.5, -0.35), (0.75, -0.3), (-0.2, 0.5)):
        b.sfera(x, y, 0.03, 0.05, "fritto", sz=0.5)                 # trucioli


# ------------------------------------------------------------- tradizioni
@modello
def olive(b):
    b.cyl(0, 0, 0, 0.75, 0.04, "bianco", n=14)
    b.cyl(0, 0, 0.04, 0.6, 0.015, "trav", n=14)
    pos = [(-0.25, 0.1), (0.2, 0.15), (0.0, -0.2), (-0.3, -0.25), (0.35, -0.15), (0.05, 0.4), (-0.02, 0.05)]
    for i, (x, y) in enumerate(pos):
        z = 0.17 if i < 6 else 0.4
        b.sfera(x, y, z, 0.16, "fritto", sy=1.25, sz=0.9, sub=2, jitter=0.05)
    b.sfera(0.5, 0.3, 0.14, 0.09, "erba2", sy=1.3, sub=2)   # una ancora da friggere
    with b.at(-0.5, 0.35, 0.05):                           # lo spicchio di limone
        b.disco(0, 0, 0.0, 0.2, "giallo", n=12, t=0.1, a0=0, a1=180)


@modello
def cremini(b):
    b.cyl(0, 0, 0, 0.75, 0.04, "bianco", n=14)
    b.cyl(0, 0, 0.04, 0.6, 0.015, "trav", n=14)
    pos = [(-0.28, 0.12, 20), (0.2, 0.18, -15), (0.02, -0.2, 40), (-0.3, -0.25, 5), (0.36, -0.14, 60), (0.0, 0.42, -30)]
    for x, y, r in pos:                                    # cubetti di crema, impanati e fritti
        with b.at(x, y, 0.055, rot=r):
            b.box(0, 0, 0, 0.24, 0.2, 0.15, "fritto")
            b.box(0, 0, 0.15, 0.2, 0.16, 0.012, "giallo")
    with b.at(0.02, 0.05, 0.22, rot=12):
        b.box(0, 0, 0, 0.24, 0.2, 0.15, "fritto")
    b.sfera(0.5, 0.32, 0.12, 0.09, "erba2", sy=1.3, sub=2)   # un'oliva scappata dal piatto accanto


@modello
def travertino(b):
    b.box(0, 0, 0, 2.0, 1.3, 0.015, "pietra")
    b.box(-0.35, 0.15, 0, 0.8, 0.6, 0.45, "trav")
    b.box(0.5, 0.2, 0, 0.6, 0.5, 0.35, "trav2")
    b.box(-0.2, 0.2, 0.45, 0.6, 0.45, 0.38, "trav2")
    b.box(0.45, 0.25, 0.35, 0.4, 0.35, 0.28, "trav")
    for k in range(3):                                     # rocchi di colonna
        b.cyl(0.55, -0.35, k * 0.13, 0.16, 0.12, "trav", n=12)
    b.cyl(0.55, -0.35, 0.39, 0.2, 0.05, "trav2", n=4)
    with b.at(-0.55, -0.4, 0.02, rot=30, ry=75):           # mazzuolo
        b.cyl(0, 0, 0, 0.02, 0.35, "legno", n=5)
        b.box(0, 0, 0.3, 0.09, 0.09, 0.16, "metallo")


@modello
def rosso_piceno(b):
    b.cyl(0.3, 0.2, 0, 0.42, 0.6, "legno", n=10)           # la botte
    for z in (0.1, 0.45):
        b.cyl(0.3, 0.2, z, 0.435, 0.04, "metallo", n=10)
    b.cyl(0.3, 0.2, 0.6, 0.4, 0.02, "trav3", n=10)
    b.cyl(0.2, 0.25, 0.62, 0.1, 0.42, "bottiglia", n=10)
    b.cyl(0.2, 0.25, 1.04, 0.1, 0.1, "bottiglia", n=10, r2=0.035)
    b.cyl(0.2, 0.25, 1.14, 0.035, 0.16, "bottiglia", n=8)
    b.cyl(0.2, 0.25, 1.26, 0.04, 0.05, "rosso2", n=8)
    b.cyl(0.2, 0.25, 0.75, 0.104, 0.18, "bianco", n=10)
    b.cyl(0.5, 0.05, 0.62, 0.06, 0.015, "vetro", n=8)      # il calice
    b.cyl(0.5, 0.05, 0.63, 0.012, 0.14, "vetro", n=5)
    b.cyl(0.5, 0.05, 0.77, 0.035, 0.16, "vetro", n=8, r2=0.085)
    b.cyl(0.5, 0.05, 0.8, 0.04, 0.09, "vino", n=8, r2=0.07)
    for i, (x, y, z) in enumerate([(0, 0, 0), (0.1, 0, 0), (-0.1, 0, 0), (0.05, 0.08, 0), (-0.05, 0.08, 0),
                                   (0.05, 0, 0.09), (-0.05, 0, 0.09), (0, 0.06, 0.09), (0, 0, 0.17)]):
        b.sfera(-0.6 + x, -0.2 + y, 0.07 + z, 0.065, "viola", sub=1)
    with b.at(-0.6, -0.15, 0.25, ry=30):
        b.box(0, 0, 0, 0.2, 0.16, 0.012, "bosco")


@modello
def quintana(b):
    b.cyl(0, 0, 0, 0.95, 0.02, "sabbia", n=14)
    b.cyl(0, 0.1, 0.02, 0.035, 0.75, "legno", n=6)         # il Moro
    b.cyl(0, 0.1, 0.02, 0.16, 0.05, "legno", n=8)
    b.box(0, 0.1, 0.75, 0.3, 0.14, 0.4, "notte")
    b.sfera(0, 0.1, 1.25, 0.11, "legno", sub=2)
    b.cyl(0, 0.1, 1.31, 0.12, 0.06, "bianco", n=8)
    b.box(-0.3, 0.1, 0.98, 0.34, 0.06, 0.06, "notte")
    b.box(0.3, 0.1, 0.98, 0.34, 0.06, 0.06, "notte")
    with b.at(-0.47, 0.02, 1.0, rx=90):                    # lo scudo-bersaglio
        b.cyl(0, 0, 0, 0.19, 0.03, "bianco", n=12)
        b.cyl(0, 0, 0.005, 0.12, 0.03, "rosso", n=12)
        b.cyl(0, 0, 0.01, 0.05, 0.03, "bianco", n=12)
    with b.at(0.75, -0.45, 0.05, ry=-62):                  # la lancia
        b.cyl(0, 0, 0, 0.015, 1.3, "bianco", n=5)
        b.cono(0, 0, 1.3, 0.03, 0.1, "metallo", n=5)
    for i, m in enumerate(["blu", "rosso", "giallo", "nero", "bianco", "verde"]):
        a = math.radians(20 + i * 28)
        b.bandiera(0.85 * math.cos(a), 0.85 * math.sin(a) * 0.6 + 0.1, 0.02, 0.8, m)


@modello
def cecco(b):
    b.disco(0, 0.45, 0.0, 0.95, "notte", n=20, t=0.06, a0=0, a1=180)   # il cielo dell'astrologo
    for x, z, r in ((-0.55, 0.45, 0.1), (-0.15, 0.75, 0.07), (0.3, 0.6, 0.11), (0.62, 0.3, 0.06), (0.0, 0.35, 0.05)):
        b.stella(x, 0.4, z, r, "oro", t=0.03)
    b.disco(0.5, 0.4, 0.78, 0.09, "bianco", n=12, t=0.03)
    b.box(0, -0.1, 0, 0.5, 0.36, 0.5, "legno")             # il leggio con l'Acerba
    for sx in (-1, 1):
        with b.at(sx * 0.17, -0.1, 0.52, ry=sx * -14):
            b.box(0, 0, 0, 0.32, 0.4, 0.05, "bianco")
            b.box(0, 0, -0.012, 0.35, 0.43, 0.02, "rosso2")
    with b.at(0.42, -0.25, 0.5, ry=25, rx=-10):
        b.cono(0, 0, 0, 0.02, 0.35, "bianco", n=4)
    with b.at(-0.7, -0.35, 0, rot=20):                     # l'astrolabio
        b.cyl(0, 0, 0, 0.02, 0.3, "bronzo", n=5)
        with b.at(0, 0, 0.5, rx=90):
            b.cyl(0, 0, 0, 0.2, 0.025, "oro", n=14)
            b.cyl(0, 0, -0.005, 0.15, 0.035, "notte", n=14)


@modello
def cento_torri(b):
    b.box(0, 0, 0, 2.0, 1.3, 0.015, "pietra")
    specs = [(-0.8, 0.3, 0.2, 1.5), (-0.5, 0.45, 0.22, 2.1), (-0.2, 0.2, 0.2, 1.7), (0.1, 0.45, 0.24, 2.4),
             (0.4, 0.25, 0.2, 1.4), (0.7, 0.4, 0.22, 1.9), (0.85, 0.05, 0.18, 1.2), (-0.65, -0.05, 0.18, 1.1), (0.25, -0.1, 0.18, 1.3)]
    for i, (x, y, w, h) in enumerate(specs):
        m = ("trav", "trav2", "trav3")[i % 3]
        b.box(x, y, 0, w, w, h, m)
        b.decal(x, y - w / 2, h * 0.55, 0.04, 0.14, "scuro")
        b.decal(x, y - w / 2, h * 0.8, 0.04, 0.1, "scuro")
        if i % 2:
            b.pyr(x, y, h, w + 0.03, w + 0.03, 0.16, "cotto")
        else:
            b.box(x, y, h, w + 0.04, w + 0.04, 0.03, m)
            b.merli(x, y, h + 0.03, w + 0.04, w + 0.04, m, s=0.05)
    for x, y in ((-0.3, -0.3), (0.55, -0.3), (-0.05, -0.35), (-0.85, -0.35)):
        b.casa(x, y, 0, 0.3, 0.26, 0.28, "trav2")


@modello
def carnevale(b):
    b.cyl(0, 0, 0, 0.9, 0.02, "trav", n=14)
    with b.at(0, 0.1, 0.75, rx=-8):                        # la maschera
        pts = [(0.62 * math.cos(math.radians(a)), 0.36 * math.sin(math.radians(a))) for a in range(0, 360, 20)]
        b.poly_xz(pts, 0, 0.06, "bianco")
        for sx in (-1, 1):
            b.disco(sx * 0.27, -0.03, 0.04, 0.13, "nero", n=10, t=0.03)
            b.stella(sx * 0.52, -0.03, 0.0, 0.07, "oro", t=0.03, punte=4)
        b.poly_xz([(-0.06, -0.05), (0.06, -0.05), (0, -0.3)], -0.05, 0.1, "bianco")
        b.decal(0, -0.03, 0.18, 0.5, 0.03, "oro", t=0.03)
        for i, m in enumerate(["rosso", "giallo", "verde", "blu", "viola"]):   # le piume
            with b.at(-0.36 + i * 0.18, 0.02, 0.3, ry=(i - 2) * 14):
                b.cono(0, 0, 0, 0.07, 0.6, m, n=4)
    b.cyl(0.52, 0.12, 0.02, 0.015, 0.6, "legno", n=4)
    with b.at(-0.55, -0.45, 0.02):                         # il cappello
        b.cono(0, 0, 0, 0.16, 0.4, "viola", n=8)
        b.sfera(0, 0, 0.4, 0.05, "giallo")
    cols = ["rosso", "giallo", "verde", "blu", "viola", "arancio"]
    for i in range(26):                                    # coriandoli
        a, r = i * 2.4, 0.25 + (i * 37 % 60) / 100
        b.box(r * math.cos(a), r * math.sin(a) * 0.8 - 0.1, 0.02, 0.04, 0.04, 0.008, cols[i % 6])


@modello
def sant_emidio(b):
    b.cyl(0, 0.1, 0, 0.5, 0.12, "trav2", n=8)
    b.cyl(0, 0.1, 0.12, 0.38, 0.3, "trav", n=8)
    b.cyl(0, 0.1, 0.42, 0.42, 0.05, "trav2", n=8)
    b.cyl(0, 0.1, 0.47, 0.22, 0.75, "bianco", n=8, r2=0.14)       # il camice
    with b.at(0, 0.1, 0.47):
        b.cyl(0, 0, 0.3, 0.2, 0.47, "rosso", n=8, r2=0.17)         # il piviale
        b.decal(0, -0.19, 0.3, 0.05, 0.45, "oro", t=0.03)
    b.sfera(0, 0.1, 1.33, 0.1, "rosa", sub=2)
    b.poly_xz([(-0.1, 1.4), (0.1, 1.4), (0.11, 1.52), (0, 1.72), (-0.11, 1.52)], 0.1, 0.14, "oro")  # la mitria
    with b.at(0.22, 0.02, 1.0, ry=20, rx=50):                      # la mano che ferma il terremoto
        b.cyl(0, 0, 0, 0.04, 0.3, "bianco", n=5)
        b.sfera(0, 0, 0.33, 0.045, "rosa")
    b.cyl(-0.3, 0.05, 0.47, 0.015, 1.25, "oro", n=5)               # il pastorale
    with b.at(-0.24, 0.05, 1.72, rx=90):
        b.cyl(0, 0, 0, 0.08, 0.03, "oro", n=10)
        b.cyl(0, 0, -0.005, 0.05, 0.04, "trav", n=10)
    for x, h, r in ((0.75, 0.5, 8), (-0.8, 0.35, -6)):             # case che restano in piedi
        with b.at(x, -0.25, 0, ry=r):
            b.casa(0, 0, 0, 0.3, 0.28, h, "trav2")


@modello
def anisetta(b):
    b.cyl(0, 0, 0, 0.03, 0.55, "metallo", n=6)             # il tavolino del caffe'
    b.cyl(0, 0, 0, 0.3, 0.03, "metallo", n=10)
    b.cyl(0, 0, 0.55, 0.7, 0.04, "bianco", n=14)
    b.cyl(-0.15, 0.1, 0.59, 0.13, 0.5, "vetro", n=10)      # la bottiglia
    b.cyl(-0.15, 0.1, 1.09, 0.13, 0.12, "vetro", n=10, r2=0.05)
    b.cyl(-0.15, 0.1, 1.21, 0.05, 0.2, "vetro", n=8)
    b.cyl(-0.15, 0.1, 1.39, 0.055, 0.06, "oro", n=8)
    b.cyl(-0.15, 0.1, 0.7, 0.134, 0.26, "bianco", n=10)
    b.decal(-0.15, -0.035, 0.76, 0.14, 0.12, "oro", t=0.01)
    b.cyl(0.28, -0.1, 0.59, 0.07, 0.012, "vetro", n=8)     # il bicchierino con la mosca
    b.cyl(0.28, -0.1, 0.6, 0.014, 0.1, "vetro", n=5)
    b.cyl(0.28, -0.1, 0.7, 0.05, 0.16, "vetro", n=8, r2=0.09)
    b.cyl(0.28, -0.1, 0.73, 0.055, 0.1, "bianco", n=8, r2=0.08)
    for dx, dy in ((0, 0), (0.035, 0.02), (-0.02, 0.035)):
        b.sfera(0.28 + dx, -0.1 + dy, 0.84, 0.022, "scuro", sy=1.4)
    with b.at(0.1, -0.4, 0.6, rx=90):                      # anice stellato
        b.stella(0, 0, 0, 0.12, "legno", t=0.03, punte=8)
