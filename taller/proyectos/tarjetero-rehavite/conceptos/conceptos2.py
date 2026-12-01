"""Ronda 2 de conceptos — más originales: goniómetro, tentetieso, liga TPU y masilla con huella."""
import math, os, sys
import numpy as np
import manifold3d as mf
from shapely.geometry import Polygon, Point, box, LineString, MultiPoint
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conceptos import ext_xy, ext_xz, texto, ondas, tarjetas, guardar, HUESO, VERDE, TARJ, AQUI, TAN12

def redondeado(poly, r):
    return poly.buffer(-r, join_style=1).buffer(r, join_style=1)

# =============== 1. GONIÓMETRO ===============
def goniometro():
    L, Dp = 178, 46
    base = ext_xy(redondeado(box(0, 0, L, Dp), 6), 0, 10)
    labio = ext_xy(redondeado(box(4, 4, L - 4, 9), 2), 0, 16)
    # regla grabada en el labio (marcas cada 5 mm, largas cada 10)
    marcas = unary_union([box(x - 0.35, 4.2, x + 0.35, 4.2 + (3.2 if i % 2 == 0 else 1.8)) for i, x in enumerate(np.arange(10, L - 8, 5))])
    base = base + labio - ext_xy(marcas, 15.2, 1)
    # transportador vertical atrás (semicírculo) con escala de grados
    cx, cz, R = 42, 10, 40
    cz = cz + 22
    semi = Polygon([(cx + R * math.cos(t), cz + R * math.sin(t)) for t in np.linspace(0, math.pi, 120)] + [(cx - R, cz - 22), (cx + R, cz - 22)][::-1]).buffer(0)
    transp = ext_xz(redondeado(semi, 2), Dp - 12, 8)
    ticks = []
    for g in range(0, 181, 5):
        t = math.radians(g); l = 6 if g % 30 == 0 else (4 if g % 10 == 0 else 2.2)
        p0 = (cx + (R - 2.5 - l) * math.cos(t), cz + (R - 2.5 - l) * math.sin(t))
        p1 = (cx + (R - 2.5) * math.cos(t), cz + (R - 2.5) * math.sin(t))
        ticks.append(LineString([p0, p1]).buffer(0.45, cap_style=2))
    nums = []
    for g in (0, 30, 60, 90, 120, 150, 180):
        t = math.radians(g); rr = R - 12.5
        tx = texto(str(g), 3.6, 0, 0)
        b = tx.bounds; tx = affinity.translate(tx, cx + rr * math.cos(t) - (b[0] + b[2]) / 2, cz + rr * math.sin(t) - (b[1] + b[3]) / 2)
        nums.append(tx)
    escala = ext_xz(unary_union(ticks + nums), Dp - 12 - 0.6, 1.2)
    # brazo móvil a 58° (el "rango de movimiento" ganado), atrás del transportador
    ang = math.radians(58)
    brazo2d = LineString([(cx, cz), (cx + 112 * math.cos(ang), cz + 112 * math.sin(ang))]).buffer(7.5, cap_style=1)
    ventana = LineString([(cx + 50 * math.cos(ang), cz + 50 * math.sin(ang)), (cx + 100 * math.cos(ang), cz + 100 * math.sin(ang))]).buffer(2.2, cap_style=1)
    brazo = ext_xz(brazo2d.difference(ventana), Dp - 4, 4)
    # eje: disco verde al frente del transportador (aquí va el NFC)
    eje = mf.Manifold.cylinder(4, 15, 15, 96).rotate((90, 0, 0)).translate((cx, Dp - 12, cz))
    eje_ico = ext_xz(ondas(cx + 2, cz, 0.62), Dp - 16 - 0.6, 0.8)
    arco = LineString([(cx + 24 * math.cos(t), cz + 24 * math.sin(t)) for t in np.linspace(0, ang, 40)]).buffer(1.1, cap_style=1)
    arco = ext_xz(arco, Dp - 12 - 0.8, 1.0)
    rel = ext_xy(texto("Rehavite", 7, 96, 22), 9.99, 0.61)
    piezas = [(base, HUESO, {"rugosidad": 0.55}), (transp, HUESO, {"rugosidad": 0.55}), (escala, VERDE, {"aristas": False}),
              (brazo, VERDE, {"rugosidad": 0.45}), (eje, VERDE, {"rugosidad": 0.4}), (eje_ico, HUESO, {"aristas": False}),
              (arco, "#e0a43a", {"aristas": False}), (rel, VERDE, {"aristas": False})]
    for t in tarjetas(L - 98, Dp - 16, 10):
        piezas.append((t, TARJ, None))
    guardar("r2-1-goniometro", piezas, "1 · Goniómetro: mide el progreso", elev=10, azim=-100, zoom=0.92)

# =============== 2. SIEMPRE DE PIE (tentetieso) ===============
def tentetieso():
    R = 46
    cuerpo = mf.Manifold.sphere(R, 128).scale((1.12, 0.82, 1.0)).translate((0, 0, R))
    cuerpo = cuerpo + mf.Manifold.sphere(R, 128).scale((0.95, 0.62, 0.9)).translate((0, 0, R + 14))
    cuerpo = cuerpo ^ mf.Manifold.cube((200, 200, 78)).translate((-100, -100, 0))   # tapa plana a 78 mm
    abajo = cuerpo ^ mf.Manifold.cube((200, 200, 24)).translate((-100, -100, 0))
    arriba = cuerpo - mf.Manifold.cube((200, 200, 24)).translate((-100, -100, 0))
    ranura = mf.Manifold.cube((93, 14, 22)).translate((-46.5, 2, 62))
    arriba = arriba - ranura
    rel = ext_xy(unary_union([texto("Rehavite", 6, -30, -12), ondas(24, -12, 0.6)]), 77.99, 0.61)
    piezas = [(abajo, VERDE, {"rugosidad": 0.4, "aristas": False}), (arriba, HUESO, {"rugosidad": 0.45, "aristas": False}),
              (rel, VERDE, {"aristas": False})]
    for t in tarjetas(-45, 15.5, 62.5, 10):
        piezas.append((t, TARJ, None))
    # se muestra inclinado: está balanceándose y va a regresar a su lugar
    inclina = lambda m: m.rotate((0, 9, 0))
    piezas = [(inclina(m), c, e) for m, c, e in piezas]
    guardar("r2-2-tentetieso", piezas, "2 · Siempre de pie: lo tocas, se mece y regresa", elev=12, azim=-104, zoom=0.95)

# =============== 3. LA LIGA (TPU) ===============
def liga():
    L, Dp = 118, 62
    planta = redondeado(box(0, 0, L, Dp), 9)
    base = ext_xy(planta, 0, 9)
    # respaldo inclinado
    resp = ext_xz(redondeado(box(14, 0, L - 14, 44), 4), 0, 6).rotate((-12, 0, 0)).translate((0, Dp - 14, 9))
    postes = []
    for x in (9, L - 9):
        p = mf.Manifold.cylinder(30, 6.5, 6.5, 64).translate((x, 30, 9)) + mf.Manifold.sphere(6.5, 64).translate((x, 30, 39))
        canal = mf.Manifold.cylinder(10, 7.2, 7.2, 64) - mf.Manifold.cylinder(10, 5.2, 5.2, 64)
        postes.append(p - canal.translate((x, 30, 20)))
    # la liga: contorno que abraza los dos postes y pasa por detrás del respaldo
    pts = [Point(9, 30).buffer(5.2, 64), Point(L - 9, 30).buffer(5.2, 64), box(16, Dp - 10, L - 16, Dp - 4)]
    casco = unary_union(pts).convex_hull
    banda = casco.buffer(1.3).difference(casco)
    banda = ext_xy(banda, 20.5, 9)
    rel = ext_xy(unary_union([texto("Rehavite", 6.5, 26, 12), ondas(L - 24, 12, 0.72)]), 8.99, 0.61)
    piezas = [(base, HUESO, {"rugosidad": 0.55}), (resp, HUESO, {"rugosidad": 0.55})] + \
             [(p, HUESO, {"rugosidad": 0.5}) for p in postes] + \
             [(banda, VERDE, {"rugosidad": 0.85, "aristas": False}), (rel, VERDE, {"aristas": False})]
    for t in tarjetas(L / 2 - 45, Dp - 15, 9, 12):
        piezas.append((t, TARJ, None))
    guardar("r2-3-liga", piezas, "3 · La liga: una banda de resistencia de TPU sostiene las tarjetas", elev=24, azim=-112, zoom=0.95)

# =============== 4. MASILLA CON HUELLA ===============
def masilla():
    def smin(a, b, k):
        h = max(k - abs(a - b), 0.0) / k
        return min(a, b) - h * h * k * 0.25
    def elip(p, c, r):
        q = [(p[i] - c[i]) / r[i] for i in range(3)]
        return (math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - 1) * min(r)
    pulgar_c, pulgar_r = (30, -45, 24), (15, 12, 18)
    dedos = [((-36 + 20 * k, 44, 26 + 3 * math.sin(k)), (9, 11, 10)) for k in range(4)]
    def sdf(x, y, z):
        p = (x, y, z)
        d = elip(p, (0, 0, 22), (58, 36, 26))
        d = smin(d, elip(p, (-26, 6, 26), (30, 26, 24)), 12)
        d = smin(d, elip(p, (28, -4, 20), (28, 28, 20)), 12)
        # dedos que apretaron la masilla (huecos arriba) y el pulgar al frente
        for c, rr in dedos:
            d = max(d, -elip(p, c, rr) + 0.0)
        d = max(d, -elip(p, pulgar_c, pulgar_r))
        d = max(d, -z)                      # base plana
        return -d
    blob = mf.Manifold.level_set(sdf, [-75, -45, 0, 75, 45, 60], 0.6)
    # huella dactilar: anillos elípticos poco profundos en el hueco del pulgar
    anillos = []
    for k in range(1, 8):
        e = affinity.scale(Point(0, 0).buffer(1, 96), 1.6 * k + 0.5, 2.1 * k + 0.6)
        anillos.append(e.buffer(0.45).difference(e.buffer(-0.45)))
    anillos = unary_union(anillos)
    anillos = affinity.translate(anillos, pulgar_c[0], pulgar_c[2])
    prisma = ext_xz(anillos, -60, 40)
    cascaron = mf.Manifold.sphere(1, 128).scale((pulgar_r[0] + 0.8, pulgar_r[1] + 0.8, pulgar_r[2] + 0.8)).translate(pulgar_c)
    blob = blob - (prisma ^ cascaron)
    ranura = mf.Manifold.cube((93, 14, 40)).translate((-46.5 - 8, 6, 26)).rotate((0, 0, 0))
    blob = blob - ranura
    piezas = [(blob, VERDE, {"rugosidad": 0.35, "aristas": False})]
    rel = ext_xy(texto("Rehavite", 6, -48, -26), 0, 0.01)
    for t in tarjetas(-54.5, 20, 26, 10):
        piezas.append((t, TARJ, None))
    guardar("r2-4-masilla", piezas, "4 · Masilla: la huella del pulgar es la zona NFC", elev=20, azim=-72, zoom=0.95)

if __name__ == "__main__":
    elegidos = sys.argv[1:] or ["1", "2", "3", "4"]
    for k, f in (("1", goniometro), ("2", tentetieso), ("3", liga), ("4", masilla)):
        if k in elegidos:
            f(); print("listo", f.__name__)
