"""Variantes del tarjetero columna (bocetos para elegir)."""
import math, os, sys
import numpy as np
import manifold3d as mf
AQUI = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(AQUI, "modelo.py")).read()
# reutiliza las funciones de anatomía y texto del modelo (sin correr el modelo completo)
ini = src.index("# ================= SDF de una vértebra lumbar =================")
fin = src.index("ANGULOS = [-7, -2.5, 2.0, 6.0]")
cab = src[:src.index("# ================= SDF de una vértebra lumbar =================")]
exec(compile(cab.replace("AQUI = os.path.dirname(os.path.abspath(__file__))", ""), "cab", "exec"))
exec(compile(src[ini:fin], "sdf", "exec"))
i2 = src.index("def elipse(a_, b_, n=200):"); f2 = src.index("# óvalo con canto superior")
exec(compile(src[i2:f2], "geo", "exec"))
i3 = src.index("def texto(s_, alto, fuente):"); f3 = src.index("t_marca = affinity.translate(")
exec(compile(src[i3:f3], "txt", "exec"))
i4 = src.index("def engrosar(g, minimo=0.4):"); f4 = src.index("t_sub = engrosar(t_sub)")
exec(compile(src[i4:f4], "eng", "exec"))

MARFIL, TEXTO_C, TARJ_C, VERDE, NOGAL = "#eee6d6", "#4a4a48", "#1f4f59", "#2f6f73", "#5b3a26"

def base_ovalo(a, b, H, rc=3.0):
    m = ext_xy(elipse(a - 0.6, b - 0.6), 0, 0.6) + ext_xy(elipse(a, b), 0.6, H - 0.6 - rc)
    for k in range(1, 25):
        th0, th1 = (k - 1) / 24 * math.pi / 2, k / 24 * math.pi / 2
        z0 = H - rc + rc * math.sin(th0); z1 = H - rc + rc * math.sin(th1)
        ins = rc * (1 - math.cos(th1))
        m = m + ext_xy(elipse(a - ins, b - ins), z0, z1 - z0 + 0.001)
    return m

def grabado_frente(base, a, b, H, z_marca, t_m=8.4, t_s=3.4):
    t1 = affinity.translate(texto(MARCA, t_m, F_MARCA), 0, z_marca)
    t2 = engrosar(affinity.translate(texto(SUB, t_s, F_SUB), 0, z_marca - t_s - 1.6))
    pr = ext_xz(unary_union([t1, t2]), -b - 5, 30)
    g = pr ^ (base - ext_xy(elipse(a - 0.6, b - 0.6), -1, 60))
    return base - g, g

def ranura_tarjetas(base, x0, y0, y1, H):
    return base - mf.Manifold.cube((93, y1 - y0, 10)).translate((x0 - 46.5, y0, H - 7))

def tarjetas_3d(xc, y_atras, z0, n=12, ang=10, logo=True):
    out = []
    for k in range(n):
        t = mf.Manifold.cube((90, 0.38, 50)).translate((-45, -0.38 - k * 0.4, 0)).rotate((-ang, 0, 0))
        out.append((t.translate((xc, y_atras, z0)), TARJ_C, {"aristas": False, "rugosidad": 0.8}))
    if logo:
        lg = unary_union([texto(MARCA, 9, F_MARCA), affinity.translate(texto(SUB, 2.6, F_SUB), 0, -4.5)])
        l3 = ext_xz(affinity.translate(lg, 8, 18), 0, 0.3).rotate((-ang, 0, 0)).translate((xc, y_atras - n * 0.4 - 0.32, z0))
        out.append((l3, MARFIL, {"aristas": False}))
    return out

def columna_sdf(angulos, despl, esc, paso=0.5, z0=6.0):
    H_V, H_D = 14.0 * esc, 4.6 * esc
    def f(P):
        d = np.full(len(P), 1e9); z = z0
        for i, (ang, dx) in enumerate(zip(angulos, despl)):
            q = P - np.array([dx, 0, z])
            cs, sn = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
            q = np.stack([cs * q[:, 0] + sn * q[:, 2], q[:, 1], -sn * q[:, 0] + cs * q[:, 2]], axis=-1)
            d = np.minimum(d, sdf_vertebra(q, esc))
            z += H_V
            if i < len(angulos) - 1:
                d = smin(d, sdf_disco(P, np.array([dx + 0.6 * esc, 0, z + H_D / 2]), (ang + angulos[i + 1]) / 2, esc, H_D + 1.2 * esc), 1.2 * esc)
                z += H_D
        ped = sdf_disco(P, np.array([0.0, 0, z0 / 2]), 0, esc * 1.08, z0 + 1.0)
        return smin(d, ped, 1.5)
    alto = z0 + len(angulos) * H_V + (len(angulos) - 1) * H_D
    m = malla_sdf(f, (-50 * esc, -33 * esc, 0), (20 * esc + max(despl), 33 * esc, alto + 12 * esc), paso)
    return m ^ mf.Manifold.cube((600, 600, 600)).translate((-300, -300, 0))

def discos_sdf(angulos, despl, esc, paso=0.5, z0=6.0):
    """Solo los discos (para pintarlos de otro color en la vista)."""
    H_V, H_D = 14.0 * esc, 4.6 * esc
    def f(P):
        d = np.full(len(P), 1e9); z = z0
        for i, (ang, dx) in enumerate(zip(angulos, despl)):
            z += H_V
            if i < len(angulos) - 1:
                d = np.minimum(d, sdf_disco(P, np.array([dx + 0.6 * esc, 0, z + H_D / 2]), (ang + angulos[i + 1]) / 2, esc * 1.03, H_D))
                z += H_D
        return d
    alto = z0 + len(angulos) * H_V + (len(angulos) - 1) * H_D
    return malla_sdf(f, (-20 * esc, -20 * esc, 0), (20 * esc + max(despl), 20 * esc, alto), paso)

def ondas_ico(x, y, H):
    g = [Point(x - 4, y).buffer(1.1, 24)]
    for rr in (3.5, 6.0, 8.5):
        g.append(LineString([(x - 4 + rr * math.cos(t), y + rr * math.sin(t)) for t in np.linspace(-0.8, 0.8, 30)]).buffer(0.5, cap_style=1))
    return ext_xy(unary_union(g), H - 0.4, 1)

mesa = mf.Manifold.cube((1200, 900, 20)).translate((-600, -450, -20))
def foto(nombre, titulo, piezas, **kw):
    ms = [a_trimesh(m) for m, _, _ in piezas] + [a_trimesh(mesa)]
    cs = [c for _, c, _ in piezas] + ["#a7865f"]
    ex = [e for _, _, e in piezas] + [{"aristas": False, "encuadre": False, "rugosidad": 0.6}]
    render(ms, os.path.join(AQUI, f"variante-{nombre}.png"), titulo, colores=cs, extras=ex, fondo="#efebe6", **kw)

# ---------- 1. ESCULTURA: 3 vértebras grandes ----------
def escultura():
    a, b, H = 84, 52, 18
    base = base_ovalo(a, b, H)
    base, g = grabado_frente(base, a, b, H, 7.2)
    base = ranura_tarjetas(base, 30, 18, 35, H) - ondas_ico(50, -28, H)
    col = columna_sdf([-6, 0, 6], [0, 2.4, 1.8], 1.4).translate((-38, -2, H))
    foto("1-escultura", "1 · Escultura: 3 vértebras grandes", [(base, MARFIL, {"rugosidad": 0.5}), (g, TEXTO_C, {"aristas": False}),
         (col, MARFIL, {"rugosidad": 0.42, "aristas": False})] + tarjetas_3d(30, 33, H - 6.8), elev=11, azim=-76, zoom=0.92)

# ---------- 2. NOGAL Y MARFIL + portaplumas ----------
def nogal():
    a, b, H = 86, 52, 18
    base = base_ovalo(a, b, H)
    base, g = grabado_frente(base, a, b, H, 7.2)
    base = ranura_tarjetas(base, 36, 18, 35, H) - ondas_ico(58, -26, H)
    pluma_hueco = mf.Manifold.cylinder(30, 6.5, 6.5, 48).rotate((14, 0, 0)).translate((-4, 36, 4))
    base = base - pluma_hueco
    angs, dsp = [-7, -2.5, 2.0, 6.0], [0.0, 2.2, 2.8, 1.6]
    col = columna_sdf(angs, dsp, 1.0).translate((-40, -4, H))
    dis = discos_sdf(angs, dsp, 1.0).translate((-40, -4, H))
    pluma = mf.Manifold.cylinder(120, 4.5, 4.5, 32).rotate((14, 0, 0)).translate((-4, 36, 6))
    foto("2-nogal", "2 · Nogal y marfil, discos verdes y portaplumas",
         [(base, NOGAL, {"rugosidad": 0.55}), (g, MARFIL, {"aristas": False}), (col, MARFIL, {"rugosidad": 0.42, "aristas": False}),
          (dis, VERDE, {"aristas": False, "rugosidad": 0.4}), (pluma, "#1c1c1c", {"aristas": False, "rugosidad": 0.3, "metal": 0.4})]
         + tarjetas_3d(36, 33, H - 6.8), elev=12, azim=-74, zoom=0.92)

# ---------- 3. UNA SOLA VÉRTEBRA (vista axial) ----------
def una_vertebra():
    a, b, H = 70, 62, 14
    base = base_ovalo(a, b, H)
    base, g = grabado_frente(base, a, b, H, 5.4, t_m=6.6, t_s=2.9)
    base = ranura_tarjetas(base, 0, 30, 46, H)
    esc = 2.15
    V = malla_sdf(lambda P: sdf_vertebra(P, esc), (-52 * esc, -33 * esc, -8 * esc), (16 * esc, 33 * esc, 24 * esc), 0.55)
    # acostada: el cuerpo vertebral mira al frente (-y) y el canal medular hacia arriba de la vista
    V = V.rotate((0, 0, -90)).rotate((0, 0, 0))
    bb = V.bounding_box()
    V = V.translate((0, -12 - (bb[1] + bb[4]) / 2 + 0, H - bb[2] + 0))
    V = V ^ mf.Manifold.cube((400, 400, 400)).translate((-200, -200, H))
    # la vértebra se "acuesta": la aplastamos un poco para que sea una pieza baja y estable
    V = V.scale((1, 1, 0.62)).translate((0, 0, H * (1 - 0.62)))
    foto("3-una-vertebra", "3 · Una vértebra: el NFC va dentro del cuerpo vertebral",
         [(base, MARFIL, {"rugosidad": 0.5}), (g, TEXTO_C, {"aristas": False}), (V, MARFIL, {"rugosidad": 0.4, "aristas": False})]
         + tarjetas_3d(0, 44, H - 6.8), elev=30, azim=-82, zoom=0.92)

# ---------- 4. COLUMNA COMPLETA EN S ----------
def completa():
    a, b, H = 92, 50, 18
    base = base_ovalo(a, b, H)
    base, g = grabado_frente(base, a, b, H, 7.2)
    base = ranura_tarjetas(base, 34, 18, 35, H) - ondas_ico(60, -26, H)
    n = 12
    angs = [-math.degrees(math.atan(13 * 2 * math.pi / (n * 13.5) * math.cos(2 * math.pi * k / (n - 1) + 0.4))) for k in range(n)]
    dsp = [13 * math.sin(2 * math.pi * k / (n - 1) + 0.4) for k in range(n)]
    dsp = [d - min(dsp) for d in dsp]
    esc_k = 0.72
    col = columna_sdf(angs, dsp, esc_k, paso=0.4).translate((-48, -2, H))
    foto("4-completa", "4 · Columna completa en S", [(base, MARFIL, {"rugosidad": 0.5}), (g, TEXTO_C, {"aristas": False}),
         (col, MARFIL, {"rugosidad": 0.42, "aristas": False})] + tarjetas_3d(34, 33, H - 6.8), elev=10, azim=-72, zoom=0.92)

if __name__ == "__main__":
    elegidos = sys.argv[1:] or ["1", "2", "3", "4"]
    for k, f in (("1", escultura), ("2", nogal), ("3", una_vertebra), ("4", completa)):
        if k in elegidos:
            t0 = time.time(); f(); print("listo", f.__name__, f"{time.time() - t0:.0f} s")
