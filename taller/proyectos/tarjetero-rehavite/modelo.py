"""Tarjetero Rehavite con etiqueta NFC escondida — impresión 3D (Bambu P2S / A2L), PLA mate.

- Tarjetas de 9 x 5 cm paradas, recargadas a 12° (caben ~35 tarjetas).
- Al frente, una "zona de toque" con el ícono de ondas: debajo, a 0.6 mm de la superficie,
  va una etiqueta NFC (NTAG213/215). El paciente acerca el celular y abre la liga que el doctor grabe
  (WhatsApp, agenda, ubicación, reseñas en Google).
- El respaldo sube en curva de izquierda a derecha: una "curva de recuperación".
- Muesca al frente para sacar tarjetas con el pulgar.
- Texto e ícono en relieve 0.6 mm, como pieza aparte: si tienes AMS, imprímelos de otro color.

PAUSA: la impresión se pausa justo antes de tapar el hueco del NFC (ver README / salida del script).
    python3 taller/proyectos/tarjetero-rehavite/modelo.py
"""
import math, os, sys
import numpy as np
import manifold3d as mf
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon, Point, box, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from lib.util3d import exportar, render, a_trimesh

# ---------------- Parámetros (mm) ----------------
MARCA = "Rehavite"
FUENTE = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
FUENTE_SUB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
TARJETA = (90, 50)              # tarjeta mexicana estándar (ancho x alto)
HOLG_TARJETA = 3                # 1.5 mm por lado
ANCHO = TARJETA[0] + HOLG_TARJETA + 2 * 5.5     # paredes laterales de 5.5
FONDO_PAD = 34                  # zona de toque al frente
Z_PAD = 9.0                     # altura de la zona de toque
LABIO = (5.0, 17.0)             # grosor y altura del labio que detiene las tarjetas
FONDO_RANURA = 14.0             # espacio para tarjetas (~35 tarjetas de 0.35 mm)
PISO = 5.5                      # piso de la ranura
INCLINACION = 12                # grados del respaldo
RESPALDO = 5.0                  # grosor del respaldo
ALTO_RESP = (25.0, 38.0)        # alto del respaldo a la izquierda y a la derecha (curva de recuperación)
NFC = dict(diam=25.0, grosor=1.0, holgura=0.4, tapa=0.6)  # etiqueta tipo moneda 25 mm (calcomanía: grosor 0.4)
RELIEVE = 0.6
CAPA, PRIMERA = 0.2, 0.2        # altura de capa del perfil "0.20mm Standard"
# -------------------------------------------------
W = ANCHO
y_labio = FONDO_PAD
y_ranura0 = y_labio + LABIO[0]
y_resp0 = y_ranura0 + FONDO_RANURA
tan_i = math.tan(math.radians(INCLINACION))
FONDO = y_resp0 + RESPALDO + ALTO_RESP[1] * tan_i + 1

def perfil_lateral(alto_resp):
    """Perfil de lado (y adelante->atrás, z) para un alto de respaldo dado."""
    h = alto_resp
    pts = [(0, 0), (FONDO, 0),
           (y_resp0 + RESPALDO + h * tan_i, h),       # atrás arriba
           (y_resp0 + h * tan_i, h),                  # cara del respaldo arriba
           (y_resp0, PISO),                           # pie del respaldo
           (y_ranura0, PISO),                         # piso de la ranura
           (y_ranura0, LABIO[1]), (y_labio, LABIO[1]),  # labio
           (y_labio, Z_PAD), (0, Z_PAD)]
    p = Polygon(pts)
    return p.buffer(-1.8, join_style=1).buffer(1.8, join_style=1).buffer(2.5, join_style=1).buffer(-2.5, join_style=1)

def ext_yz(poly, x0, x1):
    """Extruye un perfil (y, z) a lo ancho en x."""
    poly = orient(poly, 1.0)
    m = mf.Manifold.extrude(mf.CrossSection([list(poly.exterior.coords)[:-1]]), x1 - x0)
    # (y, z, x) -> (x, y, z)
    return m.transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])

def ext_xy(poly, z0, h):
    contornos = []
    for p in getattr(poly, "geoms", [poly]):
        p = orient(p, 1.0)        # exterior antihorario, huecos horarios
        contornos += [list(p.exterior.coords)[:-1]] + [list(q.coords)[:-1] for q in p.interiors]
    return mf.Manifold.extrude(mf.CrossSection(contornos), h).translate((0, 0, z0))

# ---------- cuerpo ----------
# el respaldo sube de izquierda a derecha: se arma con rebanadas a distintas alturas y se recorta con una curva suave
alto_max = ALTO_RESP[1]
cuerpo = ext_yz(perfil_lateral(alto_max), 0, W)
curva = [(x, ALTO_RESP[0] + (ALTO_RESP[1] - ALTO_RESP[0]) * (x / W) ** 1.7) for x in np.linspace(0, W, 80)]
mascara = Polygon([(0, 0)] + curva + [(W, 0)]).buffer(0)
mascara = mascara.buffer(-3, join_style=1).buffer(3, join_style=1).union(box(0, 0, W, ALTO_RESP[0] - 4))
# extruye la máscara (x, z) a lo largo de y
mm_ = orient(mascara, 1.0)
masc3 = mf.Manifold.extrude(mf.CrossSection([list(mm_.exterior.coords)[:-1]]), FONDO + 2)
masc3 = masc3.transform([[1, 0, 0, 0], [0, 0, 1, -1], [0, 1, 0, 0]])   # (x, z, y) -> (x, y, z)
cuerpo = cuerpo ^ masc3
# planta redondeada
planta = box(0, 0, W, FONDO).buffer(-7, join_style=1).buffer(7, join_style=1)
cuerpo = cuerpo ^ ext_xy(planta, -1, 60)
# paredes laterales de la ranura (las tarjetas van entre ellas)
hueco_ranura = box(5.5, y_ranura0 - 0.01, W - 5.5, y_resp0 + 0.5)
# (la ranura ya está abierta a lo ancho por el perfil; las paredes laterales se dejan: se restan solo al centro)
paredes = ext_xy(box(0, y_ranura0, 5.5, y_resp0 + 1), PISO - 0.01, LABIO[1] - PISO + 4) + \
          ext_xy(box(W - 5.5, y_ranura0, W, y_resp0 + 1), PISO - 0.01, LABIO[1] - PISO + 4)
# muesca para el pulgar en el labio
muesca = mf.Manifold.cylinder(30, 13, 13, 96).rotate((-90, 0, 0)).translate((W / 2, y_labio - 5, LABIO[1] + 4))
cuerpo = cuerpo - muesca

# ---------- NFC ----------
x_nfc, y_nfc = W - 26, FONDO_PAD / 2
z_tope_nfc = Z_PAD - NFC["tapa"]
z_fondo_nfc = z_tope_nfc - NFC["grosor"]
hueco_nfc = mf.Manifold.cylinder(NFC["grosor"], NFC["diam"] / 2 + NFC["holgura"], NFC["diam"] / 2 + NFC["holgura"], 96)
cuerpo = cuerpo - hueco_nfc.translate((x_nfc, y_nfc, z_fondo_nfc))
# la pausa: antes de la primera capa que tapa el hueco
capa_pausa = int(round((z_tope_nfc - PRIMERA) / CAPA)) + 2     # número de capa (1 = primera capa)
z_pausa = PRIMERA + (capa_pausa - 1) * CAPA
assert abs((z_tope_nfc - PRIMERA) / CAPA - round((z_tope_nfc - PRIMERA) / CAPA)) < 1e-6, "el hueco NFC no cae en una capa exacta"

# ---------- relieve: marca + ondas ----------
def texto(s, alto, x, y, fuente=FUENTE):
    tp = TextPath((0, 0), s, size=alto, prop=FontProperties(fname=fuente))
    polys = []
    for verts in tp.to_polygons(closed_only=True):
        if len(verts) >= 3:
            polys.append(Polygon(verts).buffer(0))
    # combina contornos: los interiores (huecos de letras) se restan por paridad
    g = Polygon()
    for p in sorted(polys, key=lambda p: -p.area):
        g = g.symmetric_difference(p)
    b = g.bounds
    return affinity.translate(g, x - b[0], y - (b[1] + b[3]) / 2)

marca = texto(MARCA, 9.0, 10, FONDO_PAD / 2 + 2.2)
sub = texto("R E H A B I L I T A C I Ó N", 3.9, 10.4, FONDO_PAD / 2 - 7.0, FUENTE_SUB)
def ondas(cx, cy):
    arcos = [Point(cx - 6, cy).buffer(1.6, 32)]
    for k, rr in enumerate((5.0, 8.5, 12.0)):
        a = [(cx - 6 + rr * math.cos(t), cy + rr * math.sin(t)) for t in np.linspace(-0.85, 0.85, 40)]
        arcos.append(LineString(a).buffer(0.75, cap_style=1))
    return unary_union(arcos)
icono = ondas(x_nfc, y_nfc)
relieve2d = unary_union([marca, sub, icono])
# trazo mínimo imprimible con boquilla de 0.4: cada parte debe sobrevivir a encogerse 0.2 mm por lado
for nombre_, g_ in (("marca", marca), ("subtítulo", sub), ("ícono", icono)):
    partes = list(getattr(g_, "geoms", [g_]))
    perdidas = sum(1 for q in partes if q.buffer(-0.2).is_empty)
    print(f"  {nombre_}: {len(partes)} partes, {perdidas} con trazo menor a 0.4 mm")
    assert perdidas == 0, f"{nombre_}: trazo muy delgado para boquilla de 0.4"
assert planta.buffer(-3).contains(relieve2d)
assert not relieve2d.intersects(box(0, FONDO_PAD - 0.5, W, FONDO)), "el relieve se sale de la zona de toque"
relieve = ext_xy(relieve2d, Z_PAD - 0.01, RELIEVE + 0.01)

# ---------- revisiones ----------
# pila de 35 tarjetas recargada en el respaldo: gira sobre su arista trasera de abajo
tarjeta_stack = mf.Manifold.cube((TARJETA[0], 0.35 * 35, TARJETA[1])).translate((-TARJETA[0] / 2, -0.35 * 35, 0)) \
    .rotate((-INCLINACION, 0, 0)).translate((W / 2, y_resp0 - 2.0, PISO + 0.2))
choque = (tarjeta_stack ^ cuerpo).volume()
print(f"Tarjetero {W:.1f} x {FONDO:.1f} x {ALTO_RESP[1]:.0f} mm | 35 tarjetas caben: choque {choque:.2f} mm³")
tapa_ok = (cuerpo ^ mf.Manifold.cylinder(NFC['tapa'], 5, 5, 32).translate((x_nfc, y_nfc, z_tope_nfc))).volume() > 0
print(f"NFC Ø{NFC['diam']} x {NFC['grosor']} mm: hueco de z={z_fondo_nfc:.2f} a z={z_tope_nfc:.2f}, tapa {NFC['tapa']} mm ({'ok' if tapa_ok else 'FALTA'})")
print(f">>> PAUSA antes de la capa {capa_pausa} (Z = {z_pausa:.2f} mm) con capas de {CAPA} mm")
print(f">>> Cambio de color opcional para el relieve: antes de la capa {int(round((Z_PAD - PRIMERA) / CAPA)) + 2} (Z = {Z_PAD + CAPA:.2f} mm)")

# ---------- salidas ----------
aqui = os.path.dirname(os.path.abspath(__file__))
t_c = exportar(cuerpo, os.path.join(aqui, "tarjetero-cuerpo"))
t_r = exportar(relieve, os.path.join(aqui, "tarjetero-relieve"))
exportar(cuerpo + relieve, os.path.join(aqui, "tarjetero-completo"))
import trimesh
esc = trimesh.Scene(); esc.add_geometry(t_c, node_name="cuerpo"); esc.add_geometry(t_r, node_name="relieve")
esc.export(os.path.join(aqui, "tarjetero-2colores.3mf"))

# vistas
tarjetas = []
for k in range(12):
    t_ = mf.Manifold.cube((TARJETA[0], 0.4, TARJETA[1])).translate((-TARJETA[0] / 2, -0.4 - k * 0.42, 0)).rotate((-INCLINACION, 0, 0))
    tarjetas.append(t_.translate((W / 2, y_resp0 - 2.0, PISO + 0.25)))
cel = mf.Manifold.cube((72, 150, 8)).translate((x_nfc - 36, -120, Z_PAD + 18)).rotate((14, 0, 0))
base_col, rel_col = "#eae6df", "#2f6f73"
render([a_trimesh(cuerpo), a_trimesh(relieve)] + [a_trimesh(t) for t in tarjetas],
       os.path.join(aqui, "vista.png"), "Tarjetero Rehavite — con NFC",
       colores=[base_col, rel_col] + ["#ffffff"] * 12, elev=26, azim=-118, zoom=1.0,
       extras=[{"rugosidad": 0.6}, {"rugosidad": 0.5}] + [{"aristas": True}] * 12)
corte = cuerpo ^ mf.Manifold.cube((W, FONDO, 60)).translate((x_nfc, -1, -1))
nfc_m = mf.Manifold.cylinder(NFC["grosor"], NFC["diam"] / 2, NFC["diam"] / 2, 96).translate((x_nfc, y_nfc, z_fondo_nfc))
render([a_trimesh(corte), a_trimesh(nfc_m)], os.path.join(aqui, "corte-nfc.png"),
       "Corte: etiqueta NFC a 0.6 mm de la superficie", colores=[base_col, "#d9a441"],
       elev=18, azim=-160, zoom=0.75, extras=[{"rugosidad": 0.6}, {"metal": 0.5, "rugosidad": 0.4}])
