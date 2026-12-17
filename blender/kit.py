"""Mini kit di modellazione low-poly sopra bmesh (libreria Python di Blender).

Un Builder accumula geometria in un'unica mesh con piu' materiali.
Unita': 1 casella = 2.4. Assi Blender: x est, y nord, z alto.
I modelli guardano verso sud (-y), cioe' verso la camera di default.
"""
import math
import random
from contextlib import contextmanager

import bpy
import bmesh
from mathutils import Matrix, Vector

# nome -> (colore hex, roughness, metallic)
PALETTE = {
    "trav": ("#e9dfc8", 0.85, 0), "trav2": ("#d9cbab", 0.85, 0), "trav3": ("#bfae8a", 0.9, 0),
    "trav_lucido": ("#ece4d0", 0.35, 0),
    "cotto": ("#b5573a", 0.8, 0), "cotto2": ("#9c4630", 0.8, 0),
    "pietra": ("#9a9488", 0.95, 0), "pietra2": ("#6f6a61", 0.95, 0),
    "scuro": ("#33291f", 0.9, 0), "legno": ("#6b4a2e", 0.8, 0),
    "erba": ("#86b45c", 0.95, 0), "erba2": ("#659a4a", 0.95, 0),
    "bosco": ("#3f7f3d", 0.9, 0), "pino": ("#2d5f3a", 0.9, 0),
    "acqua": ("#58a9cf", 0.15, 0), "asfalto": ("#4b4d52", 0.9, 0),
    "bianco": ("#f4f1ea", 0.7, 0), "nero": ("#1d1d1f", 0.6, 0),
    "rosso": ("#c8372b", 0.6, 0), "rosso2": ("#a8382c", 0.8, 0), "rosa": ("#e6b9a4", 0.8, 0),
    "oro": ("#e8b830", 0.4, 0), "bronzo": ("#8a6a3c", 0.5, 0),
    "blu": ("#2a6fbe", 0.6, 0), "notte": ("#1f2d5c", 0.7, 0),
    "verde": ("#2f9e44", 0.6, 0), "giallo": ("#f2c214", 0.6, 0),
    "arancio": ("#ee8a1d", 0.6, 0), "viola": ("#7d4fa3", 0.6, 0),
    "sabbia": ("#dcc48e", 0.95, 0), "vetro": ("#a9d0df", 0.1, 0), "metallo": ("#9aa3ab", 0.45, 0),
    "fritto": ("#bf7f2f", 0.8, 0), "bottiglia": ("#23402b", 0.2, 0), "vino": ("#6e1423", 0.25, 0),
    # caselle
    "t_luogo": ("#efe6d2", 0.8, 0), "t_picchio": ("#f3d36b", 0.7, 0), "t_trad": ("#cfe3b4", 0.8, 0),
    "t_spec": ("#eab19a", 0.8, 0), "t_dadi": ("#b9d3ee", 0.8, 0), "t_bordo": ("#b9a983", 0.9, 0),
    "tavolo": ("#2e4a3a", 0.9, 0), "cornice": ("#5a3d26", 0.6, 0),
    # pedina: il client ricolora questi due
    "ped_corpo": ("#ffffff", 0.5, 0), "ped_banda": ("#888888", 0.5, 0), "becco": ("#8f9299", 0.5, 0),
}

_mat_cache = {}


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name):
    if name in _mat_cache:
        return _mat_cache[name]
    hx, rough, metal = PALETTE[name]
    rgb = [_lin(int(hx[i:i + 2], 16) / 255) for i in (1, 3, 5)]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*rgb, 1)
    _mat_cache[name] = m
    return m


class Builder:
    def __init__(self, seed=0):
        self.bm = bmesh.new()
        self.mats = []
        self.stack = [Matrix.Identity(4)]
        self.rnd = random.Random(seed)

    # -- trasformazioni ---------------------------------------------------
    @property
    def M(self):
        return self.stack[-1]

    @contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, rot=0.0, rx=0.0, ry=0.0, s=1.0):
        m = (self.M @ Matrix.Translation((x, y, z))
             @ Matrix.Rotation(math.radians(rot), 4, "Z")
             @ Matrix.Rotation(math.radians(ry), 4, "Y")
             @ Matrix.Rotation(math.radians(rx), 4, "X")
             @ Matrix.Scale(s, 4))
        self.stack.append(m)
        try:
            yield
        finally:
            self.stack.pop()

    def _mi(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def _paint(self, verts, mat):
        mi = self._mi(mat)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = mi

    def _raw(self, pts, faces, mat):
        mi = self._mi(mat)
        vs = [self.bm.verts.new(self.M @ Vector(p)) for p in pts]
        for f in faces:
            face = self.bm.faces.new([vs[i] for i in f])
            face.material_index = mi
        return vs

    # -- primitive ----------------------------------------------------------
    def box(self, x, y, z, w, d, h, mat):
        """Parallelepipedo: centro (x, y), base a quota z."""
        m = self.M @ Matrix.Translation((x, y, z + h / 2)) @ Matrix.Diagonal((w, d, h, 1))
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        self._paint(r["verts"], mat)

    def cyl(self, x, y, z, r, h, mat, n=8, r2=None, a0=None):
        """Prisma / tronco / cono (r2=0) a n lati, base a quota z."""
        if r2 is None:
            r2 = r
        a0 = math.pi / n if a0 is None else a0
        m = self.M @ Matrix.Translation((x, y, z + h / 2)) @ Matrix.Rotation(a0, 4, "Z")
        r_ = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=n,
                                   radius1=r, radius2=max(r2, 1e-4), depth=h, matrix=m)
        self._paint(r_["verts"], mat)

    def cono(self, x, y, z, r, h, mat, n=8):
        self.cyl(x, y, z, r, h, mat, n=n, r2=0)

    def sfera(self, x, y, z, r, mat, sx=1.0, sy=1.0, sz=1.0, sub=1, jitter=0.0):
        m = self.M @ Matrix.Translation((x, y, z)) @ Matrix.Diagonal((sx, sy, sz, 1))
        r_ = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r, matrix=m)
        if jitter:
            for v in r_["verts"]:
                v.co += Vector([self.rnd.uniform(-1, 1) * jitter * r for _ in range(3)])
        self._paint(r_["verts"], mat)

    def gable(self, x, y, z, w, d, h, mat, axis="y"):
        """Tetto a due falde. axis = direzione del colmo."""
        if axis == "x":
            with self.at(x, y, z, rot=90):
                self.gable(0, 0, 0, d, w, h, mat, "y")
            return
        a, b = w / 2, d / 2
        pts = [(x - a, y - b, z), (x + a, y - b, z), (x + a, y + b, z), (x - a, y + b, z),
               (x, y - b, z + h), (x, y + b, z + h)]
        self._raw(pts, [[0, 3, 2, 1], [0, 1, 4], [2, 3, 5], [1, 2, 5, 4], [3, 0, 4, 5]], mat)

    def pyr(self, x, y, z, w, d, h, mat):
        a, b = w / 2, d / 2
        pts = [(x - a, y - b, z), (x + a, y - b, z), (x + a, y + b, z), (x - a, y + b, z), (x, y, z + h)]
        self._raw(pts, [[0, 3, 2, 1], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], mat)

    def poly_xz(self, pts, y, d, mat):
        """Contorno nel piano xz (antiorario visto da sud) estruso lungo y, centrato in y."""
        n = len(pts)
        front = [(px, y - d / 2, pz) for px, pz in pts]
        back = [(px, y + d / 2, pz) for px, pz in pts]
        faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
        for i in range(n):
            j = (i + 1) % n
            faces.append([i, n + i, n + j, j])
        self._raw(front + back, faces, mat)

    def poly_xy(self, pts, z, h, mat):
        """Contorno nel piano xy (antiorario visto dall'alto) estruso in altezza."""
        n = len(pts)
        bot = [(px, py, z) for px, py in pts]
        top = [(px, py, z + h) for px, py in pts]
        faces = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n
            faces.append([i, j, n + j, n + i])
        self._raw(bot + top, faces, mat)

    # -- composti -----------------------------------------------------------
    def arch_wall(self, x, y, z, w, d, h, openings, mat, seg=6):
        """Muro lungo x con aperture ad arco passanti. openings = [(cx, larghezza, imposta)]."""
        pts = [(-w / 2, 0.0)]
        for cx, ow, sp in sorted(openings):
            r = ow / 2
            pts.append((cx - r, 0.0))
            for k in range(seg + 1):
                a = math.pi - math.pi * k / seg
                pts.append((cx + r * math.cos(a), sp + r * math.sin(a)))
            pts.append((cx + r, 0.0))
        pts += [(w / 2, 0.0), (w / 2, h), (-w / 2, h)]
        with self.at(x, y, z):
            self.poly_xz(pts, 0, d, mat)

    def arcata(self, x, y, z, w, d, h, n, mat, pil=0.22, imposta=0.5):
        """Muro con n archi uguali. pil = frazione di pilastro, imposta = frazione di h."""
        passo = w / n
        ow = passo * (1 - pil)
        self.arch_wall(x, y, z, w, d, h, [(-w / 2 + passo * (i + 0.5), ow, h * imposta) for i in range(n)], mat)

    def decal(self, x, y, z, w, h, mat, t=0.02):
        """Rettangolo sottile appoggiato a una parete rivolta a sud (y = filo parete)."""
        self.box(x, y - t / 2, z, w, t, h, mat)

    def disco(self, x, y, z, r, mat, n=12, t=0.02, a0=0.0, a1=360.0):
        """Disco (o settore) verticale appoggiato a una parete sud. z = centro."""
        pts = []
        if a1 - a0 < 359:
            k = max(2, int(n * (a1 - a0) / 360))
            pts = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / k)),
                    z + r * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
        else:
            pts = [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.poly_xz(pts, y - t / 2, t, mat)

    def finestra_arco(self, x, y, z, w, h, mat="scuro", t=0.02):
        """Apertura ad arco finta: rettangolo + semicerchio."""
        self.decal(x, y, z, w, h - w / 2, mat, t)
        self.disco(x, y, z + h - w / 2, w / 2, mat, n=12, t=t, a0=0, a1=180)

    def bifora(self, x, y, z, w, h, mat="scuro"):
        self.finestra_arco(x - w * 0.27, y, z, w * 0.42, h, mat)
        self.finestra_arco(x + w * 0.27, y, z, w * 0.42, h, mat)

    def finestre(self, x0, x1, y, z, n, w, h, mat="scuro", arco=False):
        for i in range(n):
            cx = x0 + (x1 - x0) * (i + 0.5) / n
            (self.finestra_arco if arco else self.decal)(cx, y, z, w, h, mat)

    def merli(self, x, y, z, w, d, mat, s=0.07, lati="nsew"):
        """Merlatura sul perimetro di un rettangolo w x d centrato in (x, y)."""
        nx = max(2, round(w / (2 * s)))
        ny = max(2, round(d / (2 * s)))
        for i in range(nx):
            cx = x - w / 2 + s / 2 + (w - s) * i / (nx - 1)
            if "s" in lati:
                self.box(cx, y - d / 2 + s / 2, z, s, s, s * 1.3, mat)
            if "n" in lati:
                self.box(cx, y + d / 2 - s / 2, z, s, s, s * 1.3, mat)
        for j in range(1, ny - 1):
            cy = y - d / 2 + s / 2 + (d - s) * j / (ny - 1)
            if "w" in lati:
                self.box(x - w / 2 + s / 2, cy, z, s, s, s * 1.3, mat)
            if "e" in lati:
                self.box(x + w / 2 - s / 2, cy, z, s, s, s * 1.3, mat)

    def stella(self, x, y, z, r, mat, t=0.03, punte=5):
        pts = []
        for i in range(punte * 2):
            a = math.pi / 2 + math.pi * i / punte
            rr = r if i % 2 == 0 else r * 0.42
            pts.append((x + rr * math.cos(a), z + rr * math.sin(a)))
        self.poly_xz(pts, y, t, mat)

    def albero(self, x, y, z=0.0, s=1.0, tipo="tondo"):
        if tipo == "tondo":
            self.cyl(x, y, z, 0.035 * s, 0.22 * s, "legno", n=5)
            self.sfera(x, y, z + 0.36 * s, 0.2 * s, "bosco", jitter=0.12)
        elif tipo == "pino":
            self.cyl(x, y, z, 0.03 * s, 0.12 * s, "legno", n=5)
            self.cono(x, y, z + 0.1 * s, 0.17 * s, 0.3 * s, "pino", n=6)
            self.cono(x, y, z + 0.28 * s, 0.12 * s, 0.26 * s, "pino", n=6)
        elif tipo == "cipresso":
            self.cyl(x, y, z, 0.025 * s, 0.08 * s, "legno", n=5)
            self.cono(x, y, z + 0.06 * s, 0.08 * s, 0.6 * s, "pino", n=6)
        elif tipo == "ombrello":  # pino domestico
            self.cyl(x, y, z, 0.035 * s, 0.55 * s, "legno", n=5)
            self.sfera(x, y, z + 0.6 * s, 0.28 * s, "pino", sz=0.45, jitter=0.08)
        elif tipo == "palma":
            self.cyl(x, y, z, 0.035 * s, 0.6 * s, "legno", n=5, r2=0.025 * s)
            for k in range(6):
                with self.at(x, y, z + 0.6 * s, rot=k * 60, rx=65):
                    self.cono(0, 0, 0, 0.05 * s, 0.32 * s, "bosco", n=4)

    def collina(self, x, y, r, h, mat="erba2", ry=None):
        self.sfera(x, y, 0, 1.0, mat, sx=r, sy=ry or r, sz=h, sub=2, jitter=0.03)

    def roccia(self, x, y, z, r, h, mat="pietra"):
        self.sfera(x, y, z + h * 0.4, 1.0, mat, sx=r, sy=r, sz=h * 0.6, sub=1, jitter=0.18)

    def casa(self, x, y, z, w, d, h, muro="trav", tetto="cotto", axis="y", rh=None, fin=True):
        self.box(x, y, z, w, d, h, muro)
        self.gable(x, y, z + h, w + 0.05, d + 0.05, rh or min(w, d) * 0.38, tetto, axis)
        if fin:
            self.decal(x, y - d / 2, z, w * 0.18, h * 0.42, "scuro")
            if h > 0.3:
                self.finestre(x - w / 2, x + w / 2, y - d / 2, z + h * 0.6, 2, w * 0.13, h * 0.2)

    def campanile(self, x, y, z, w, h, mat="trav2", cuspide="cotto", ch=None):
        self.box(x, y, z, w, w, h, mat)
        self.finestra_arco(x, y - w / 2, z + h * 0.72, w * 0.45, h * 0.18)
        self.box(x, y, z + h, w * 1.12, w * 1.12, 0.03, mat)
        if cuspide:
            self.pyr(x, y, z + h + 0.03, w, w, ch or w * 1.3, cuspide)

    def bandiera(self, x, y, z, h, mat, mat2=None):
        self.cyl(x, y, z, 0.012, h, "metallo", n=4)
        self.box(x + 0.09, y, z + h - 0.12, 0.18, 0.012, 0.11, mat)
        if mat2:
            self.box(x + 0.09, y, z + h - 0.12, 0.185, 0.014, 0.04, mat2)

    def picchio(self, s=1.0, corpo="verde", cresta="rosso", banda=None):
        """Picchio stilizzato, dritto in piedi, che guarda a sud. Alto circa 0.55 * s."""
        with self.at(s=s):
            if banda:
                self.cyl(0, 0, 0, 0.14, 0.035, banda, n=10)
            z0 = 0.035 if banda else 0.0
            self.sfera(0, 0.01, z0 + 0.2, 0.105, corpo, sx=0.92, sy=0.95, sz=1.55, sub=2)   # corpo
            for sx in (-1, 1):                                                              # ali
                self.sfera(sx * 0.082, 0.035, z0 + 0.2, 0.08, corpo, sx=0.4, sy=0.9, sz=1.35, sub=2)
            with self.at(0, 0.07, z0 + 0.17, rx=-150):                                      # coda rigida
                self.cono(0, 0, 0, 0.045, 0.16, corpo, n=4)
            self.sfera(0, -0.03, z0 + 0.42, 0.075, corpo, sub=2)                            # testa
            self.sfera(0, 0.0, z0 + 0.478, 0.058, cresta, sx=0.85, sy=1.25, sz=0.6, sub=2)  # calotta
            with self.at(0, -0.035, z0 + 0.515, rx=-35):
                self.cono(0, 0, 0, 0.026, 0.07, cresta, n=4)                                # ciuffo
            with self.at(0, -0.09, z0 + 0.415, rx=92):                                      # becco lungo e dritto
                self.cono(0, 0, 0, 0.024, 0.16, "becco", n=5)
            for sx in (-1, 1):
                self.sfera(sx * 0.05, -0.075, z0 + 0.44, 0.02, "bianco", sub=1)
                self.sfera(sx * 0.058, -0.09, z0 + 0.44, 0.011, "nero", sub=1)

    # -- chiusura -------------------------------------------------------------
    def finish(self, name, collection=None):
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(material(m))
        ob = bpy.data.objects.new(name, me)
        (collection or bpy.context.scene.collection).objects.link(ob)
        return ob
