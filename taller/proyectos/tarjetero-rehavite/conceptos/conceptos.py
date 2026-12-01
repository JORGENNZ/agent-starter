"""Bocetos de concepto para el tarjetero Rehavite (para elegir dirección antes del modelo final)."""
import math, os, sys
import numpy as np
import manifold3d as mf
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon, Point, box, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from lib.util3d import render, a_trimesh

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
HUESO, VERDE, TARJ = "#ece7de", "#2f6f73", "#ffffff"
TAN12 = math.tan(math.radians(12))

def ext_xy(poly, z0, h):
    cs = []
    for p in getattr(poly, "geoms", [poly]):
        p = orient(p, 1.0); cs += [list(p.exterior.coords)[:-1]] + [list(q.coords)[:-1] for q in p.interiors]
    return mf.Manifold.extrude(mf.CrossSection(cs), h).translate((0, 0, z0))

def ext_xz(poly, y0, h):
    """Extruye un dibujo (x, z) a lo largo de y."""
    m = ext_xy(poly, 0, h)
    return m.transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])

def texto(s, alto, x, y, fuente=FUENTE):
    tp = TextPath((0, 0), s, size=alto, prop=FontProperties(fname=fuente))
    g = Polygon()
    for p in sorted([Polygon(v).buffer(0) for v in tp.to_polygons(closed_only=True) if len(v) >= 3], key=lambda p: -p.area):
        g = g.symmetric_difference(p)
    b = g.bounds
    return affinity.translate(g, x - b[0], y - (b[1] + b[3]) / 2)

def ondas(cx, cy, s=1.0):
    g = [Point(cx - 6 * s, cy).buffer(1.6 * s, 32)]
    for rr in (5.0, 8.5, 12.0):
        a = [(cx - 6 * s + rr * s * math.cos(t), cy + rr * s * math.sin(t)) for t in np.linspace(-0.85, 0.85, 40)]
        g.append(LineString(a).buffer(0.75 * s, cap_style=1))
    return unary_union(g)

def tarjetas(x0, y_resp, z0, n=10):
    out = []
    for k in range(n):
        t = mf.Manifold.cube((90, 0.4, 50)).translate((0, -0.4 - k * 0.42, 0)).rotate((-12, 0, 0))
        out.append(t.translate((x0, y_resp, z0)))
    return out

def base_comun(W, D, H, y_ranura, alto_labio=14, fondo_ranura=13):
    """Base con zona de toque al frente y ranura para tarjetas."""
    planta = box(0, 0, W, D).buffer(-8, join_style=1).buffer(8, join_style=1)
    b = ext_xy(planta, 0, H)
    labio = ext_xy(box(4, y_ranura - 5, W - 4, y_ranura).buffer(2, join_style=1), 0, alto_labio)
    b = b + labio
    return b, planta

def guardar(nombre, piezas, titulo, **kw):
    ms = [a_trimesh(m) for m, _, _ in piezas]; cs = [c for _, c, _ in piezas]; ex = [e for _, _, e in piezas]
    render(ms, os.path.join(AQUI, f"{nombre}.png"), titulo, colores=cs, extras=ex, **kw)

# =============== A. COLUMNA ===============
def concepto_columna():
    W, D = 140, 72
    base, planta = base_comun(W, D, 8, 40)
    piezas = [(base, HUESO, {"rugosidad": 0.6})]
    rel = unary_union([texto("Rehavite", 7.0, 46, 22), ondas(W - 22, 20)])
    piezas.append((ext_xy(rel, 7.99, 0.61), VERDE, {"rugosidad": 0.5}))
    # columna de pie a la izquierda, con su curva en S vista de lado (lordosis / cifosis)
    cx = 20; z = 8
    sacro = mf.Manifold.cylinder(9, 12, 9, 64).scale((1, 0.8, 1)).translate((cx, 46, z))
    piezas.append((sacro, VERDE, {"rugosidad": 0.45, "aristas": False}))
    z += 9
    n = 10
    for k in range(n):
        f = 1 - k / n * 0.45                      # vértebras más chicas hacia arriba
        h_v = 6.6 * f + 1.2
        y = 46 + 5.5 * math.sin((z - 8) / 95 * 2 * math.pi + 0.6)
        cuerpo_v = mf.Manifold.cylinder(h_v, 9.5 * f, 9.5 * f, 48).scale((1, 0.78, 1))
        alas = mf.Manifold.cylinder(15 * f + 8, 2.0, 2.0, 24).rotate((0, 90, 0)).translate((-(7.5 * f + 4), 4, h_v * 0.55))
        espina = mf.Manifold.cylinder(9 * f + 3, 2.0, 1.4, 24).rotate((-62, 0, 0)).translate((0, 6, h_v * 0.5))
        v = (cuerpo_v + alas + espina).translate((cx, y, z))
        piezas.append((v, HUESO, {"rugosidad": 0.4, "aristas": False}))
        z += h_v
        disco = mf.Manifold.cylinder(2.2, 8.6 * f, 8.6 * f, 48).scale((1, 0.78, 1)).translate((cx, y, z))
        piezas.append((disco, VERDE, {"rugosidad": 0.4, "aristas": False}))
        z += 2.2
    for t in tarjetas(42, 47, 8):
        piezas.append((t, TARJ, None))
    guardar("concepto-A-columna", piezas, "A · Columna", elev=16, azim=-122, zoom=0.92)

# =============== B. RODILLA (rótula = NFC) ===============
def concepto_rodilla():
    W, D = 140, 70
    base, planta = base_comun(W, D, 7, 42)
    piezas = [(base, HUESO, {"rugosidad": 0.6})]
    piezas.append((ext_xy(texto("Rehavite", 6.5, 8, 18), 6.99, 0.61), VERDE, {"rugosidad": 0.5}))
    # articulación al lado derecho
    kx, ky = W - 22, 26
    tibia = mf.Manifold.cylinder(22, 8, 9.5, 64).translate((kx, ky, 7))
    meseta = mf.Manifold.cylinder(3, 14, 14, 64).scale((1, 0.8, 1)).translate((kx, ky, 28))
    meniscos = (mf.Manifold.cylinder(2.2, 13.5, 13.5, 64) - mf.Manifold.cylinder(2.2, 8, 8, 64)).scale((1, 0.8, 1)).translate((kx, ky, 31))
    condilos = (mf.Manifold.sphere(9.5, 64).translate((kx - 6, ky, 41)) + mf.Manifold.sphere(9.5, 64).translate((kx + 6, ky, 41)))
    femur = mf.Manifold.cylinder(34, 7.5, 8.5, 64).rotate((-18, 0, 0)).translate((kx, ky + 2, 44))
    rotula = mf.Manifold.sphere(11, 64).scale((1, 0.45, 1.15)).rotate((15, 0, 0)).translate((kx, ky - 11, 40))
    for m, c in ((tibia, HUESO), (meseta, HUESO), (meniscos, VERDE), (condilos, HUESO), (femur, HUESO), (rotula, VERDE)):
        piezas.append((m, c, {"rugosidad": 0.45, "aristas": False}))
    # ondas sobre la rótula
    for t in tarjetas(10, 52, 7):
        piezas.append((t, TARJ, None))
    guardar("concepto-B-rodilla", piezas, "B · Rodilla (la rótula es el NFC)", elev=18, azim=-112, zoom=0.95)

# =============== C. PROGRESO (de la silla al trote) ===============
def figura(tipo, x, z0, s=1.0):
    """Pictogramas de trazo grueso. Coordenadas en (x, z)."""
    L = lambda pts, w=2.0: LineString([(x + a * s, z0 + b * s) for a, b in pts]).buffer(w * s, cap_style=1, join_style=1)
    C = lambda a, b, r: Point(x + a * s, z0 + b * s).buffer(r * s, 48)
    g = []
    if tipo == "silla":
        g += [C(0, 7, 7) .difference(C(0, 7, 4.6)), L([(-1, 13), (3, 22)]), C(4, 27, 3.4),
              L([(3, 21), (10, 20), (11, 11)]), L([(-1, 13), (8, 13)]), L([(6, 7), (14, 7)], 1.6)]
    elif tipo == "andadera":
        g += [C(0, 31, 3.4), L([(0, 26), (1, 15), (-2, 7), (-1, 0)]), L([(1, 15), (4, 7), (6, 0)]),
              L([(0, 24), (8, 18)]), L([(8, 19), (9, 0)], 1.5), L([(14, 19), (15, 0)], 1.5), L([(8, 19), (14, 19)], 1.5)]
    elif tipo == "baston":
        g += [C(0, 32, 3.4), L([(0, 27), (1, 15), (-3, 7), (-3, 0)]), L([(1, 15), (5, 7), (6, 0)]),
              L([(0, 25), (6, 18)]), L([(6, 18), (9, 18), (9, 0)], 1.4)]
    elif tipo == "camina":
        g += [C(1, 33, 3.4), L([(1, 28), (0, 16), (-5, 8), (-7, 0)]), L([(0, 16), (5, 8), (8, 1)]),
              L([(1, 26), (-5, 19)]), L([(1, 26), (7, 20)])]
    elif tipo == "corre":
        g += [C(4, 34, 3.4), L([(3, 29), (0, 17), (-8, 12), (-11, 4)]), L([(0, 17), (8, 11), (6, 2)]),
              L([(3, 27), (-4, 22)]), L([(3, 27), (11, 32)])]
    return unary_union(g)

def concepto_progreso():
    W, D = 118, 72
    base, planta = base_comun(W, D, 8, 40)
    piezas = [(base, HUESO, {"rugosidad": 0.6})]
    rel = unary_union([texto("Rehavite", 7.5, 9, 22), ondas(W - 24, 20)])
    piezas.append((ext_xy(rel, 7.99, 0.61), VERDE, {"rugosidad": 0.5}))
    # respaldo con la línea de recuperación que sube; figuras paradas encima
    y_r = 54
    linea = [(x, 52 + 14 * (x / W) ** 1.4) for x in np.linspace(6, W - 6, 60)]
    resp = Polygon([(6, 0)] + linea + [(W - 6, 0)]).buffer(-3, join_style=1).buffer(3, join_style=1)
    figs = []
    for k, (tipo, fx) in enumerate((("silla", 14), ("andadera", 36), ("baston", 60), ("camina", 82), ("corre", 104))):
        zf = 52 + 14 * (fx / W) ** 1.4 - 1.5
        figs.append(figura(tipo, fx, zf, 0.82 + 0.05 * k))
    respaldo = ext_xz(resp, 0, 5).rotate((-12, 0, 0)).translate((0, y_r, 0))
    figuras = ext_xz(unary_union(figs), 0, 5).rotate((-12, 0, 0)).translate((0, y_r, 0))
    piezas += [(respaldo, HUESO, {"rugosidad": 0.6}), (figuras, VERDE, {"rugosidad": 0.5})]
    for t in tarjetas(W / 2 - 45, 51, 8):
        piezas.append((t, TARJ, None))
    guardar("concepto-C-progreso", piezas, "C · Progreso: de la silla al trote", elev=14, azim=-108, zoom=0.92)

# =============== D. HUELLA ===============
def concepto_huella():
    # planta del pie estilizada (vista de arriba), 130 mm, NFC en el antepié
    talon = Point(0, 0).buffer(24, 64)
    arco = Polygon([(-22, 0), (24, 0), (30, 55), (-14, 50)])
    ante = affinity.scale(Point(0, 0).buffer(1, 64), 30, 26).buffer(0)
    ante = affinity.translate(ante, 9, 68)
    pie = unary_union([talon, arco, ante]).buffer(6, join_style=1).buffer(-6, join_style=1)
    dedos = [Point(x, y).buffer(r, 48) for x, y, r in ((-12, 99, 8.5), (3, 103, 6.4), (15, 101, 5.8), (25, 96, 5.0), (32, 88, 4.4))]
    pie = affinity.rotate(pie, -90, origin=(0, 0)); dedos = [affinity.rotate(d, -90, origin=(0, 0)) for d in dedos]
    # pie acostado: talón a la izquierda, dedos a la derecha
    tr = lambda g: affinity.translate(g, 30, 40)
    pie, dedos = tr(pie), [tr(d) for d in dedos]
    piezas = [(ext_xy(pie, 0, 8), HUESO, {"rugosidad": 0.6})]
    dedos_u = unary_union(dedos)
    piezas[0] = (ext_xy(unary_union([pie, dedos_u]), 0, 8), HUESO, {"rugosidad": 0.6})
    piezas.append((ext_xy(dedos_u.buffer(-1.2), 7.99, 0.61), VERDE, {"rugosidad": 0.5}))
    piezas.append((ext_xy(unary_union([ondas(112, 42, 0.9)]), 7.99, 0.61), VERDE, {"rugosidad": 0.5}))
    piezas.append((ext_xy(texto("Rehavite", 6.5, 34, 22), 7.99, 0.61), VERDE, {"rugosidad": 0.5}))
    # ranura en el arco / talón para las tarjetas
    resp = ext_xy(box(22, 56, 78, 62).buffer(2, join_style=1), 0, 34).rotate((-12, 0, 0))
    resp = resp.translate((0, 12, 6))
    labio = ext_xy(box(22, 40, 78, 44).buffer(1.5, join_style=1), 0, 16)
    piezas += [(resp, HUESO, {"rugosidad": 0.6}), (labio, HUESO, {"rugosidad": 0.6})]
    for t in tarjetas(5, 60, 8):
        piezas.append((t, TARJ, None))
    guardar("concepto-D-huella", piezas, "D · Huella (el NFC va donde se apoya el pie)", elev=30, azim=-110, zoom=0.95)

if __name__ == "__main__":
    elegidos = sys.argv[1:] or ["A", "B", "C", "D"]
    for clave, f in (("A", concepto_columna), ("B", concepto_rodilla), ("C", concepto_progreso), ("D", concepto_huella)):
        if clave in elegidos:
            f(); print("listo", f.__name__)
