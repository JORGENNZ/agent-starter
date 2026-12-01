"""Ronda 3: muletas, silla de ruedas y columna que respalda."""
import math, os, sys
import numpy as np
import manifold3d as mf
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conceptos import ext_xy, ext_xz, texto, ondas, tarjetas, guardar, HUESO, VERDE, TARJ, TAN12

def redondeado(p, r):
    return p.buffer(-r, join_style=1).buffer(r, join_style=1)

def base_tarjetero(W, D, H=8, y_labio=30, txt_x=10, ico_x=None):
    b = ext_xy(redondeado(box(0, 0, W, D), 8), 0, H)
    b = b + ext_xy(redondeado(box(4, y_labio - 4.5, W - 4, y_labio), 2), 0, 15)
    rel = unary_union([texto("Rehavite", 7, txt_x, y_labio / 2 - 1), ondas(ico_x or W - 22, y_labio / 2 - 1, 0.72)])
    return b, ext_xy(rel, H - 0.01, 0.61)

def tubo(p0, p1, r, n=32):
    """Cilindro entre dos puntos 3D."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; L = np.linalg.norm(d)
    m = mf.Manifold.cylinder(L, r, r, n)
    z = np.array([0, 0, 1.0]); u = d / L
    ax = np.cross(z, u); s = np.linalg.norm(ax); c = np.dot(z, u)
    if s < 1e-9:
        R = np.eye(3) if c > 0 else np.diag([1, -1, -1])
    else:
        ax /= s; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        R = np.eye(3) + K * s + K @ K * (1 - c)
    return m.transform(np.column_stack([R, p0]).tolist())

# =============== 1. MULETAS ===============
def muleta2d():
    """Muleta axilar de perfil frontal, en (x, z). Ancho 34, alto 118."""
    rail = 1.7
    izq = LineString([(-12, 108), (-11, 70), (-3.5, 36)]).buffer(rail, cap_style=1, join_style=1)
    der = LineString([(12, 108), (11, 70), (3.5, 36)]).buffer(rail, cap_style=1, join_style=1)
    fuste = LineString([(0, 38), (0, 9)]).buffer(2.6, cap_style=1)
    union = Polygon([(-4.5, 39), (4.5, 39), (2.8, 31), (-2.8, 31)])
    puno = LineString([(-11.2, 72), (11.2, 72)]).buffer(2.4, cap_style=1)
    almohada = LineString([(-16, 108), (-8, 112), (8, 112), (16, 108)]).buffer(3.6, cap_style=1, join_style=1)
    marco = unary_union([izq, der, fuste, union, puno, almohada])
    hoyos = unary_union([Point(0, z).buffer(0.9, 24) for z in (16, 21, 26)])
    return marco.difference(hoyos)

def muletas():
    W, D = 160, 64
    base, rel = base_tarjetero(W, D, ico_x=W - 30, txt_x=30)
    piezas = [(base, HUESO, {"rugosidad": 0.55}), (rel, VERDE, {"aristas": False})]
    ESC = 0.8
    m2d = affinity.scale(muleta2d(), ESC, ESC, origin=(0, 0))
    y0 = 46
    for xc in (18, W - 18):
        cuerpo = ext_xz(affinity.translate(m2d, xc, 0), -3, 6)
        almo = ext_xz(affinity.translate(affinity.scale(LineString([(-16, 108), (-8, 112), (8, 112), (16, 108)]).buffer(4.2, cap_style=1, join_style=1), ESC, ESC, origin=(0, 0)), xc, 0), -5, 10)
        puno = tubo((xc - 9 * ESC, 0, 72 * ESC), (xc + 9 * ESC, 0, 72 * ESC), 3.0)
        regaton = mf.Manifold.cylinder(9, 4.6, 3.6, 48).translate((xc, 0, 0))
        m = (cuerpo + almo)
        inclina = lambda q: q.rotate((-12, 0, 0)).translate((0, y0, 6))
        piezas += [(inclina(m), HUESO, {"rugosidad": 0.45}), (inclina(puno), VERDE, {"aristas": False}),
                   (inclina(regaton), VERDE, {"aristas": False})]
    # barra que une las empuñaduras: ahí se recargan las tarjetas
    barra = tubo((18, 0, 72 * ESC), (W - 18, 0, 72 * ESC), 2.4).rotate((-12, 0, 0)).translate((0, y0 + 2.5, 6))
    piezas.append((barra, VERDE, {"aristas": False}))
    for t in tarjetas(W / 2 - 45, y0 - 2, 8, 10):
        piezas.append((t, TARJ, None))
    guardar("r3-1-muletas", piezas, "1 · Muletas: te sostenemos", elev=12, azim=-100, zoom=0.92)

# =============== 2. SILLA DE RUEDAS ===============
def rueda(R, ancho, rayos=10):
    llanta = mf.Manifold.cylinder(ancho, R, R, 96) - mf.Manifold.cylinder(ancho, R - 3.2, R - 3.2, 96)
    aro = mf.Manifold.cylinder(1.6, R - 6, R - 6, 96) - mf.Manifold.cylinder(1.6, R - 8, R - 8, 96)
    aro = aro.translate((0, 0, ancho + 2.2))
    soportes = mf.Manifold()
    for k in range(4):
        a = 2 * math.pi * k / 4
        soportes = soportes + tubo((math.cos(a) * (R - 3), math.sin(a) * (R - 3), ancho), (math.cos(a) * (R - 7), math.sin(a) * (R - 7), ancho + 2.2), 0.8, 12)
    ry = mf.Manifold()
    for k in range(rayos):
        a = 2 * math.pi * k / rayos
        ry = ry + tubo((0, 0, ancho / 2), (math.cos(a) * (R - 2.5), math.sin(a) * (R - 2.5), ancho / 2), 0.75, 12)
    maza = mf.Manifold.cylinder(ancho + 1, 5.5, 5.5, 48).translate((0, 0, -0.5))
    return llanta + aro + soportes + ry, maza

def silla():
    Wa = 96                      # ancho del asiento (tarjetas de 90)
    R, A = 40, 5                 # rueda trasera
    zc = R                       # centro de la rueda
    y_resp = 40                  # respaldo
    piezas = []
    asiento = ext_xy(redondeado(box(0, 6, Wa, y_resp + 2), 3), 30, 4)
    respaldo = ext_xz(redondeado(box(0, 0, Wa, 46), 3), 0, 4).rotate((-12, 0, 0)).translate((0, y_resp, 32))
    labio = ext_xy(redondeado(box(2, 8, Wa - 2, 12), 1.5), 33, 6)
    piezas += [(asiento + labio, HUESO, {"rugosidad": 0.5}), (respaldo, HUESO, {"rugosidad": 0.5})]
    # bastidor
    marco = mf.Manifold()
    for x in (-2.5, Wa + 2.5):
        marco = marco + tubo((x, y_resp + 3, 32), (x, y_resp + 3 + 52 * TAN12, 32 + 52), 1.8) \
                      + tubo((x, y_resp + 3, 32), (x, 6, 32), 1.8) + tubo((x, 6, 32), (x, -4, 14), 1.8) \
                      + tubo((x, y_resp + 3, 32), (x, y_resp + 3, 12), 1.8) + tubo((x, y_resp + 3, 12), (x, 0, 12), 1.8) \
                      + tubo((x, 0, 12), (x, -4, 14), 1.8)
        # manerales de empuje
        top = (x, y_resp + 3 + 52 * TAN12, 84)
        marco = marco + tubo(top, (x, top[1] + 10, 86), 1.8)
    puños = tubo((-2.5, y_resp + 3 + 52 * TAN12 + 10, 86), (-2.5, y_resp + 3 + 52 * TAN12 + 18, 87), 2.6) + \
            tubo((Wa + 2.5, y_resp + 3 + 52 * TAN12 + 10, 86), (Wa + 2.5, y_resp + 3 + 52 * TAN12 + 18, 87), 2.6)
    piezas += [(marco, "#9aa3a6", {"metal": 0.6, "rugosidad": 0.35, "aristas": False}), (puños, VERDE, {"aristas": False})]
    # ruedas grandes atrás (a los lados), rueditas al frente
    r_m, maza = rueda(R, A)
    for x, s in ((-6, -1), (Wa + 6, 1)):
        rot = (lambda q: q.rotate((0, -90, 0)).translate((x, y_resp - 6, zc))) if s < 0 else \
              (lambda q: q.rotate((0, 90, 0)).translate((x, y_resp - 6, zc)))
        piezas += [(rot(r_m), "#3a3a3a", {"rugosidad": 0.6, "aristas": False}), (rot(maza), VERDE, {"aristas": False})]
    for x in (4, Wa - 4):
        rd = mf.Manifold.cylinder(5, 7.5, 7.5, 48).rotate((0, 90, 0)).translate((x - 2.5, -6, 7.5))
        horq = tubo((x, -4, 14), (x, -6, 7.5), 1.2)
        piezas += [(rd, "#3a3a3a", {"aristas": False}), (horq, "#9aa3a6", {"metal": 0.6, "aristas": False})]
    # reposapiés = zona NFC
    pie = ext_xy(redondeado(box(8, -34, Wa - 8, -4), 4), 10, 4)
    soporte_pie = tubo((10, -4, 12), (10, -10, 12), 1.6) + tubo((Wa - 10, -4, 12), (Wa - 10, -10, 12), 1.6)
    ico = ext_xy(unary_union([ondas(Wa / 2 + 4, -19, 0.75)]), 13.99, 0.61)
    marca = ext_xz(texto("Rehavite", 6, 22, 20), y_resp + 4.3 + 40 * TAN12 - 0.2, 0.8)
    marca = ext_xz(texto("Rehavite", 6.5, 24, 0), 0, 0.8).rotate((-12, 0, 0)).translate((0, y_resp + 4.1, 32 + 36))
    piezas += [(pie, VERDE, {"rugosidad": 0.45}), (soporte_pie, "#9aa3a6", {"metal": 0.6, "aristas": False}),
               (ico, HUESO, {"aristas": False}), (marca, VERDE, {"aristas": False})]
    for t in tarjetas(Wa / 2 - 45, y_resp - 0.5, 34.5, 8):
        piezas.append((t, TARJ, None))
    guardar("r3-2-silla", piezas, "2 · Silla de ruedas: el reposapiés es la zona NFC", elev=16, azim=-125, zoom=0.95)

# =============== 3. COLUMNA (de pie, de perfil) ===============
def vertebra(r, h, lumbar=True):
    """Vértebra con el frente hacia -y: cuerpo, arco, apófisis transversas y espinosa."""
    cuerpo = mf.Manifold.cylinder(h, r, r, 48).scale((1.15, 0.9, 1))
    cintura = mf.Manifold.cylinder(h * 0.6, r * 1.2, r * 1.2, 48).scale((1.15, 0.9, 1)) - \
              mf.Manifold.cylinder(h * 0.6, r * 1.05, r * 1.05, 48).scale((1.15, 0.9, 1)).translate((0, 0, 0))
    cuerpo = cuerpo - (mf.Manifold.cylinder(h * 0.5, r * 1.3, r * 1.3, 48).scale((1.15, 0.9, 1)) -
                       mf.Manifold.cylinder(h * 0.5, r * 0.93, r * 0.93, 48).scale((1.15, 0.9, 1))).translate((0, 0, h * 0.25))
    yc = r * 0.9 + r * 0.55
    arco = (mf.Manifold.cylinder(h * 0.7, r * 0.75, r * 0.75, 40) - mf.Manifold.cylinder(h * 0.7, r * 0.45, r * 0.45, 40)).translate((0, yc, h * 0.15))
    arco = arco - mf.Manifold.cube((r * 3, r, h * 2), center=True).translate((0, yc - r * 0.75, h * 0.5))
    zt = h * 0.5
    trans = tubo((-r * 0.6, yc, zt), (-r * (1.9 if lumbar else 1.6), yc + r * 0.3, zt + r * 0.15), r * 0.22, 16) + \
            tubo((r * 0.6, yc, zt), (r * (1.9 if lumbar else 1.6), yc + r * 0.3, zt + r * 0.15), r * 0.22, 16)
    espin = tubo((0, yc + r * 0.6, zt), (0, yc + r * (1.9 if lumbar else 1.6), zt - r * (0.5 if lumbar else 1.0)), r * 0.26, 16)
    return cuerpo + arco + trans + espin

def columna():
    W, D = 150, 70
    base, rel = base_tarjetero(W, D, txt_x=52, ico_x=W - 22)
    piezas = [(base, HUESO, {"rugosidad": 0.55}), (rel, VERDE, {"aristas": False})]
    cx, y0 = 26, 44
    # sacro (base de la columna) en verde
    sacro = mf.Manifold.cylinder(14, 13, 8, 64).scale((1.15, 0.9, 1)).rotate((-18, 0, 0)).translate((cx, y0 + 2, 8))
    piezas.append((sacro, VERDE, {"rugosidad": 0.45, "aristas": False}))
    z = 21
    n = 13
    for k in range(n):
        f = 1 - 0.42 * k / (n - 1)
        r = 9.0 * f; h = 6.2 * f + 1.0
        t = (z - 21) / 105
        y = y0 + 7 * math.sin(t * 2 * math.pi + 0.3)          # curva en S (lordosis / cifosis)
        incl = -math.degrees(math.atan(7 * 2 * math.pi / 105 * math.cos(t * 2 * math.pi + 0.3)))
        v = vertebra(r, h, lumbar=k < 5).rotate((incl, 0, 0)).translate((cx, y, z))
        piezas.append((v, HUESO, {"rugosidad": 0.4, "aristas": False}))
        z += h
        disco = mf.Manifold.cylinder(1.8, r * 0.98, r * 0.98, 48).scale((1.15, 0.9, 1)).rotate((incl, 0, 0)).translate((cx, y, z))
        piezas.append((disco, VERDE, {"rugosidad": 0.4, "aristas": False}))
        z += 1.8
    for t in tarjetas(W - 96, y0 - 1, 8, 10):
        piezas.append((t, TARJ, None))
    guardar("r3-3-columna", piezas, "3 · Columna: Rehavite te respalda", elev=12, azim=-128, zoom=0.9)

if __name__ == "__main__":
    elegidos = sys.argv[1:] or ["1", "2", "3"]
    for k, f in (("1", muletas), ("2", silla), ("3", columna)):
        if k in elegidos:
            f(); print("listo", f.__name__)
