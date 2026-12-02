"""Concepto: columna articulada (posable) sobre la base del tarjetero Rehavité."""
import math, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
COL = os.path.join(AQUI, "..", "columna")
exec(open(os.path.join(COL, "variantes.py")).read().split('if __name__ == "__main__":')[0]
     .replace("AQUI = os.path.dirname(os.path.abspath(__file__))", f"AQUI = r'{COL}'"))
AQUI = os.path.dirname(os.path.abspath(__file__))

ESC = 1.1
H_V = 14.0 * ESC
GAP = 6.5 * ESC            # espacio entre vértebras (ahí va la bola)
R_BOLA = 4.6 * ESC
N = 5
BASE = dict(a=86, b=54, h=20, n=2.4, r=4.0)
X_COL, Y_COL = -38, -6
CX, CY = 32, 34

def sdf_superelipse2d(x, y, a_, b_, n):
    return ((np.abs(x / a_) ** n + np.abs(y / b_) ** n) ** (1 / n) - 1) * min(a_, b_)
def sdf_base(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    a_, b_, h, n, r = BASE["a"], BASE["b"], BASE["h"], BASE["n"], BASE["r"]
    d2 = sdf_superelipse2d(x, y, a_ - r, b_ - r, n); dz = np.abs(z - h / 2) - (h / 2 - r)
    q0, q1 = np.maximum(d2, 0), np.maximum(dz, 0)
    return np.sqrt(q0 ** 2 + q1 ** 2) + np.minimum(np.maximum(d2, dz), 0) - r

t0 = time.time()
V = malla_sdf(lambda P: sdf_vertebra(P, ESC), (-52 * ESC, -33 * ESC, -6 * ESC), (16 * ESC, 33 * ESC, 22 * ESC), 0.4)
# asientos de la articulación: copa abajo y copa arriba del cuerpo (se ve como una junta mecánica fina)
copa = mf.Manifold.cylinder(2.2, R_BOLA + 2.2, R_BOLA + 1.4, 64)
V = V + copa.translate((0, 0, H_V - 0.4)) + copa.rotate((180, 0, 0)).translate((0, 0, 0.4))
bola = mf.Manifold.sphere(R_BOLA, 64)
pedestal = mf.Manifold.cylinder(6, 12 * ESC, 13.5 * ESC, 64).scale((1, 1.3, 1))
a_, b_, H = BASE["a"], BASE["b"], BASE["h"]
base = malla_sdf(sdf_base, (-a_ - 2, -b_ - 2, -1), (a_ + 2, b_ + 2, H + 1), 0.45)
base = base - mf.Manifold.cube((93, 13, 12)).translate((-46.5, 0, 0)).rotate((-8, 0, 0)).translate((CX, CY - 13, H - 9))
t1 = affinity.translate(texto(MARCA, 8.2, F_MARCA), 0, 8.0)
t2 = engrosar(affinity.translate(texto(SUB, 3.3, F_SUB), 0, 4.0))
cascaron = base - malla_sdf(lambda P: sdf_base(P) + 0.6, (-a_ - 2, -b_ - 2, -1), (a_ + 2, b_ + 2, H + 1), 0.45)
grabado = ext_xz(unary_union([t1, t2]), -b_ - 6, 30) ^ cascaron
base = base - grabado - ondas_ico(50, -26, H)
print(f"geometría base en {time.time() - t0:.0f} s")

def M_rot(ry, rx=0.0):
    a, b = math.radians(ry), math.radians(rx)
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    T = np.eye(4); T[:3, :3] = Ry @ Rx; return T
def M_tr(x, y, z):
    T = np.eye(4); T[:3, 3] = (x, y, z); return T
def aplicar(m, T):
    return m.transform(T[:3, :].tolist())

def pose(angulos):
    """angulos: lista de (flexión, lateral) por articulación, de abajo hacia arriba."""
    T = M_tr(X_COL, Y_COL, H) @ M_tr(0, 0, 6.0)
    huesos, bolas = [aplicar(pedestal, M_tr(X_COL, Y_COL, H))], []
    T = T @ M_rot(*angulos[0])
    for i in range(N):
        huesos.append(aplicar(V, T))
        if i < N - 1:
            centro = T @ M_tr(0, 0, H_V + GAP / 2)
            bolas.append(aplicar(bola, centro))
            T = centro @ M_rot(*angulos[i + 1]) @ M_tr(0, 0, GAP / 2)
    return huesos, bolas

def estudio(fondo):
    piso = mf.Manifold.cube((1400, 900, 10)).translate((-700, -300, -10))
    curva = mf.Manifold.cylinder(1400, 260, 260, 96).rotate((0, 90, 0)).translate((-700, 600, 260))
    sweep = (mf.Manifold.cube((1400, 260, 260)).translate((-700, 340, 0)) - curva) + mf.Manifold.cube((1400, 10, 900)).translate((-700, 600, 260))
    return [(piso, fondo), (sweep, fondo)]

def tarjetas(n=16):
    out = []
    for k in range(n):
        t = mf.Manifold.cube((90, 0.38, 50)).translate((-45, -0.38 - k * 0.4, 0)).rotate((-8, 0, 0))
        out.append(t.translate((CX, CY - 1, H - 8.6)))
    lg = unary_union([texto(MARCA, 9, F_MARCA), affinity.translate(texto(SUB, 2.6, F_SUB), 0, -4.5)])
    l3 = ext_xz(affinity.translate(lg, 8, 18), 0, 0.3).rotate((-8, 0, 0)).translate((CX, CY - 1 - n * 0.4 - 0.32, H - 8.6))
    return out, l3

def foto(nombre, titulo, angulos, **kw):
    huesos, bolas = pose(angulos)
    tj, logo = tarjetas()
    fondo = "#e8e1d6"
    piezas = [(base, MARFIL, {"rugosidad": 0.4, "suave": True, "aristas": False}), (grabado, "#3d3d3b", {"aristas": False})]
    piezas += [(h_, MARFIL, {"rugosidad": 0.32, "suave": True, "aristas": False}) for h_ in huesos]
    piezas += [(b_, VERDE, {"rugosidad": 0.25, "metal": 0.2, "suave": True, "aristas": False}) for b_ in bolas]
    piezas += [(t, TARJ_C, {"aristas": False, "rugosidad": 0.85}) for t in tj] + [(logo, MARFIL, {"aristas": False})]
    est = estudio(fondo)
    ms = [a_trimesh(m) for m, _, _ in piezas] + [a_trimesh(m) for m, _ in est]
    cs = [c for _, c, _ in piezas] + [c for _, c in est]
    ex = [e for _, _, e in piezas] + [{"aristas": False, "encuadre": False, "rugosidad": 0.9}] * len(est)
    render(ms, os.path.join(AQUI, f"{nombre}.png"), titulo, colores=cs, extras=ex, fondo=fondo, ambiente=1.0, sol=2.0, **kw)

foto("pose-1-neutra", "Postura sana: lordosis lumbar", [(-6, 0), (-3, 0), (2, 0), (4, 0), (5, 0)], elev=10, azim=-72, zoom=0.88)
foto("pose-2-flexion", "Flexión: el doctor la dobla para explicar", [(4, 0), (9, 0), (10, 0), (11, 0), (12, 0)], elev=10, azim=-72, zoom=0.88)
foto("pose-3-escoliosis", "Escoliosis: también se dobla de lado", [(0, 7), (0, 10), (0, -5), (0, -11), (0, -9)], elev=10, azim=-25, zoom=0.88)
