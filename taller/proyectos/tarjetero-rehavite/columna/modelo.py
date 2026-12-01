"""Tarjetero Rehavité — segmento lumbar escultórico sobre base ovalada, con NFC.

Dos piezas:
  - columna: 4 vértebras lumbares orgánicas + discos, con espiga abajo.
  - base: óvalo con "Rehavité / MEDICINA DE REHABILITACIÓN" grabado en el canto del frente,
    ranura para tarjetas, hueco para la columna y etiqueta NFC escondida (pausa).
Opcional: texto-relleno (inlay) para imprimir el texto de otro color con AMS.
    python3 taller/proyectos/tarjetero-rehavite/columna/modelo.py
"""
import math, os, sys, time
import numpy as np
import manifold3d as mf
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon, Point, box, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from lib.util3d import exportar, render, a_trimesh

AQUI = os.path.dirname(os.path.abspath(__file__))
# ---------------- Parámetros (mm) ----------------
MARCA, SUB = "Rehavité", "MEDICINA DE REHABILITACIÓN"
F_MARCA = "/usr/share/fonts/opentype/inter/InterDisplay-Regular.otf"
F_SUB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
BASE = dict(a=80, b=50, h=18)          # óvalo: semiejes y alto
TARJETA = (90, 50)
NFC = dict(diam=25.0, grosor=1.0, holgura=0.4, tapa=0.6, x=42, y=-26)
GRABADO = 0.6
CAPA, PRIMERA = 0.2, 0.2
ESC = 1.0                               # escala de la columna
X_COL = -36                             # posición de la columna en la base
# -------------------------------------------------
a, b, H = BASE["a"], BASE["b"], BASE["h"]

# ================= SDF de una vértebra lumbar =================
def capsula(p, a_, b_, r):
    pa = p - a_; ba = b_ - a_
    h = np.clip(np.sum(pa * ba, axis=-1) / np.dot(ba, ba), 0, 1)
    return np.linalg.norm(pa - np.outer(h, ba), axis=-1) - r

def smin(d1, d2, k):
    h = np.clip(0.5 + 0.5 * (d2 - d1) / k, 0, 1)
    return d2 * (1 - h) + d1 * h - k * h * (1 - h)

def caja_redonda(p, c, half, r, rot_y=0.0):
    q = p - c
    if rot_y:
        cs, sn = math.cos(math.radians(rot_y)), math.sin(math.radians(rot_y))
        q = np.stack([cs * q[:, 0] + sn * q[:, 2], q[:, 1], -sn * q[:, 0] + cs * q[:, 2]], axis=-1)
    d = np.abs(q) - (np.array(half) - r)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(np.max(d, axis=-1), 0) - r

def capsula_e(p, a_, b_, r0, r1=None, esc=(1, 1, 1)):
    """Cápsula (o cono redondeado) con escala anisotrópica: esc>1 la hace más delgada en ese eje."""
    e = np.array(esc, float)
    q = p * e; A = a_ * e; B = b_ * e
    pa = q - A; ba = B - A
    h = np.clip(np.sum(pa * ba, axis=-1) / np.dot(ba, ba), 0, 1)
    r = r0 if r1 is None else r0 + (r1 - r0) * h
    return (np.linalg.norm(pa - np.outer(h, ba), axis=-1) - r) / e.max()

def elipsoide(p, c, r):
    q = (p - c) / np.array(r)
    k0 = np.linalg.norm(q, axis=-1)
    return (k0 - 1) * min(r)

def sdf_vertebra(P, s=1.0):
    """Vértebra lumbar en coordenadas locales: frente = +x, arriba = +z, base del cuerpo en z=0."""
    p = P / s
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    A = lambda *v: np.array(v, float)
    h = 14.0
    cint = 1 - 0.10 * np.sin(np.pi * np.clip(z / h, 0, 1))
    rx, ry = 11.5 * cint, 15.5 * cint
    xr = np.where(x < -5, (x + 5) * 1.35 - 5, x)                      # cara posterior aplanada (riñón)
    d_e = (np.sqrt((xr / rx) ** 2 + (y / ry) ** 2) - 1) * np.minimum(rx, ry)
    dz = np.abs(z - h / 2) - h / 2
    r_b = 1.8
    q0, q1 = np.maximum(d_e + r_b, 0), np.maximum(dz + r_b, 0)
    d = np.sqrt(q0 ** 2 + q1 ** 2) + np.minimum(np.maximum(d_e + r_b, dz + r_b), 0) - r_b
    k = 2.6
    for sy in (-1, 1):
        d = smin(d, capsula_e(p, A(-8, 7.5 * sy, 9.5), A(-17, 8.5 * sy, 9.5), 3.6, 3.2, esc=(1, 1, 0.85)), k)   # pedículo
        d = smin(d, capsula_e(p, A(-17, 8.5 * sy, 9.0), A(-25, 2.5 * sy, 7.0), 3.0, 2.6, esc=(1, 1.25, 0.8)), k)  # lámina
        d = smin(d, capsula_e(p, A(-16, 9.5 * sy, 10), A(-19, 25.5 * sy, 12.0), 3.1, 1.9, esc=(1, 1, 1.45)), k)   # transversa (aplanada)
        d = smin(d, elipsoide(p, A(-20.5, 9.5 * sy, 17.5), (3.6, 3.0, 4.2)), k)                                   # articular superior
        d = smin(d, capsula_e(p, A(-18.5, 8.8 * sy, 11.5), A(-20.5, 9.5 * sy, 16.5), 3.0), k)
        d = smin(d, elipsoide(p, A(-25.0, 6.0 * sy, -2.0), (3.2, 2.6, 4.0)), k)                                   # articular inferior
        d = smin(d, capsula_e(p, A(-23.5, 5.0 * sy, 6.5), A(-25.0, 6.0 * sy, 0.0), 2.8), k)
    # apófisis espinosa: hacha que se ensancha hacia atrás, delgada de lado
    d = smin(d, capsula_e(p, A(-24, 0, 7.0), A(-37, 0, 4.5), 3.6, 4.2, esc=(1, 1.9, 0.75)), 3.0)
    d = smin(d, elipsoide(p, A(-39, 0, 4.0), (3.6, 2.4, 7.0)), 2.6)
    # canal medular
    foramen = np.sqrt(((x + 15.8) / 4.2) ** 2 + (y / 5.8) ** 2) - 1
    d = np.maximum(d, -foramen * 4.2)
    return d * s

def sdf_disco(P, c, ang, s=1.0, h=4.6):
    """Disco: cilindro elíptico abultado, inclinado ang grados alrededor de y."""
    q = P - c
    cs, sn = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
    q = np.stack([cs * q[:, 0] + sn * q[:, 2], q[:, 1], -sn * q[:, 0] + cs * q[:, 2]], axis=-1)
    zz = q[:, 2]
    bul = 1 + 0.05 * np.cos(np.pi * np.clip(zz / (h / 2), -1, 1))
    d_e = (np.sqrt((q[:, 0] / (10.6 * s * bul)) ** 2 + (q[:, 1] / (14.4 * s * bul)) ** 2) - 1) * 10.6 * s
    dz = np.abs(zz) - h / 2
    return np.maximum(d_e, dz - 0.0)

def a_manifold(V, lo, paso):
    from skimage.measure import marching_cubes
    Vp = np.pad(V, 1, constant_values=-10.0)
    verts, faces, _, _ = marching_cubes(Vp, level=0.0, spacing=(paso, paso, paso))
    verts = verts + np.array(lo) - paso
    mesh = mf.Mesh(vert_properties=np.asarray(verts, np.float32), tri_verts=np.asarray(faces[:, ::-1], np.uint32))
    m = mf.Manifold(mesh)
    if m.volume() < 0:
        mesh = mf.Mesh(vert_properties=np.asarray(verts, np.float32), tri_verts=np.asarray(faces, np.uint32))
        m = mf.Manifold(mesh)
    return m

def malla_sdf(f, lo, hi, paso):
    lo, hi = np.array(lo, float), np.array(hi, float)
    n = ((hi - lo) / paso).astype(int) + 1
    xs, ys, zs = (lo[i] + np.arange(n[i]) * paso for i in range(3))
    G = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), axis=-1).reshape(-1, 3)
    V = np.empty(len(G))
    for i0 in range(0, len(G), 400000):
        V[i0:i0 + 400000] = -f(G[i0:i0 + 400000])
    return a_manifold(V.reshape(n), lo, paso)

ANGULOS = [-7, -2.5, 2.0, 6.0]          # lordosis lumbar
DESPL_X = [0.0, 2.2, 2.8, 1.6]
H_V, H_D = 14.0 * ESC, 4.6 * ESC
Z0 = 6.0
def sdf_columna(P):
    d = np.full(len(P), 1e9)
    z = Z0; centros = []
    for i, (ang, dx) in enumerate(zip(ANGULOS, DESPL_X)):
        q = P - np.array([dx, 0, z])
        cs, sn = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
        q = np.stack([cs * q[:, 0] + sn * q[:, 2], q[:, 1], -sn * q[:, 0] + cs * q[:, 2]], axis=-1)
        d = np.minimum(d, sdf_vertebra(q, ESC))
        z += H_V
        if i < len(ANGULOS) - 1:
            d = smin(d, sdf_disco(P, np.array([dx + 0.6, 0, z + H_D / 2]), (ang + ANGULOS[i + 1]) / 2, ESC, H_D + 1.2), 1.2)
            z += H_D
    # pedestal (sacro estilizado) bajo la vértebra inferior
    ped = sdf_disco(P, np.array([0.0, 0, Z0 / 2]), 0, ESC * 1.08, Z0 + 1.0)
    return smin(d, ped, 1.5)

t0 = time.time()
columna = malla_sdf(sdf_columna, (-48, -32, 0), (18, 32, 100), 0.4)
columna = columna ^ mf.Manifold.cube((200, 200, 200)).translate((-100, -100, 0))   # fondo plano en z=0
columna = columna + mf.Manifold.cylinder(7, 4.0, 4.0, 48).translate((0, 0, -7))       # espiga
ALTO_COL = Z0 + 4 * H_V + 3 * H_D
partes = columna.decompose()
print(f"columna en {time.time() - t0:.1f} s | alto {ALTO_COL:.0f} mm | volumen {columna.volume() / 1000:.1f} cm³ | piezas sueltas: {len(partes) - 1}")
V = malla_sdf(lambda P: sdf_vertebra(P, ESC), (-48, -32, -8), (16, 32, 24), 0.4)

# ================= base =================
def elipse(a_, b_, n=200):
    return Polygon([(a_ * math.cos(t), b_ * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])

def ext_xy(poly, z0, h):
    cs = []
    for p in getattr(poly, "geoms", [poly]):
        p = orient(p, 1.0); cs += [list(p.exterior.coords)[:-1]] + [list(q.coords)[:-1] for q in p.interiors]
    return mf.Manifold.extrude(mf.CrossSection(cs), h).translate((0, 0, z0))

def ext_xz(poly, y0, h):
    return ext_xy(poly, 0, h).transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])

# óvalo con canto superior redondeado (r=3) y chaflán abajo (0.6) contra la "pata de elefante"
capas = []
R_CANTO = 3.0
for k in range(13):
    t = k / 12
    dz = R_CANTO * (1 - math.cos(t * math.pi / 2)); inset = R_CANTO * (1 - math.sin(t * math.pi / 2)) if False else R_CANTO - math.sqrt(max(R_CANTO ** 2 - (R_CANTO - dz) ** 2, 0)) * 0 
base = ext_xy(elipse(a - 0.6, b - 0.6), 0, 0.6) + ext_xy(elipse(a, b), 0.6, H - 0.6 - R_CANTO)
for k in range(1, 25):
    th0, th1 = (k - 1) / 24 * math.pi / 2, k / 24 * math.pi / 2
    z0 = H - R_CANTO + R_CANTO * math.sin(th0); z1 = H - R_CANTO + R_CANTO * math.sin(th1)
    ins = R_CANTO * (1 - math.cos(th1))
    base = base + ext_xy(elipse(a - ins, b - ins), z0, z1 - z0 + 0.001)

# ranura para tarjetas (atrás a la derecha), recargadas 10°
y_r0, y_r1 = 16, 33
ranura = mf.Manifold.cube((TARJETA[0] + 3, y_r1 - y_r0, 10)).translate((-(TARJETA[0] + 3) / 2 + 24, y_r0, H - 7))
base = base - ranura
# respaldo bajo y curvo detrás de las tarjetas (para que se recarguen)
resp2d = Polygon([(x_, 0) for x_ in (-26, 70)] + [(70, 0)]).buffer(0)
curva = [(x_, 26 + 10 * math.sin(math.pi * (x_ + 26) / 96)) for x_ in np.linspace(-26, 70, 40)]
resp2d = Polygon([(-26, 0)] + curva + [(70, 0)]).buffer(-2.5, join_style=1).buffer(2.5, join_style=1)
respaldo = ext_xz(resp2d, 0, 3.2).rotate((-10, 0, 0)).translate((0, y_r1 + 0.5, H - 1))
respaldo = respaldo ^ ext_xy(elipse(a - 4, b - 2), 0, 80)
base = base + respaldo
# hueco para la espiga de la columna
base = base - mf.Manifold.cylinder(7.5, 4.25, 4.25, 48).translate((X_COL, 0, H - 7.2))

# texto grabado en el canto del frente
def texto(s_, alto, fuente):
    tp = TextPath((0, 0), s_, size=alto, prop=FontProperties(fname=fuente))
    g = Polygon()
    for p in sorted([Polygon(v).buffer(0) for v in tp.to_polygons(closed_only=True) if len(v) >= 3], key=lambda q: -q.area):
        g = g.symmetric_difference(p)
    bb = g.bounds
    return affinity.translate(g, -(bb[0] + bb[2]) / 2, -bb[1])
t_marca = affinity.translate(texto(MARCA, 8.4, F_MARCA), 0, 7.2)
t_sub = affinity.translate(texto(SUB, 3.4, F_SUB), 0, 2.2)
def engrosar(g, minimo=0.4):
    """Engrosa solo los trazos que no llegan al mínimo imprimible (p. ej. acentos)."""
    partes = []
    for q in getattr(g, "geoms", [g]):
        extra = 0.0
        while q.buffer(-minimo / 2).is_empty and extra < 0.4:
            q = q.buffer(0.05, join_style=1); extra += 0.05
        partes.append(q)
    return unary_union(partes)
t_sub = engrosar(t_sub)
letras = unary_union([t_marca, t_sub])
for nombre_, g_ in (("marca", t_marca), ("subtítulo", t_sub)):
    partes = list(getattr(g_, "geoms", [g_]))
    finas = sum(1 for q in partes if q.buffer(-0.2).is_empty)
    print(f"  {nombre_}: {len(partes)} trazos, {finas} con menos de 0.4 mm")
    assert finas == 0, f"{nombre_}: trazos demasiado finos para la boquilla de 0.4"
prisma = ext_xz(letras, -b - 5, 30)
cascaron = base - ext_xy(elipse(a - GRABADO, b - GRABADO), -1, 40)
grabado = prisma ^ cascaron
base = base - grabado
relleno = grabado                                  # pieza para AMS (texto de color, al ras)

# NFC: hueco + ícono discreto grabado arriba
z_tope = H - NFC["tapa"]; z_fondo = z_tope - NFC["grosor"]
base = base - mf.Manifold.cylinder(NFC["grosor"], NFC["diam"] / 2 + NFC["holgura"], NFC["diam"] / 2 + NFC["holgura"], 96).translate((NFC["x"], NFC["y"], z_fondo))
ico = [Point(NFC["x"] - 4, NFC["y"]).buffer(1.1, 24)]
for rr in (3.5, 6.0, 8.5):
    ico.append(LineString([(NFC["x"] - 4 + rr * math.cos(t), NFC["y"] + rr * math.sin(t)) for t in np.linspace(-0.8, 0.8, 30)]).buffer(0.5, cap_style=1))
base = base - ext_xy(unary_union(ico), H - 0.4, 1)
capa_pausa = int(round((z_tope - PRIMERA) / CAPA)) + 2
z_pausa = PRIMERA + (capa_pausa - 1) * CAPA

# ================= revisiones =================
col_en_base = columna.translate((X_COL, 0, H - 0.0))
choque = (col_en_base ^ (base - mf.Manifold.cylinder(7.5, 4.25, 4.25, 48).translate((X_COL, 0, H - 7.2)))).volume()
print(f"Columna sobre la base: interferencia {choque:.2f} mm³ (la espiga entra en su hueco)")
assert choque < 1.0
pila = mf.Manifold.cube((TARJETA[0], 0.35 * 30, TARJETA[1])).translate((-TARJETA[0] / 2, -0.35 * 30, 0)).rotate((-10, 0, 0)).translate((24, y_r1 - 2.0, H - 6.8))
print(f"30 tarjetas en la ranura: choque con base {(pila ^ base).volume():.2f} mm³, con columna {(pila ^ col_en_base).volume():.2f} mm³")
print(f"Base {2 * a} x {2 * b} x {H} mm | columna {ALTO_COL:.0f} mm de alto")
print(f">>> NFC: hueco de Z {z_fondo:.2f} a {z_tope:.2f}. PAUSA antes de la capa {capa_pausa} (Z = {z_pausa:.2f} mm)")

# ================= salidas =================
exportar(base, os.path.join(AQUI, "base"))
exportar(columna, os.path.join(AQUI, "columna"))
exportar(relleno, os.path.join(AQUI, "texto-relleno"))
import trimesh
esc = trimesh.Scene()
esc.add_geometry(a_trimesh(base), node_name="base"); esc.add_geometry(a_trimesh(relleno), node_name="texto")
esc.export(os.path.join(AQUI, "base-con-texto-2colores.3mf"))

# ================= vistas =================
MARFIL, TEXTO_C, TARJ_C = "#eee6d6", "#4a4a48", "#1f4f59"
def tarjetas_3d(n=14):
    out = []
    for k in range(n):
        t = mf.Manifold.cube((TARJETA[0], 0.38, TARJETA[1])).translate((-TARJETA[0] / 2, -0.38 - k * 0.4, 0)).rotate((-10, 0, 0))
        out.append(t.translate((24, y_r1 - 2.0, H - 6.8)))
    return out
logo_t = affinity.scale(texto(MARCA, 9, F_MARCA), 1, 1)
logo_s = affinity.translate(texto(SUB, 2.6, F_SUB), 0, -4.5)
logo = unary_union([affinity.translate(logo_t, 0, 0), logo_s])
logo3 = ext_xz(affinity.translate(logo, 8, 18), 0, 0.3).rotate((-10, 0, 0)).translate((24, y_r1 - 2.0 - 14 * 0.4 - 0.32, H - 6.8))
fondo = dict(fondo="#efebe6")
piezas = [base, relleno, col_en_base] + tarjetas_3d() + [logo3]
cols = [MARFIL, TEXTO_C, MARFIL] + [TARJ_C] * 14 + [MARFIL]
ex = [{"rugosidad": 0.5}, {"aristas": False}, {"rugosidad": 0.45, "aristas": False}] + [{"aristas": False, "rugosidad": 0.8}] * 14 + [{"aristas": False}]
mesa = mf.Manifold.cube((900, 700, 20)).translate((-450, -350, -20))
render([a_trimesh(m) for m in piezas] + [a_trimesh(mesa)], os.path.join(AQUI, "vista.png"), "Tarjetero Rehavité — columna lumbar",
       colores=cols + ["#9c7b5c"], extras=ex + [{"aristas": False, "encuadre": False, "rugosidad": 0.6}],
       elev=12, azim=-78, zoom=0.92, **fondo)
render([a_trimesh(m) for m in piezas] + [a_trimesh(mesa)], os.path.join(AQUI, "vista-perfil.png"), "Perfil: cuerpo vertebral, apófisis y discos",
       colores=cols + ["#9c7b5c"], extras=ex + [{"aristas": False, "encuadre": False, "rugosidad": 0.6}],
       elev=8, azim=-150, zoom=0.92, **fondo)
render([a_trimesh(V)], os.path.join(AQUI, "vertebra.png"), "Vértebra lumbar (una pieza del modelo)", colores=[MARFIL],
       extras=[{"aristas": False, "rugosidad": 0.45}], elev=35, azim=-125, zoom=0.9, **fondo)
