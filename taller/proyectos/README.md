# Proyectos de ejemplo

Un proyecto por máquina. Cada carpeta tiene `modelo.py` (paramétrico: cambia las medidas
de arriba y vuelve a correrlo), los archivos para fabricar y una `vista.png`.

Para regenerar:
```
pip install manifold3d trimesh ezdxf shapely matplotlib networkx lxml
(cd taller/render && npm install)      # render 3D con three.js (usa Chromium/Playwright)
python3 taller/proyectos/<proyecto>/modelo.py
```

| Máquina | Proyectos |
|---|---|
| P2S | Brida de sujeción · **Frasco con tapa de rosca** |
| A2L | Porta-fresas · **Colección de floreros** |
| CNC 1325 | Soporte para iPad (MDF 18) · **Banco armable (MDF 25)** · Silla de cuñas · **Sillón de costillas (1 hoja)** · **Cama para perro + comedero** · Librero Skyline · **Librero Estribo (minimalista)** |

---

## 1. Brida de sujeción — Bambu Lab P2S
Carpeta `brida-sujecion/` · archivos `brida-mdf18.3mf` y `brida-mdf25.3mf`

Sujeta la hoja de MDF a la mesa de la CNC con un tornillo M8 en la ranura T.
La pata trasera mide lo mismo que el grosor del MDF, así aprieta parejo.

- **Material:** PETG (o ASA). No uses PLA: con la presión del tornillo se deforma con el tiempo.
- **Bambu Studio:** 4 paredes, relleno de 40 % (gyroid), capa de 0.2 mm. **Sin soportes**: ya viene boca abajo.
- **Cantidad:** imprime de 4 a 6 por grosor.
- **Por confirmar:** que tu mesa sea de ranuras T con tornillo M8. Si es de vacío o de otro tornillo, cambia `RANURA`.
- ⚠️ Pon las bridas fuera de la ruta de la fresa. En VCarve, dibújalas como zona prohibida.

## 2. Porta-fresas — Bambu Lab A2L
Carpeta `porta-fresas/` · archivo `porta-fresas.3mf`

Bloque de 112 × 52 × 32 mm con 6 fresas de 1/4" atrás (escalón alto) y 8 de 1/8" adelante.

- **Material:** PLA.
- **Bambu Studio:** 3 paredes, relleno de 15 %, capa de 0.2 mm, sin soportes.
- **En serie:** clic derecho → *Fill bed with copies* para llenar la cama, y manda la otra
  copia a la segunda A2L.
- Si las fresas quedan muy flojas o muy duras, cambia `HOLGURA` (ahora 0.35 mm).

## 3. Soporte para iPad — CNC 1325 + VCarve Pro
Carpeta `soporte-ipad-mdf/` · archivo `soporte-ipad.dxf` · acomodo en `hoja.png`

3 piezas de MDF de 18 mm que se arman por encastre, sin tornillos.
Ocupa 326 × 235 mm de hoja: salen unos 25 soportes por hoja de 1220 × 2440.

**Antes de cortar:** mide el MDF con calibrador. Si no mide 18.0, cambia `T` en `modelo.py`
y vuelve a generar el DXF (o pídemelo).

**En VCarve Pro:**
1. *Job Setup*: material de 18 mm, origen abajo a la izquierda, Z cero en la superficie del material.
2. *File → Import → Import Vectors* → `soporte-ipad.dxf` (en mm).
3. Selecciona los 3 vectores de la capa `CORTE_EXT` → *Profile Toolpath*:
   - Fresa plana de 1/4", **Outside/Right**, profundidad de 18.2 mm (para cortar completo)
   - Profundidad por pasada de 6 mm, 18 000 RPM y avance de 3000 mm/min
   - **Tabs:** 2 por pieza, de 6 mm de largo y 2 mm de alto
4. Postprocesador: **RichAuto (mm)** → guarda el archivo → cópialo a la USB del control RichAuto.
5. Corta primero **una sola pieza de prueba** y revisa que el encastre entre a presión con la mano.
   Si queda flojo, baja `HOLGURA`; si no entra, súbela.

Los círculos en las esquinas de las ranuras son **dog-bones**: con ellos la fresa redonda
deja la esquina a escuadra y la pieza entra completa.

---

## 4. Frasco con tapa de rosca — Bambu Lab P2S
Carpeta `frasco-rosca/` · archivos `frasco.3mf` y `tapa.3mf`

Frasco de unos 380 ml con rosca trapezoidal de 4 mm de paso y tapa estriada.
El modelo revisa que frasco y tapa no se encimen (0 mm³ de interferencia) y que la rosca sí agarre.

- **Material:** PETG (aguanta mejor los golpes y no se pone quebradizo).
- **Bambu Studio:** 3 paredes, relleno de 15 %, capa de 0.2 mm, **sin soportes**. La tapa ya viene boca abajo.
- Si la tapa entra muy dura, sube `HOLGURA` a 0.5. Si baila, bájala a 0.3.
- ⚠️ No es apto para alimentos tal cual: las capas impresas guardan bacterias.
  Úsalo para tornillería, especias en bolsa, dulces envueltos, etc.

## 5. Colección de floreros — Bambu Lab A2L
Carpeta `florero-torcido/` · archivos `florero-alto.3mf`, `florero-bajo.3mf` y `florero-botella.3mf`

Tres variantes de la misma familia, buenas para vender como colección. Cambia
`VARIANTES` en `modelo.py` (lóbulos, giro, escala) para sacar más modelos.

- **Material:** PLA (el seda o el mate se ven muy bien).
- **Bambu Studio:** activa **Spiral vase** (en *Others → Special mode*), con 3 capas de fondo
  y una boquilla de 0.4 mm. Sale una sola pared continua: rápido y con poco material.
- Si lo quieres para agua, imprime con 2 paredes normales en vez de modo espiral, o
  métele un tubo de ensayo o un vaso de vidrio adentro.
- La "botella" mide 200 mm de alto. Confirma que quepa en la A2L.

## 6. Banco armable — CNC 1325 + VCarve Pro
Carpeta `banco-mdf/` · archivo `banco.dxf` · acomodo en `hoja.png`

Banco de 447 mm de alto con 2 patas en X y un asiento redondo de 360 mm, sin herrajes.
Ocupa 1120 × 430 mm, así que de una hoja de 1220 × 2440 salen **5 bancos**.

**En VCarve Pro** (material de 25 mm, Z cero en la superficie):
1. Importa `banco.dxf`. Viene con 3 capas, una por operación.
2. **BOLSILLO** → *Pocket Toolpath*, fresa plana de 1/4", 8 mm de profundidad.
   Va en la cara de **abajo** del asiento: córtalo con la hoja tal cual; esa cara queda abajo al armar.
3. **CORTE_INT** (agarraderas) → *Profile*, **Inside**, a 25.2 mm, con 2 tabs.
4. **CORTE_EXT** → *Profile*, **Outside**, a 25.2 mm, con 3 o 4 tabs por pieza.
5. Orden: bolsillo → interiores → exteriores. Así la pieza sigue sujeta mientras se corta.
6. Pasadas de 6 mm (5 pasadas para 25 mm). Postprocesador: **RichAuto (mm)**.
7. Opcional: pásale una fresa de redondeo (roundover) al canto del asiento.

**Antes de cortar el banco completo:** mide el MDF. Si no mide 25.0, cambia `T`.
Corta las dos patas primero y prueba el encastre.

---

## 7. Silla de cuñas — CNC 1325 + VCarve Pro
Carpeta `silla-cunas/` · archivo `silla.dxf` · acomodo en `hoja.png`

Silla 100 % CNC, sin tornillos ni pegamento: 2 laterales esculpidos, asiento, respaldo,
2 travesaños y 14 cuñas (12 + 2 de repuesto). Todas las uniones son **espigas pasantes con cuña**:
la espiga atraviesa el lateral, la cuña entra por el agujero y jala todo hacia adentro.
Se arma y desarma a mano, y las cuñas a la vista son parte del diseño.

- Asiento a 419 mm · ancho total 564 mm · alto 822 mm · respaldo inclinado unos 20°
- **Toda la silla sale de una hoja de 1220 × 2440.**
- El modelo revisa que ninguna pieza se encime con otra y que cada espiga pase completa por su caja.

**Material, importante:** el diseño está en 25 mm. El MDF sirve para una silla decorativa
o de uso ocasional, pero **para uso diario usa triplay (contrachapado) de 18 mm o más**.
El MDF se debilita con la humedad y las patas trabajan de canto. Cambia `T` en `modelo.py`
y se recalculan cajas, espigas y cuñas.

**En VCarve Pro** (material de 25 mm, Z cero en la superficie):
1. Importa `silla.dxf`.
2. **CORTE_INT** (cajas, agujeros de cuña y agarradera) → *Profile*, **Inside**, fresa plana de 1/4",
   a 25.2 mm, con 2 tabs pequeños. **Primero estos.**
3. **CORTE_EXT** → *Profile*, **Outside**, a 25.2 mm. Usa 3 o 4 tabs en piezas grandes y 1 en cada cuña.
4. Postprocesador: **RichAuto (mm)**.

**Prueba antes de cortar la silla completa:** corta solo un travesaño y un pedazo de lateral
con su caja. La espiga debe entrar a mano, firme y sin martillo. Si entra muy floja, baja `HOLG`;
si no entra, súbela.

**Armado:**
1. Mete asiento, respaldo y travesaños en un lateral.
2. Pon el otro lateral encima.
3. Mete las cuñas con la parte delgada primero y dales un golpe suave con un mazo de hule.
4. Lija los cantos (o pásales una fresa de redondeo). Si quieres que las cuñas contrasten,
   píntalas o tíñelas de otro color.
5. Vuelve a apretar las cuñas después de unos días de uso.

---

## 8. Sillón de costillas — CNC 1325, MDF 18 mm, **una sola hoja**
Carpeta `sillon-costillas/` · archivo `hoja-1.dxf` · acomodo en `hojas.png` · vistas `vista*.png`

Sillón lounge de 15 costillas paramétricas, cada una distinta:
- **asiento en cuna:** baja 24 mm al centro, así abraza la cadera.
- **frente en ola:** el centro sale 18 mm más.
- **respaldo envolvente:** las costillas de afuera se adelantan 46 mm arriba, y el centro es 60 mm más alto.

**Estructura sin tornillos:**
- **2 caballetes** (las patas, abiertos hacia afuera). Cada costilla se asienta en ellos por una ranura desde abajo. El trasero va inclinado hacia atrás (pie a 712 mm) para que el sillón no se vaya de espaldas. El delantero va inclinado hacia adelante (pie a 60 mm), casi debajo de la orilla del asiento, para que no se vaya de frente si alguien se sienta en la punta.
- **1 cresta:** barra curva atrás del respaldo que amarra las puntas.

Medidas: 593 mm de ancho, 706 de fondo y 975 de alto. Asiento a unos 400 mm al frente.

**Diseñado para el corte:**
- Las costillas son bandas en "J" que se acomodan una dentro de otra, como cucharas.
- El sillón completo (18 piezas) sale de **una hoja de 1220 × 2440**.
- El acomodo se calcula solo (`taller/lib/nesting.py`): apila las costillas y busca el giro del bloque que deja lugar a las patas y la cresta.

**El modelo revisa:**
- que ninguna pieza se encime con otra;
- que cada caballete y la cresta entren en las 15 costillas;
- que ninguna pieza quede debajo del piso.

**En VCarve Pro** (MDF de 18 mm, Z cero en la superficie):
1. Importa `hoja-1.dxf`.
2. **GRABADO** → *Quick Engrave* o *Profile On*, con V-bit a 1 mm. Son los números de pieza (C01–C15, P1, P2, CR).
3. **CORTE_EXT** → *Profile*, **Outside**, fresa plana de 1/4", a 18.3 mm. Usa 3 tabs en cada costilla y 4 en patas y cresta.
4. Pasadas de 6 mm. Postprocesador: **RichAuto (mm)**.

**Prueba primero:** corta solo la costilla C08 y el caballete P1. La ranura debe entrar justa en el caballete.

**Armado:**
1. Para los 2 caballetes.
2. Baja las costillas en orden (C01 → C15) sobre sus ranuras.
3. Mete la cresta por atrás, a presión.
4. Lija o redondea los cantos de arriba de las costillas: es donde te sientas.

**Notas:**
- La cresta entra a presión. Si la quieres permanente, ponle una gota de pegamento blanco en cada ranura.
- Las patas apoyan en canto porque van inclinadas. Ponles regatones de fieltro.
- Para triplay (con veta) cambia `GIRO = 90`, para que las piezas no se giren en ángulos raros contra la veta.

---

## 9. Cama sofá para perro + comedero a juego — CNC 1325, MDF 18 mm
Carpeta `cama-perro/` · `python3 taller/proyectos/cama-perro/modelo.py S|M|L`

Archivos por talla: `cama-<T>-hoja-1.dxf`, `hoja-<T>.png`, `vista-<T>.png` y `vista-cojin-<T>.png`.
En la L, el comedero va aparte en `comedero-L.dxf`.

**Cama:**
- Laterales tipo brazo de sofá: altos atrás, bajos al frente, con patas.
- Respaldo con un hueso calado, que sirve de agarradera.
- Frente bajo con curva al centro para que el perro entre fácil.
- Piso elevado 8 cm, con un camino de huellas caladas que ventilan el cojín.

**Comedero elevado:** dos platos, patas con la misma curva y una huella. La cubierta queda 22 mm abajo
del borde de las patas, así los platos no se resbalan.

Todo se arma con espigas pasantes y cuñas, como la silla. Sin tornillos ni pegamento.

| Talla | Cojín | Perro | Cama (ancho × fondo × alto) | Platos | Hojas |
|---|---|---|---|---|---|
| S | 65 × 50 cm | hasta ~10 kg | 774 × 636 × 300 mm | 150 mm, alto 150 | 1 (cama + comedero) |
| M | 80 × 60 cm | ~10–25 kg | 924 × 736 × 380 mm | 180 mm, alto 240 | 1 (cama + comedero) |
| L | 100 × 70 cm | ~25–40 kg | 1124 × 836 × 450 mm | 220 mm, alto 330 | 1 (cama) + un sobrante de 1220 × 700 (comedero) |

**Revisiones del modelo (en las 3 tallas):**
- Ninguna pieza se encima con otra.
- Cada espiga pasa completa por su caja.
- Todas las piezas salen enteras.
- Ningún puente de material entre agujeros mide menos de 6 mm.

**Antes de cortar:**
- **Platos:** mide el diámetro exterior del borde de tus platos y pon ese valor en `COMEDERO[talla]["plato"]`.
  El hueco se hace 12 mm más chico para que el plato se apoye en su borde.
- **MDF:** mide el grosor real y pon el valor en `T`.

**En VCarve Pro:**
1. Importa el DXF.
2. **CORTE_INT** (cajas, huellas, hueso, agujeros de cuña) → *Profile Inside*, fresa plana de 1/4", a 18.3 mm, con 1 o 2 tabs. **Primero estos.**
3. **CORTE_EXT** → *Profile Outside*, a 18.3 mm, con 3 o 4 tabs por pieza y 1 por cuña.
4. Opcional: graba el nombre del perro en el respaldo con *V-Carve* (texto de VCarve, V-bit de 60° o 90°).

**Acabado (importante con perros):**
- El MDF se hincha con agua y orines. Sella **todas las caras y sobre todo los cantos** con 2 o 3 manos de
  poliuretano o pintura **base agua, no tóxica**.
- Si la cama va a estar en exterior o en zona húmeda, mejor usa MDF RH (verde, resistente a la humedad) o triplay.
- Redondea cantos y cuñas con lija o con una fresa de redondeo. Si el perro es mordelón, revisa las cuñas
  de vez en cuando.

---

## 10. Librero Skyline (versión interiorismo) — CNC 1325, MDF 18 mm, 2 hojas
Carpeta `librero-skyline/` · archivos `hoja-1.dxf` y `hoja-2.dxf` · acomodo en `hojas.png`.
Ambientes: `ambiente-nordico.png`, `ambiente-terracota.png`, `ambiente-contemporaneo.png` y `ambiente-noche.png`.

**Medidas:** 1178 de ancho × 338 de fondo × 1810 de alto. Son 4 paredes, 6 repisas y 3 paneles de fondo.

**La estructura:**
- **Composición asimétrica:** las paredes van a 340, 360 y 340 mm, y no todas las repisas van de lado a lado.
  Los nichos son distintos, con uno alto de 660 mm.
- **Más profundo abajo (320) que arriba (220),** con una ola suave en el frente de las paredes.
- **Skyline:** las paredes sobresalen arriba a distintas alturas, con puntas redondas.
- **Repisas abombadas** entre pared y pared, con puntas redondas que sobresalen 60 mm.
- **Armado:** encastre a media madera. Cada repisa entra por el frente y se desliza hacia atrás.

**Elementos de interiorismo:**
- **Celosía de arcos** al fondo del nicho alto: es el punto focal. De noche, con el LED, proyecta la luz
  a través de los arcos. La repisa 3 trae una muesca para que la celosía pase completa.
- **2 paneles de acento:** `FONDO-1` con un "ojo" redondo calado y `FONDO-2` liso. Se pintan de otro color.
- **Montaje de los paneles sin herramientas:**
  - Cada panel lleva espigas que entran en cajas pasantes de las repisas (12 mm abajo; arriba quedan al ras).
  - Es 13 mm más bajo que el hueco. Esa **junta de sombra** arriba es un detalle de diseño y además
    permite montarlo: lo subes, metes las espigas de abajo y lo bajas.
  - El modelo verifica que al subirlo 12.5 mm no choque con nada.
- **Canal para tira LED** bajo las repisas 2 a 6: bolsillo de 12 × 8 mm a 26 mm del frente, con salida de cable
  por la punta derecha hacia atrás. Usa tira LED de 10 mm, 2700–3000 K (luz cálida), con perfil difusor si quieres
  que no se vean los puntos. Cada canal ilumina el nicho de abajo.

**3 paletas de acabados** (pintura base agua y tinta para madera):

| Paleta | Estructura | Repisas | Acentos | Celosía | Ambiente |
|---|---|---|---|---|---|
| Nórdico | blanco roto `#EEE7DC` | tono roble `#CFA979` | verde salvia `#A3B18A` / salvia claro | roble | pared hueso, piso de madera clara, plantas |
| Terracota | arena `#EADFCE` | arena | terracota `#C0643C` / durazno `#DBA07A` | terracota quemado | mediterráneo, piso barro |
| Contemporáneo | negro mate `#2E2C2A` | nogal `#7A5638` | latón `#B0905A` / verde petróleo `#3E4944` | latón | gris cálido; luce más de noche con el LED |

Consejo de estilismo: deja 1/3 de cada nicho libre y alterna libros acostados y parados.
Pon un objeto u objeto-planta por nicho y repite 2 o 3 colores en todo el mueble.

**Aprovechamiento:**
- **Hoja 1:** paredes y repisa 1. **Hoja 2:** el resto.
- Con el sobrante salen **15 sujetalibros a juego** y las hojas quedan al **78 % y 68 %**.
- Las repisas con canal LED se acomodan volteadas, con la cara de la canal hacia arriba en la CNC.

**El modelo revisa:**
- que ninguna pieza se encime con otra;
- que los 22 cruces queden trabados;
- que las espigas de los paneles entren al 100 % y los paneles se puedan montar;
- que las piezas salgan enteras, con puentes de al menos 6 mm;
- que las canales LED no toquen cajas ni barrenos.

**⚠️ Seguridad:** ancla el librero a la pared. La repisa de arriba trae 2 barrenos de 9 mm.

**En VCarve Pro, orden de operaciones:**
1. **BOLSILLO_LED_8mm** → *Pocket*, fresa plana de 1/4", 8 mm de profundidad.
2. **CORTE_INT** (cajas, celosía, ojo, barrenos) → *Profile Inside*, a 18.3 mm.
3. **CORTE_EXT** → *Profile Outside*, a 18.3 mm, con tabs.

En la celosía, deja **1 tab en cada arco**, o córtala con *onion skin* (dejar 0.5 mm al fondo y luego
cortar con cúter), para que los arcos no se suelten y golpeen la fresa.

---

## 11. Librero Estribo — minimalismo de lujo silencioso — CNC 1325, MDF 18 mm
Carpeta `librero-estribo/` · archivos `hoja-1.dxf` y `hoja-2.dxf` · acomodo en `hojas.png`.
Ambientes: `ambiente-crema-conac.png`, `ambiente-roble-conac.png` y `ambiente-grafito-conac.png`.
Detalle: `detalle-costura.png`.

**Medidas:** 1174 de ancho × 320 de fondo × 1665 de alto. Son 3 paredes y 5 repisas. Nada más.

**Principios:**
- **Pocas piezas, proporción y vacío.** El adorno es el oficio.
- **Silueta de estribo:** cada pared remata en medio punto arriba y lleva un arco abajo. El mueble parece flotar.
- **Repisas lisas, al ras de los costados.** En las caras exteriores, la punta de cada repisa se ve como una
  incrustación.
- **Separaciones que se cierran hacia arriba:** 380, 340, 300 y 260 mm. Es una gradación que se siente más
  de lo que se ve.
- **Claros de 560 mm:** flecha estimada de 2.7 mm a largo plazo con libros. No se pandea.
- **Único detalle: costura de talabartería.** Es una línea de puntadas grabada (V-bit de 90°, 1.2 mm) alrededor de las
  dos caras exteriores, que se interrumpe donde pasa cada repisa. Rellénala con cera de color coñac o déjala tono sobre tono.

**Paletas** (laca o pintura base agua mate, satinada al 10 %):

| Paleta | Mueble | Costura | Ambiente |
|---|---|---|---|
| Crema y coñac | crema `#E6DDCF` | coñac `#A9612D` | pared hueso, roble claro |
| Roble y coñac | roble entintado `#C4A27A` | chocolate `#6E4327` | blanco cálido |
| Grafito y coñac | grafito `#3A3835` | coñac `#B8692F` | gris piedra |

**Estilismo:**
- Pocos objetos y mucho aire, con un nicho vacío a propósito.
- Libros acostados en pilas de 3 o 4, una sola esfera o cerámica por nicho, y un acento en piel o coñac.
- Repite 3 tonos como máximo.

**El modelo revisa:**
- que ninguna pieza se encime con otra;
- que los 15 cruces queden trabados;
- que las separaciones sean exactas y la repisa de arriba quede debajo del arranque del arco;
- que todas las piezas salgan enteras y las puntadas queden dentro de la pieza.

**Material:** 2 hojas (79 % y 37 %). La segunda deja un retazo limpio de ~1.2 × 1.3 m, útil para una mesa auxiliar
o una segunda pieza. Incluye 4 sujetalibros de medio arco a juego.

**Antes de cortar:**
- La pared izquierda se acomoda volteada para que su costura quede en la cara exterior.

**En VCarve Pro:**
1. **GRABADO_COSTURA** → *Profile On* con V-bit de 90° a 1.2 mm, o *Quick Engrave*.
2. **CORTE_INT** (barrenos de anclaje) → *Profile Inside*.
3. **CORTE_EXT** → *Profile Outside*, fresa plana de 1/4", a 18.3 mm, con tabs.
4. **Acabado:**
   - Pasa una fresa de canto redondo r = 2 mm por los cantos visibles.
   - Lija con grano 220 y sella los cantos del MDF con sellador o *primer* antes de la laca. Esto es lo que
     hace que el MDF se vea fino.

**⚠️ Ancla a la pared** con los 2 barrenos de la repisa de arriba.

---

## 12. Tarjetero Rehavite con NFC — impresión 3D (P2S o A2L), PLA mate
Carpeta `tarjetero-rehavite/` · `python3 taller/proyectos/tarjetero-rehavite/modelo.py`

**Archivos:**
- `tarjetero-completo.3mf`: una sola pieza, un color.
- `tarjetero-2colores.3mf`: cuerpo + relieve como piezas separadas, para AMS.
- `tarjetero-cuerpo.stl` y `tarjetero-relieve.stl`.
- Vistas: `vista.png` y `corte-nfc.png`.

**El diseño:** 104 × 67 × 38 mm.
- Tarjetas de 9 × 5 cm paradas a 12°. Caben unas 35; el modelo verifica que no choquen.
- Muesca al frente para sacar tarjetas con el pulgar.
- El respaldo sube de izquierda a derecha, como una "curva de recuperación".
- Al frente, una **zona de toque** con la marca *Rehavite · REHABILITACIÓN* y un ícono de ondas, en relieve de 0.6 mm.
- Debajo del ícono va la **etiqueta NFC**, a 0.6 mm de la superficie.
- Tipografía Inter Display. El modelo verifica que ningún trazo mida menos de 0.4 mm (lo mínimo que imprime la boquilla).

### Etiqueta NFC
- Usa **NTAG215 o NTAG213 tipo moneda, de 25 mm × 1 mm**.
- Si usas calcomanía (~0.5 mm), pon `NFC["grosor"] = 0.4` y vuelve a correr el script: la capa de la pausa se recalcula.
- **Grábala ANTES de imprimir** con la app *NFC Tools* (Android o iPhone): *Escribir → Agregar registro → URL*. Puede ser:
  - WhatsApp del consultorio: `https://wa.me/52XXXXXXXXXX`
  - Liga de agenda o citas
  - Ubicación en Google Maps
  - Reseñas de Google
  - Tarjeta digital (vCard)

  Pruébala con tu celular. Si quieres poder cambiar la liga después, usa una URL tuya que redirija (un acortador
  editable) en lugar de la liga final.

### La pausa (perfil 0.20 mm Standard, primera capa 0.20)
- El hueco del NFC va de **Z 7.40 a Z 8.40 mm**.
- **Pausa antes de la capa 43 (Z = 8.60 mm)**, que es la primera capa que tapa el hueco.

**En Bambu Studio:**
1. Abre el 3MF, rebana (*Slice*) y ve a la vista previa.
2. En la barra de capas de la derecha, sube hasta **43 (8.60)**.
3. Clic derecho en el "+" → **Add pause** (*Agregar pausa*). Debe quedar marcada en 8.60.
4. Imprime. Cuando se pause:
   - mete la etiqueta en el hueco (entra justa, plana y al ras);
   - si quieres, ponle un punto de pegamento o un pedacito de cinta Kapton;
   - **no toques la cama** y dale *Reanudar* en la pantalla o en Bambu Handy.

Si cambias el grosor de la etiqueta, el script imprime la capa nueva:
`>>> PAUSA antes de la capa N (Z = …)`.

### Color
- **Un color:** PLA mate. Blanco hueso, con o sin relieve verde azulado, se ve clínico y limpio.
- **Dos colores con AMS:** abre `tarjetero-2colores.3mf`.
  - Si Bambu Studio pregunta, acepta cargarlo como **un objeto de varias partes**; si no, junta las dos piezas con
    *Assemble*.
  - Asigna el filamento 2 a la parte "relieve". El relieve solo sube 0.6 mm, así que cambia de color pocas capas.
- **Sin AMS:** no conviene cambiar de color por capa (también se pintaría el respaldo). Mejor deja un solo color.

### Ajustes de impresión
PLA, 3 paredes, relleno de 15 %, sin soportes y con *ironing* en la superficie superior para que la zona de
toque quede lisa. Al pausar, el hueco queda abierto unos minutos y no pasa nada.

---

## 13. Tarjetero Rehavité — columna lumbar (versión aprobada en dirección)
Carpeta `tarjetero-rehavite/columna/` · `python3 taller/proyectos/tarjetero-rehavite/columna/modelo.py`
(tarda ~1.5 min; requiere `pip install scikit-image scipy`)

**Archivos:**
- `columna.3mf` / `.stl`: 4 vértebras lumbares orgánicas con sus discos, en una sola pieza con espiga.
- `base.3mf` / `.stl`: base ovalada de 160 × 100 × 18 mm, con el texto grabado al frente, la ranura para
  tarjetas, el respaldo curvo, el hueco para la espiga y el NFC.
- `texto-relleno.stl` y `base-con-texto-2colores.3mf`: el texto como pieza aparte, para imprimirlo de otro
  color con AMS.
- Vistas: `vista.png`, `vista-perfil.png` y `vertebra.png`.

**Revisiones del modelo:**
- La columna sale en una sola pieza y su espiga entra en el hueco de la base.
- Caben 30 tarjetas sin chocar.
- El texto no tiene ningún trazo menor a 0.4 mm. El acento de la Ó se engrosa solo, lo justo.

### NFC y pausa (perfil 0.20 mm)
- **Pausa antes de la capa 88 (Z = 17.60 mm)**, en la **base**.
- El hueco va de Z 16.40 a 17.40 y es para una etiqueta NTAG213/215 tipo moneda, de 25 × 1 mm.
- Está al frente a la derecha, debajo del ícono de ondas grabado.
- Graba la etiqueta antes de imprimir (*NFC Tools → Escribir → URL*) y pruébala.

### Impresión
- **Material:** PLA mate color marfil (*Ivory White* o similar). Es el que más se parece a hueso.
- **Base:** boca arriba, sin soportes, con *ironing* en la cara de arriba. El texto queda grabado en el canto.
  - **Texto de color con AMS:** abre `base-con-texto-2colores.3mf` y asigna el filamento gris o negro a la parte "texto".
  - **Sin AMS:** pinta el grabado con acrílico gris oscuro y limpia el exceso con un trapo húmedo.
- **Columna:** de pie, capa de 0.12–0.16 mm, con **soportes de árbol (tree/organic)** solo en las apófisis.
  Usa 3 paredes y 15 % de relleno.
- **Armado:** mete la espiga en la base. Si queda floja, ponle una gota de pegamento.

---

## 14. Tarjetero Rehavité "Equilibrio" — piedras pulidas en forma de columna
Carpeta `tarjetero-rehavite/equilibrio/` · `python3 taller/proyectos/tarjetero-rehavite/equilibrio/modelo.py`

**Concepto:** una columna estilizada hecha de piedras pulidas en equilibrio. Cada piedra sugiere una vértebra
(con una cola suave atrás) y entre ellas van discos delgados en verde Rehavité. Habla de columna y de equilibrio
al mismo tiempo, sin detalle anatómico.

**Piezas:**
- `torre`: 6 piedras con sus discos, de 72 mm de alto, con espiga.
- `base`: piedra aplanada de 168 × 100 × 22 mm, de canto suave, con el texto grabado en el frente,
  la ranura para 30 tarjetas y el NFC.
- `texto-relleno` y `discos-solo-color`: piezas auxiliares para imprimir con AMS (texto y discos de otro color).

**El modelo revisa:** que la torre no choque con la base, que las tarjetas no choquen con nada y que el texto no tenga trazos menores a 0.4 mm.

**NFC:** el hueco va de Z 20.40 a 21.40. **Pausa antes de la capa 108 (Z = 21.60 mm)** en la base,
con capa de 0.20 mm.

**Impresión:**
- **Torre:** de pie, capa de 0.12 mm, soportes de árbol solo bajo las colas.
- **Base:** boca arriba, sin soportes, con *ironing* arriba.
- **Acabados:**
  - **Marfil:** PLA mate marfil, con los discos y el texto en verde o gris (por AMS, o pintados).
  - **Nogal:** base en PLA tipo madera (*wood fill*) o PLA café mate, torre marfil.

---

## 15. Tarjetero Rehavité "Transformación" — de la anatomía a la piedra pulida
Carpeta `tarjetero-rehavite/transformacion/` · `python3 taller/proyectos/tarjetero-rehavite/transformacion/modelo.py`

**Concepto:** es la columna lumbar de la referencia, pero de abajo hacia arriba cada vértebra se transforma.
La primera es anatómica; en las de en medio las apófisis se acortan y redondean; la última es piedra pulida.
Es la metáfora de la rehabilitación: de la lesión a la recuperación.

**Piezas:**
- columna: 109 mm de alto, una sola pieza con espiga. El cuerpo vertebral se conserva como núcleo estructural.
- base: 172 × 108 × 20 mm, de canto suave, con el texto grabado al frente, la ranura para 30 tarjetas y el NFC.

**El modelo revisa:**
- que la columna sea una sola pieza (si quedan astillas sueltas menores a 50 mm³, las elimina);
- que la columna no choque con la base;
- que las tarjetas no choquen con nada.

**NFC:** pausa antes de la capa 98 (Z = 19.60 mm) en la base.

**Pendiente para la versión final:** limpiar unas aletas delgadas en las vértebras de transición.
