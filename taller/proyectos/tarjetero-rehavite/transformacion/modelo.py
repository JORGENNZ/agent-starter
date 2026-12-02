"""Tarjetero Rehavité "Transformación": columna lumbar que pasa de anatomía real a piedra pulida.

De abajo hacia arriba: la primera vértebra es anatómica (como la referencia) y cada una se va
transformando en piedra pulida hasta la última. Metáfora: de la lesión a la recuperación.
    python3 taller/proyectos/tarjetero-rehavite/transformacion/modelo.py
"""
import math, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
COL = os.path.join(AQUI, "..", "columna")
exec(open(os.path.join(COL, "variantes.py")).read().split('if __name__ == "__main__":')[0]
     .replace("AQUI = os.path.dirname(os.path.abspath(__file__))", f"AQUI = r'{COL}'"))
AQUI = os.path.dirname(os.path.abspath(__file__))

# ---------------- Parámetros ----------------
ESC = 1.18
TRANSFORMACION = [0.0, 0.22, 0.48, 0.74, 1.0]      # 0 = anatómica, 1 = piedra pulida
ANGULOS = [-7, -3, 1, 4.5, 7.5]                    # lordosis
DESPL_X = [0.0, 1.8, 2.6, 2.2, 0.8]
BASE = dict(a=86, b=54, h=20, n=2.4, r=4.0)
X_COL, Y_COL = -38, -6
NFC = dict(diam=25.0, grosor=1.0, holgura=0.4, tapa=0.6, x=50, y=-26)
CARTA_X, CARTA_Y = 32, 34
# --------------------------------------------
H_V, H_D = 14.0 * ESC, 4.4 * ESC

def sdf_superelipse2d(x, y, a_, b_, n):
    k = (np.abs(x / a_) ** n + np.abs(y / b_) ** n) ** (1 / n)
    return (k - 1) * min(a_, b_)

def sdf_base(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    a_, b_, h, n, r = BASE["a"], BASE["b"], BASE["h"], BASE["n"], BASE["r"]
    d2 = sdf_superelipse2d(x, y, a_ - r, b_ - r, n)
    dz = np.abs(z - h / 2) - (h / 2 - r)
    q0, q1 = np.maximum(d2, 0), np.maximum(dz, 0)
    return np.sqrt(q0 ** 2 + q1 ** 2) + np.minimum(np.maximum(d2, dz), 0) - r

def sdf_piedra_local(q, s):
    """Piedra pulida en el mismo marco que la vértebra (cuerpo en z de 0 a 14, frente +x)."""
    h = 14.0 * s
    c = np.array([-6.0 * s, 0, h / 2])
    p = q - c
    w, dpt = 33.0 * s, 34.0 * s
    d2 = sdf_superelipse2d(p[:, 0], p[:, 1], dpt / 2, w / 2, 2.3)
    rr = h * 0.48
    dz = np.abs(p[:, 2]) - (h / 2 - rr)
    q0, q1 = np.maximum(d2 + rr * 0.6, 0), np.maximum(dz, 0)
    alm = np.sqrt(q0 ** 2 + q1 ** 2) + np.minimum(np.maximum(d2 + rr * 0.6, dz), 0) - rr
    cola = elipsoide(p, np.array([-dpt * 0.55, 0, -h * 0.1]), (dpt * 0.36, w * 0.14, h * 0.34))
    return smin(alm, cola, h * 0.35)

def sdf_cuerpo(q, s):
    """Solo el cuerpo vertebral (el núcleo que se conserva en toda la transformación)."""
    p = q / s
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    h = 14.0
    cint = 1 - 0.10 * np.sin(np.pi * np.clip(z / h, 0, 1))
    rx, ry = 11.5 * cint, 15.5 * cint
    xr = np.where(x < -5, (x + 5) * 1.35 - 5, x)
    d_e = (np.sqrt((xr / rx) ** 2 + (y / ry) ** 2) - 1) * np.minimum(rx, ry)
    dz = np.abs(z - h / 2) - h / 2
    r_b = 1.8
    q0, q1 = np.maximum(d_e + r_b, 0), np.maximum(dz + r_b, 0)
    return (np.sqrt(q0 ** 2 + q1 ** 2) + np.minimum(np.maximum(d_e + r_b, dz + r_b), 0) - r_b) * s

def sdf_columna(P):
    d = np.full(len(P), 1e9); z = 6.0
    for i, (t, ang, dx) in enumerate(zip(TRANSFORMACION, ANGULOS, DESPL_X)):
        q = P - np.array([dx, 0, z])
        cs, sn = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
        q = np.stack([cs * q[:, 0] + sn * q[:, 2], q[:, 1], -sn * q[:, 0] + cs * q[:, 2]], axis=-1)
        if t <= 0:
            dv = sdf_vertebra(q, ESC)
        elif t >= 1:
            dv = sdf_piedra_local(q, ESC)
        else:
            # mezcla suave entre las dos formas (con un poco de "derretido" en medio)
            # la vértebra se "erosiona" (apófisis más cortas y redondas) mientras crece la piedra
            K = 6.5 * ESC
            dv = smin(sdf_vertebra(q, ESC) + t * K, sdf_piedra_local(q, ESC) + (1 - t) * K * 0.55, 3.0 * ESC)
            dv = smin(dv, sdf_cuerpo(q, ESC), 1.5 * ESC)          # núcleo: la columna nunca se separa
        d = np.minimum(d, dv)
        z += H_V
        if i < len(TRANSFORMACION) - 1:
            dd = sdf_disco(P, np.array([dx + 0.8 * ESC, 0, z + H_D / 2]), (ang + ANGULOS[i + 1]) / 2, ESC * 0.98, H_D + 1.0)
            d = smin(d, dd, 1.0)
            z += H_D
    ped = sdf_disco(P, np.array([0.0, 0, 3.0]), 0, ESC * 1.05, 7.0)
    return smin(d, ped, 1.5)

def sdf_discos(P):
    d = np.full(len(P), 1e9); z = 6.0
    for i, (ang, dx) in enumerate(zip(ANGULOS, DESPL_X)):
        z += H_V
        if i < len(ANGULOS) - 1:
            d = np.minimum(d, sdf_disco(P, np.array([dx + 0.8 * ESC, 0, z + H_D / 2]), (ang + ANGULOS[i + 1]) / 2, ESC * 1.0, H_D - 0.2))
            z += H_D
    return d

ALTO = 6.0 + len(TRANSFORMACION) * H_V + (len(TRANSFORMACION) - 1) * H_D
t0 = time.time()
columna = malla_sdf(sdf_columna, (-58 * ESC, -34 * ESC, 0), (22 * ESC, 34 * ESC, ALTO + 10), 0.4)
columna = columna.translate((0, 0, -1.0)) ^ mf.Manifold.cube((400, 400, 400)).translate((-200, -200, 0))
partes = sorted(columna.decompose(), key=lambda m: -m.volume())
if len(partes) > 1:
    print(f"  se eliminan {len(partes) - 1} astilla(s) suelta(s): {[round(m.volume(), 1) for m in partes[1:]]} mm³")
    assert all(m.volume() < 50 for m in partes[1:]), "la columna se separa en bloques grandes"
columna = partes[0]
columna = columna + mf.Manifold.cylinder(8, 4.0, 4.0, 48).translate((0, 0, -8))
assert len(columna.decompose()) == 1
discos = malla_sdf(sdf_discos, (-20 * ESC, -20 * ESC, 0), (20 * ESC, 20 * ESC, ALTO), 0.3).translate((0, 0, -1.0))
print(f"columna en {time.time() - t0:.0f} s | alto {ALTO:.0f} mm | {len(columna.decompose())} pieza(s)")

a_, b_, H = BASE["a"], BASE["b"], BASE["h"]
base = malla_sdf(sdf_base, (-a_ - 2, -b_ - 2, -1), (a_ + 2, b_ + 2, H + 1), 0.4)
ranura = mf.Manifold.cube((93, 13, 12)).translate((-46.5, 0, 0)).rotate((-8, 0, 0)).translate((CARTA_X, CARTA_Y - 13, H - 9))
base = base - ranura - mf.Manifold.cylinder(8.5, 4.25, 4.25, 48).translate((X_COL, Y_COL, H - 8.2))
t1 = affinity.translate(texto(MARCA, 8.2, F_MARCA), 0, 8.0)
t2 = engrosar(affinity.translate(texto(SUB, 3.3, F_SUB), 0, 4.0))
prisma = ext_xz(unary_union([t1, t2]), -b_ - 6, 30)
cascaron = base - malla_sdf(lambda P: sdf_base(P) + 0.6, (-a_ - 2, -b_ - 2, -1), (a_ + 2, b_ + 2, H + 1), 0.4)
grabado = prisma ^ cascaron
base = base - grabado
z_t = H - NFC["tapa"]; z_f = z_t - NFC["grosor"]
base = base - mf.Manifold.cylinder(NFC["grosor"], NFC["diam"] / 2 + NFC["holgura"], NFC["diam"] / 2 + NFC["holgura"], 96).translate((NFC["x"], NFC["y"], z_f))
base = base - ondas_ico(NFC["x"], NFC["y"], H)
capa = int(round((z_t - 0.2) / 0.2)) + 2

col_en = columna.translate((X_COL, Y_COL, H))
print(f"Columna sobre base: interferencia {(col_en ^ base).volume():.2f} mm³")
pila = mf.Manifold.cube((90, 0.35 * 30, 50)).translate((-45, -0.35 * 30, 0)).rotate((-8, 0, 0)).translate((CARTA_X, CARTA_Y - 1, H - 8.6))
print(f"30 tarjetas: choque con base {(pila ^ base).volume():.2f} mm³, con columna {(pila ^ col_en).volume():.2f} mm³")
print(f">>> NFC Z {z_f:.2f}–{z_t:.2f} | PAUSA antes de la capa {capa} (Z = {0.2 * capa:.2f} mm)")
exportar(base, os.path.join(AQUI, "base")); exportar(columna, os.path.join(AQUI, "columna"))
exportar(grabado, os.path.join(AQUI, "texto-relleno")); exportar(discos, os.path.join(AQUI, "discos-solo-color"))

# ---------- fotos ----------
def estudio(fondo):
    piso = mf.Manifold.cube((1400, 900, 10)).translate((-700, -300, -10))
    curva = mf.Manifold.cylinder(1400, 260, 260, 96).rotate((0, 90, 0)).translate((-700, 600, 260))
    sweep = (mf.Manifold.cube((1400, 260, 260)).translate((-700, 340, 0)) - curva) + mf.Manifold.cube((1400, 10, 900)).translate((-700, 600, 260))
    return [(piso, fondo), (sweep, fondo)]

def tarjetas(n=16):
    out = []
    for k in range(n):
        t = mf.Manifold.cube((90, 0.38, 50)).translate((-45, -0.38 - k * 0.4, 0)).rotate((-8, 0, 0))
        out.append(t.translate((CARTA_X, CARTA_Y - 1, H - 8.6)))
    lg = unary_union([texto(MARCA, 9, F_MARCA), affinity.translate(texto(SUB, 2.6, F_SUB), 0, -4.5)])
    l3 = ext_xz(affinity.translate(lg, 8, 18), 0, 0.3).rotate((-8, 0, 0)).translate((CARTA_X, CARTA_Y - 1 - n * 0.4 - 0.32, H - 8.6))
    return out, l3

def foto(nombre, titulo, c_base, c_col, c_disc, c_txt, fondo, **kw):
    tj, logo = tarjetas()
    piezas = [(base, c_base, {"rugosidad": 0.4, "suave": True, "aristas": False}), (grabado, c_txt, {"aristas": False}),
              (col_en, c_col, {"rugosidad": 0.32, "suave": True, "aristas": False}),
              (discos.translate((X_COL, Y_COL, H)), c_disc, {"rugosidad": 0.35, "suave": True, "aristas": False})]
    piezas += [(t, TARJ_C, {"aristas": False, "rugosidad": 0.85}) for t in tj] + [(logo, MARFIL, {"aristas": False})]
    est = estudio(fondo)
    ms = [a_trimesh(m) for m, _, _ in piezas] + [a_trimesh(m) for m, _ in est]
    cs = [c for _, c, _ in piezas] + [c for _, c in est]
    ex = [e for _, _, e in piezas] + [{"aristas": False, "encuadre": False, "rugosidad": 0.9}] * len(est)
    render(ms, os.path.join(AQUI, f"{nombre}.png"), titulo, colores=cs, extras=ex, fondo=fondo, ambiente=1.0, sol=2.0, **kw)

foto("foto-frente", "Transformación — de la anatomía a la piedra pulida", MARFIL, MARFIL, "#d9cfbf", "#3d3d3b", "#e8e1d6",
     elev=11, azim=-72, zoom=0.86)
foto("foto-perfil", "Perfil: abajo vértebra real, arriba piedra pulida", MARFIL, MARFIL, "#d9cfbf", "#3d3d3b", "#e8e1d6",
     elev=6, azim=-152, zoom=0.86)
foto("foto-acento", "Variante con discos verde Rehavité", MARFIL, MARFIL, VERDE, "#3d3d3b", "#e8e1d6",
     elev=11, azim=-72, zoom=0.86)
foto("foto-detalle", "Detalle de la transformación", MARFIL, MARFIL, "#d9cfbf", "#3d3d3b", "#e8e1d6",
     elev=8, azim=-128, zoom=0.48, objetivo=[X_COL, Y_COL, H + ALTO * 0.5])
