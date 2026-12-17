"""Costruisce il tabellone 3D con la libreria Python di Blender (bpy).

    pip install bpy
    python blender/build.py

Scrive client/assets/tabellone.glb (per il gioco) e blender/tabellone.blend
(da aprire in Blender per ritoccare i modelli a mano).
Ogni casella e' un oggetto "cNN"; la pedina-picchio e' l'oggetto "pedina".
"""
import os
import sys

import bpy

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(QUI, "..", "server"))

import board                      # noqa: E402
from kit import Builder           # noqa: E402
from models import MODELS         # noqa: E402

TILE = 2.2
TOP = 0.13                        # quota del piano delle caselle


def colore_casella(c):
    if c["tipo"] == "picchio":
        return "t_picchio"
    if c["tipo"] == "tradizione":
        return "t_trad"
    if c["effetto"] == "dadi":
        return "t_dadi"
    if c["effetto"]:
        return "t_spec"
    return "t_luogo"


def build(solo=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pos = board.posizioni()
    caselle = board.caselle()
    mancanti = sorted({c["modello"] for c in caselle} - set(MODELS))
    assert not mancanti, f"modelli mancanti: {mancanti}"

    for c in caselle:
        if solo and c["modello"] not in solo:
            continue
        n = c["n"]
        b = Builder(seed=n)
        if n == board.ARRIVO:
            with b.at(0, 0, 0.07):
                MODELS[c["modello"]](b)
        else:
            b.box(0, 0, -0.02, TILE + 0.14, TILE + 0.14, 0.1, "t_bordo")
            b.box(0, 0, 0.08, TILE, TILE, TOP - 0.08, colore_casella(c))
            with b.at(0, 0.3, TOP, s=0.97):
                MODELS[c["modello"]](b)
        ob = b.finish(f"c{n:02d}")
        ob.location = (pos[n][0], pos[n][1], 0)

    # tavolo, partenza e giardino
    b = Builder(seed=99)
    W, D = board.GRID_W * board.CELL + 1.6, board.GRID_H * board.CELL + 1.6
    b.box(0, 0, -0.5, W, D, 0.48, "tavolo")
    for sx in (-1, 1):
        b.box(sx * (W / 2 + 0.2), 0, -0.5, 0.4, D + 0.8, 0.62, "cornice")
        b.box(0, sx * (D / 2 + 0.2), -0.5, W, 0.4, 0.62, "cornice")
    x0, y0 = pos[0]
    b.box(x0 - 0.5, y0, -0.5, 3.2, 3.2, 0.5, "cornice")
    b.box(x0, y0, 0.0, TILE, TILE, TOP, "t_luogo")
    for gx, gy in board.celle_libere():
        b.box(gx, gy, -0.02, TILE + 0.14, TILE + 0.14, 0.1, "t_bordo")
        b.box(gx, gy, 0.08, TILE, TILE, TOP - 0.08, "erba")
        for dx, dy, s, t in ((-0.6, 0.5, 1.6, "tondo"), (0.5, 0.6, 1.9, "ombrello"), (0.6, -0.5, 1.4, "cipresso"),
                             (-0.5, -0.5, 1.3, "tondo"), (0.0, 0.0, 1.5, "pino")):
            b.albero(gx + dx, gy + dy, TOP, s, t)
    b.finish("tavolo")

    b = Builder()
    b.picchio(1.0, "ped_corpo", "ped_banda", banda="ped_banda")
    b.finish("pedina")
    return caselle


def export():
    out = os.path.join(QUI, "..", "client", "assets", "tabellone.glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(QUI, "tabellone.blend"))
    tri = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"scritto {os.path.normpath(out)}: {os.path.getsize(out) / 1024:.0f} kB, "
          f"{len(bpy.data.objects)} oggetti, {tri} triangoli")


if __name__ == "__main__":
    build()
    export()
