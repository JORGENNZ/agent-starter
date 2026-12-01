"""Esculturas alternativas en el estilo de la referencia: rodilla, corredor, mano con pelota."""
import math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "variantes.py")).read().split('if __name__ == "__main__":')[0])

A = lambda *v: np.array(v, float)
def cap(p, a_, b_, r0, r1=None, esc=(1, 1, 1)):
    return capsula_e(p, A(*a_), A(*b_), r0, r1, esc)
def eli(p, c, r):
    return elipsoide(p, A(*c), r)
def esfera(p, c, r):
    return np.linalg.norm(p - A(*c), axis=-1) - r

def montar(nombre, titulo, sdf_obj, lo, hi, paso, x_obj, extra_colores=(), H=18, a=84, b=52, x_tarj=34, azim=-74, elev=11):
    base = base_ovalo(a, b, H)
    base, g = grabado_frente(base, a, b, H, 7.2)
    base = ranura_tarjetas(base, x_tarj, 18, 35, H) - ondas_ico(58, -28, H)
    t0 = time.time()
    obj = malla_sdf(sdf_obj, lo, hi, paso)
    obj = obj ^ mf.Manifold.cube((600, 600, 600)).translate((-300, -300, 0))
    print(f"  {nombre}: escultura en {time.time() - t0:.0f} s, {len(obj.decompose())} pieza(s)")
    piezas = [(base, MARFIL, {"rugosidad": 0.5}), (g, TEXTO_C, {"aristas": False}),
              (obj.translate((x_obj, -2, H)), MARFIL, {"rugosidad": 0.42, "aristas": False})]
    for m, c in extra_colores:
        piezas.append((m.translate((x_obj, -2, H)), c, {"aristas": False, "rugosidad": 0.4}))
    piezas += tarjetas_3d(x_tarj, 33, H - 6.8)
    foto(nombre, titulo, piezas, elev=elev, azim=azim, zoom=0.92)

# ---------------- 1. RODILLA ----------------
ESC_R = 1.3
def sdf_rodilla(P):
    p = P / ESC_R
    # tibia: diáfisis, metáfisis ancha, meseta con dos cavidades, tuberosidad
    d = cap(p, (0, 3, 0), (0, 2, 22), 6.2, 5.6)
    d = smin(d, eli(p, (0, 1.5, 27), (13, 10, 6)), 6.0)
    d = smin(d, eli(p, (0, 1, 31), (17.5, 13, 3.6)), 3.0)                 # meseta
    d = np.maximum(d, -eli(p, (-8, 1, 35.6), (6.5, 8, 2.2)))              # cavidad medial
    d = np.maximum(d, -eli(p, (8, 1, 35.6), (6.5, 8, 2.2)))               # cavidad lateral
    d = smin(d, eli(p, (0, -7.5, 23), (5, 4, 7)), 3.0)                    # tuberosidad
    d = smin(d, cap(p, (13.5, 6, 2), (13, 6, 25), 2.8, 2.6), 1.5)         # peroné
    d = smin(d, eli(p, (13.5, 5.5, 27.5), (4.2, 4.2, 4.6)), 2.0)
    # fémur: diáfisis, metáfisis, cóndilos con escotadura atrás y tróclea adelante
    f = cap(p, (0, 4, 54), (0, 6, 78), 8.0, 7.2)
    f = smin(f, eli(p, (0, 2, 48), (16, 11, 9)), 7.0)
    f = smin(f, eli(p, (-8.5, 2, 41), (8, 12, 8.2)), 3.0)
    f = smin(f, eli(p, (8.5, 2, 41), (8, 12, 8.2)), 3.0)
    f = np.maximum(f, -cap(p, (0, 12, 36), (0, 6, 42), 3.4))              # escotadura intercondílea
    f = np.maximum(f, -cap(p, (0, -14, 47), (0, -6, 41), 3.2))            # tróclea
    d = smin(d, f, 1.0)
    rot = eli(p, (0, -11, 44), (7.5, 3.6, 9.5))                           # rótula
    d = smin(d, rot, 1.6)
    d = smin(d, cap(p, (0, -9.5, 35), (0, -8, 25), 2.8, 2.4), 1.5)        # tendón rotuliano
    d = smin(d, cap(p, (0, -10, 53), (0, -6, 62), 3.2, 2.6), 2.0)         # tendón del cuádriceps
    d = smin(d, eli(p, (0, 3, 0), (11, 11, 3)), 3.0)
    return d * ESC_R

def sdf_meniscos(P):
    p = P / ESC_R
    anillo = eli(p, (0, 1, 35.0), (17, 12.5, 1.5))
    return np.maximum(anillo, -eli(p, (0, 1, 35.0), (9.5, 6.5, 3))) * ESC_R

def rodilla():
    men = malla_sdf(sdf_meniscos, (-26, -20, 41), (26, 20, 50), 0.4)
    montar("5-rodilla", "Rodilla: fémur, tibia, peroné, rótula y meniscos",
           sdf_rodilla, (-30, -26, 0), (30, 26, 108), 0.45, -36, extra_colores=[(men, VERDE)], azim=-52, elev=14)

# ---------------- 2. CORREDOR ----------------
def miembro(p, pts, r0, r1, k=1.6):
    d = 1e9; n = len(pts) - 1
    for i in range(n):
        ra = r0 + (r1 - r0) * i / n; rb = r0 + (r1 - r0) * (i + 1) / n
        d = smin(d, cap(p, pts[i], pts[i + 1], ra, rb), k) if i else cap(p, pts[i], pts[i + 1], ra, rb)
    return d

def sdf_corredor(p):
    d = eli(p, (13, 0, 93), (4.6, 4.2, 5.4))                                     # cabeza
    d = smin(d, cap(p, (11, 0, 87), (10, 0, 84), 2.0), 1.5)                      # cuello
    torso = smin(cap(p, (9, 0, 80), (2, 0, 60), 6.2, 4.4, esc=(1, 1.45, 1)),
                 eli(p, (8, 0, 77), (5.5, 8, 5.5)), 3.0)                         # pecho ancho, cintura fina
    d = smin(d, torso, 2.0)
    d = smin(d, eli(p, (1, 0, 57), (5.5, 7, 5)), 3.0)                            # cadera
    # brazos (el contrario a la pierna adelantada va adelante)
    d = smin(d, miembro(p, [(8, 6.5, 80), (16, 7, 70), (25, 6.5, 77)], 2.3, 1.6), 1.6)
    d = smin(d, miembro(p, [(8, -6.5, 80), (-3, -7, 72), (0, -6.5, 63)], 2.3, 1.6), 1.6)
    # pierna adelantada: muslo al frente, pierna hacia atrás, pie
    d = smin(d, miembro(p, [(2, -4, 56), (19, -4, 46), (15, -4, 28), (22, -4, 26)], 4.0, 2.0), 2.0)
    # pierna de atrás: empuja con la punta del pie
    d = smin(d, miembro(p, [(0, 4, 56), (-8, 4, 35), (-21, 4, 13), (-15, 4, 1.5)], 4.0, 2.0), 2.0)
    # trazo del logo que sostiene la figura
    pts = [(-38, 0, 1.2), (-22, 0, 1.8), (-6, 0, 5), (10, 0, 12), (24, 0, 22)]
    sw = miembro(p, pts, 2.8, 1.4, k=1.2)
    sw = np.maximum(sw, np.abs(p[:, 1]) - 1.6)                                   # cinta delgada
    d = smin(d, sw, 1.5)
    return smin(d, eli(p, (-15, 3, 0), (7, 6, 2)), 2.0)

def corredor():
    montar("6-corredor", "El corredor: el logo de Rehavité en 3D", sdf_corredor, (-44, -14, 0), (34, 14, 102), 0.4, -30, azim=-90, elev=8)

# ---------------- 3. MANO CON PELOTA ----------------
BOLA = (6, 0, 52, 15)
def sdf_mano(p):
    bx, by, bz, br = BOLA
    k = 2.5
    d = cap(p, (-22, 0, 0), (-16, 0, 34), 10.5, 8.5, esc=(1, 0.8, 1))      # antebrazo / muñeca
    d = smin(d, eli(p, (-10, 0, 46), (6.5, 14, 13)), 5)                    # palma
    # 4 dedos que envuelven la pelota (por arriba hacia el frente)
    for i, yy in enumerate((-9.5, -3.2, 3.2, 9.5)):
        largo = (1.0, 1.08, 1.03, 0.85)[i]
        prev = None
        for t in np.linspace(0, 1, 5):
            ang = math.radians(150 - 125 * t * largo)
            rr = br + 3.0
            q = (bx + rr * math.cos(ang), yy * (1 - 0.15 * t), bz + rr * math.sin(ang))
            if prev is not None:
                d = smin(d, cap(p, prev, q, 3.1 - 0.5 * t, 2.9 - 0.5 * t), 1.6)
            prev = q
        d = smin(d, cap(p, (-8, yy * 1.1, 56), (bx + (br + 3) * math.cos(math.radians(150)), yy, bz + (br + 3) * math.sin(math.radians(150))), 3.2), 2.5)
    # pulgar por debajo, del otro lado
    prev = (-12, -12, 40)
    for t in np.linspace(0.2, 1, 4):
        ang = math.radians(-160 + 90 * t)
        q = (bx + (br + 3.2) * math.cos(ang) * 0.95, -12 + 6 * t, bz + (br + 3.2) * math.sin(ang))
        d = smin(d, cap(p, prev, q, 3.6 - 0.6 * t, 3.4 - 0.6 * t), 1.8)
        prev = q
    d = np.maximum(d, -(esfera(p, (bx, by, bz), br + 0.3)))                # la mano no se mete en la pelota
    return smin(d, eli(p, (-22, 0, 0), (14, 11, 3)), 3)

def mano():
    bx, by, bz, br = BOLA
    bola = mf.Manifold.sphere(br, 96).translate((bx, by, bz))
    montar("7-mano", "Mano con pelota de terapia", sdf_mano, (-36, -24, 0), (28, 24, 80), 0.45, -36,
           extra_colores=[(bola, VERDE)], azim=-108)

if __name__ == "__main__":
    elegidos = sys.argv[1:] or ["1", "2", "3"]
    for k, f in (("1", rodilla), ("2", corredor), ("3", mano)):
        if k in elegidos:
            t0 = time.time(); f(); print("listo", f.__name__, f"{time.time() - t0:.0f} s")
