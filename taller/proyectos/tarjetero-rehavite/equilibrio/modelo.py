"""Tarjetero Rehavité "Equilibrio" — columna de piedras pulidas en equilibrio.

Piezas: base (piedra aplanada con ranura, texto grabado y NFC) + torre (6 "vértebras-piedra" y discos).
    python3 taller/proyectos/tarjetero-rehavite/equilibrio/modelo.py
"""
import math, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
VAR = os.path.join(AQUI, "..", "columna", "variantes.py")
exec(open(VAR).read().split('if __name__ == "__main__":')[0].replace("AQUI = os.path.dirname(os.path.abspath(__file__))", "AQUI = os.path.join(r'%s', '..', 'columna')" % AQUI))
AQUI = os.path.dirname(os.path.abspath(__file__))

# ---------------- Parámetros ----------------
BASE = dict(a=84, b=50, h=22, n=2.6, r=4.5)        # superelipse, alto, radio del canto
N_PIEDRAS = 6
X_TORRE, Y_TORRE = -40, -4
NFC = dict(diam=25.0, grosor=1.0, holgura=0.4, tapa=0.6, x=48, y=-24)
MARFIL, VERDE_P, NOGAL_P = "#efe8db", "#2c6a6e", "#6b4a33"
# --------------------------------------------

def sdf_superelipse2d(x, y, a_, b_, n):
    """Aproximación de distancia a una superelipse |x/a|^n + |y/b|^n = 1."""
    k = (np.abs(x / a_) ** n + np.abs(y / b_) ** n) ** (1 / n)
    return (k - 1) * min(a_, b_)

def sdf_base(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    a_, b_, h, n, r = BASE["a"], BASE["b"], BASE["h"], BASE["n"], BASE["r"]
    d2 = sdf_superelipse2d(x, y, a_ - r, b_ - r, n)
    dz = np.abs(z - h / 2) - (h / 2 - r)
    q0, q1 = np.maximum(d2, 0), np.maximum(dz, 0)
    return np.sqrt(q0 ** 2 + q1 ** 2) + np.minimum(np.maximum(d2, dz), 0) - r

def sdf_piedra(p, c, w, dpt, h, giro):
    """Piedra pulida tipo vértebra: almohada elíptica + cola suave atrás."""
    q = p - c
    cs, sn = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    q = np.stack([cs * q[:, 0] - sn * q[:, 1], sn * q[:, 0] + cs * q[:, 1], q[:, 2]], axis=-1)
    # almohada: superelipse en planta, bordes redondos
    d2 = sdf_superelipse2d(q[:, 0], q[:, 1], dpt / 2, w / 2, 2.3)
    rr = h * 0.48
    dz = np.abs(q[:, 2]) - (h / 2 - rr)
    q0, q1 = np.maximum(d2 + rr * 0.6, 0), np.maximum(dz, 0)
    alm = np.sqrt(q0 ** 2 + q1 ** 2) + np.minimum(np.maximum(d2 + rr * 0.6, dz), 0) - rr
    # cola (apófisis espinosa sugerida), un poco hacia abajo
    cola = elipsoide(q, np.array([-dpt * 0.62, 0, -h * 0.12]), (dpt * 0.42, w * 0.13, h * 0.36))
    # "alas" (apófisis transversas sugeridas), muy suaves
    alas = elipsoide(q, np.array([-dpt * 0.18, 0, h * 0.05]), (dpt * 0.22, w * 0.68, h * 0.26))
    d = smin(alm, cola, h * 0.35)
    return smin(d, alas, h * 0.3)

def piedras():
    out = []
    z = 0.0
    for k in range(N_PIEDRAS):
        f = 1 - 0.36 * k / (N_PIEDRAS - 1)
        w, dpt, h = 40 * f, 27 * f, 12.5 * f
        x = 3.5 * math.sin(k / (N_PIEDRAS - 1) * 1.6 * math.pi + 0.3)
        giro = (-1) ** k * 4
        z_c = z + h / 2
        out.append(dict(c=(x, 0, z_c), w=w, d=dpt, h=h, giro=giro))
        z += h + (2.4 * f if k < N_PIEDRAS - 1 else 0)
    return out, z
PIEDRAS, ALTO_TORRE = piedras()

def sdf_torre(P):
    d = np.full(len(P), 1e9)
    for s in PIEDRAS:
        d = np.minimum(d, sdf_piedra(P, np.array(s["c"]), s["w"], s["d"], s["h"], s["giro"]))
    # discos entre piedras (parte de la torre: la une)
    for s0, s1 in zip(PIEDRAS, PIEDRAS[1:]):
        zc = (s0["c"][2] + s0["h"] / 2 + s1["c"][2] - s1["h"] / 2) / 2
        xc = (s0["c"][0] + s1["c"][0]) / 2
        disco = elipsoide(P, np.array([xc, 0, zc]), (s1["d"] * 0.34, s1["w"] * 0.34, 2.2))
        d = smin(d, disco, 1.2)
    return d

def sdf_discos(P):
    d = np.full(len(P), 1e9)
    for s0, s1 in zip(PIEDRAS, PIEDRAS[1:]):
        zc = (s0["c"][2] + s0["h"] / 2 + s1["c"][2] - s1["h"] / 2) / 2
        xc = (s0["c"][0] + s1["c"][0]) / 2
        d = np.minimum(d, elipsoide(P, np.array([xc, 0, zc]), (s1["d"] * 0.36, s1["w"] * 0.36, 2.0)))
    return d

# ---------- geometría ----------
t0 = time.time()
a_, b_, H = BASE["a"], BASE["b"], BASE["h"]
base = malla_sdf(sdf_base, (-a_ - 2, -b_ - 2, -1), (a_ + 2, b_ + 2, H + 1), 0.45)
torre = malla_sdf(sdf_torre, (-36, -26, -8), (36, 26, ALTO_TORRE + 4), 0.35)
torre = torre.translate((0, 0, -1.5)) ^ mf.Manifold.cube((300, 300, 300)).translate((-150, -150, 0))     # asiento plano y ancho
torre = torre + mf.Manifold.cylinder(8, 4.0, 4.0, 48).translate((0, 0, -8))     # espiga
discos = malla_sdf(sdf_discos, (-20, -20, 0), (20, 20, ALTO_TORRE), 0.3).translate((0, 0, -1.5))
print(f"geometría en {time.time() - t0:.0f} s | torre {ALTO_TORRE:.0f} mm, {len(torre.decompose())} pieza(s)")

# ranura de tarjetas (recargadas 8°) y respaldo integrado en la piedra
ranura = mf.Manifold.cube((93, 13, 12)).translate((-46.5, 0, 0)).rotate((-8, 0, 0)).translate((30, 20, H - 9))
base = base - ranura
base = base - mf.Manifold.cylinder(8.5, 4.25, 4.25, 48).translate((X_TORRE, Y_TORRE, H - 8.2))
# texto en el canto del frente (zona recta del canto: de z=r a z=H-r)
t1 = affinity.translate(texto(MARCA, 8.0, F_MARCA), 0, 8.6)
t2 = engrosar(affinity.translate(texto(SUB, 3.3, F_SUB), 0, 4.6))
letras = unary_union([t1, t2])
prisma = ext_xz(letras, -b_ - 6, 30)
cascaron = base - malla_sdf(lambda P: sdf_base(P) + 0.6, (-a_ - 2, -b_ - 2, -1), (a_ + 2, b_ + 2, H + 1), 0.45)
grabado = prisma ^ cascaron
base = base - grabado
# NFC + ícono discreto
z_t = H - NFC["tapa"]; z_f = z_t - NFC["grosor"]
base = base - mf.Manifold.cylinder(NFC["grosor"], NFC["diam"] / 2 + NFC["holgura"], NFC["diam"] / 2 + NFC["holgura"], 96).translate((NFC["x"], NFC["y"], z_f))
base = base - ondas_ico(NFC["x"], NFC["y"], H)
capa_pausa = int(round((z_t - 0.2) / 0.2)) + 2

# ---------- revisiones ----------
torre_en = torre.translate((X_TORRE, Y_TORRE, H))
hueco = mf.Manifold.cylinder(8.5, 4.25, 4.25, 48).translate((X_TORRE, Y_TORRE, H - 8.2))
print(f"Torre sobre base: interferencia {(torre_en ^ (base)).volume():.2f} mm³")
pila = mf.Manifold.cube((90, 0.35 * 30, 50)).translate((-45, -0.35 * 30, 0)).rotate((-8, 0, 0)).translate((30, 32, H - 8.6))
print(f"30 tarjetas: choque con base {(pila ^ base).volume():.2f} mm³, con torre {(pila ^ torre_en).volume():.2f} mm³")
print(f">>> NFC de Z {z_f:.2f} a {z_t:.2f} | PAUSA antes de la capa {capa_pausa} (Z = {0.2 * capa_pausa:.2f} mm)")

exportar(base, os.path.join(AQUI, "base"))
exportar(torre, os.path.join(AQUI, "torre"))
exportar(grabado, os.path.join(AQUI, "texto-relleno"))
exportar(discos.translate((0, 0, 0)), os.path.join(AQUI, "discos-solo-color"))

# ---------- fotos de estudio ----------
def estudio(color_fondo):
    piso = mf.Manifold.cube((1400, 900, 10)).translate((-700, -300, -10))
    # fondo continuo (curva entre piso y pared)
    curva = mf.Manifold.cylinder(1400, 260, 260, 96).rotate((0, 90, 0)).translate((-700, 600, 260))
    caja = mf.Manifold.cube((1400, 260, 260)).translate((-700, 340, 0))
    sweep = (caja - curva) + mf.Manifold.cube((1400, 10, 900)).translate((-700, 600, 260))
    return [(piso, color_fondo), (sweep, color_fondo)]

def tarjetas(n=16):
    out = []
    for k in range(n):
        t = mf.Manifold.cube((90, 0.38, 50)).translate((-45, -0.38 - k * 0.4, 0)).rotate((-8, 0, 0))
        out.append(t.translate((30, 32, H - 8.6)))
    lg = unary_union([texto(MARCA, 9, F_MARCA), affinity.translate(texto(SUB, 2.6, F_SUB), 0, -4.5)])
    l3 = ext_xz(affinity.translate(lg, 8, 18), 0, 0.3).rotate((-8, 0, 0)).translate((30, 32 - n * 0.4 - 0.32, H - 8.6))
    return out, l3

def foto_final(nombre, titulo, c_base, c_torre, c_disco, c_texto, fondo, **kw):
    tj, logo = tarjetas()
    piezas = [(base, c_base, {"rugosidad": 0.38, "suave": True, "aristas": False}), (grabado, c_texto, {"aristas": False}),
              (torre_en, c_torre, {"rugosidad": 0.3, "aristas": False, "suave": True}),
              (discos.translate((X_TORRE, Y_TORRE, H)), c_disco, {"rugosidad": 0.35, "aristas": False, "suave": True})]
    piezas += [(t, TARJ_C, {"aristas": False, "rugosidad": 0.85}) for t in tj] + [(logo, MARFIL, {"aristas": False})]
    est = estudio(fondo)
    ms = [a_trimesh(m) for m, _, _ in piezas] + [a_trimesh(m) for m, _ in est]
    cs = [c for _, c, _ in piezas] + [c for _, c in est]
    ex = [e for _, _, e in piezas] + [{"aristas": False, "encuadre": False, "rugosidad": 0.9}] * len(est)
    render(ms, os.path.join(AQUI, f"{nombre}.png"), titulo, colores=cs, extras=ex, fondo=fondo, **kw)

foto_final("foto-marfil", "Equilibrio — marfil y verde Rehavité", MARFIL, MARFIL, VERDE_P, "#3d3d3b", "#e9e2d8",
           elev=12, azim=-70, zoom=0.86, ambiente=1.0, sol=2.0)
foto_final("foto-nogal", "Equilibrio — base nogal, torre marfil", NOGAL_P, MARFIL, VERDE_P, MARFIL, "#ded6cb",
           elev=12, azim=-70, zoom=0.86, ambiente=1.0, sol=2.0)
foto_final("foto-detalle", "Detalle: piedras pulidas y discos", MARFIL, MARFIL, VERDE_P, "#3d3d3b", "#e9e2d8",
           elev=6, azim=-118, zoom=0.5, objetivo=[X_TORRE, Y_TORRE, H + ALTO_TORRE * 0.55], ambiente=1.0, sol=2.0)
