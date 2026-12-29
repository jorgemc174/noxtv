#!/usr/bin/env python3
"""Genera marca/res a partir del kit de Nox (solo hace falta si cambia el logo).

Uso: generar_marca.py <nox-marca> <OwnTV_Core/core/src/main/res> <salida marca/res>
Cada recurso lleva el mismo nombre que el de OwnTV, así que lo sustituye sin tocar código.
"""
import re, subprocess, sys, tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

kit, core, sal = (Path(a) for a in sys.argv[1:4])
COLORES = sorted(p.stem.removeprefix("owntv_banner_") for p in core.glob("drawable-xhdpi/owntv_banner_*.png"))
FONDO, CREMA, NARANJA = "#100F14", "#F7ECDA", "#FC973A"
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
SVG = "{http://www.w3.org/2000/svg}"
fuente = TTFont(next((kit / "assets/fonts/cormorant-sc").glob("*.ttf")))

def escribir(ruta, texto):
    r = sal / ruta
    r.parent.mkdir(parents=True, exist_ok=True)
    r.write_text(texto)

def trazos(svg):
    """Trazos y degradados del SVG, ya como <path> de Android."""
    raiz = ET.parse(svg).getroot()
    deg = {}
    for g in raiz.iter(SVG + "linearGradient"):
        items = "".join(f'<item android:offset="{s.get("offset")}" android:color="{s.get("stop-color")}"/>' for s in g)
        deg[g.get("id")] = (f'<gradient android:type="linear" android:startX="{g.get("x1")}" android:startY="{g.get("y1")}" '
                            f'android:endX="{g.get("x2")}" android:endY="{g.get("y2")}">{items}</gradient>')
    return "".join(f'<path android:pathData="{p.get("d")}"><aapt:attr name="android:fillColor">{deg[p.get("fill")[5:-1]]}</aapt:attr></path>'
                   for p in raiz.iter(SVG + "path"))

LLAMA = trazos(kit / "assets/logo/simbolo.svg")          # 1024 × 1024, sin margen

# El logo de NoxTv: el ojo de Nox en una tele retro con botones (la eligió Jorge entre seis), en un lienzo de 1024.
# Cada pieza: (ruta, relleno, trazo, grosor).
TELE = [
    ("M512,262L352,84M512,262L672,84", None, CREMA, 52),
    ("M316,900L276,976M708,900L748,976", None, CREMA, 52),
    ("M176,236H848A130,130 0 0 1 978,366V796A130,130 0 0 1 848,926H176A130,130 0 0 1 46,796V366A130,130 0 0 1 176,236Z", CREMA, None, 0),
    ("M200,300H640A90,90 0 0 1 730,390V772A90,90 0 0 1 640,862H200A90,90 0 0 1 110,772V390A90,90 0 0 1 200,300Z", FONDO, None, 0),
    ("M798,410A54,54 0 1 1 906,410A54,54 0 1 1 798,410Z", "#FF8733", None, 0),
    ("M798,560A54,54 0 1 1 906,560A54,54 0 1 1 798,560Z", FONDO, None, 0),
    ("M812,690H892M812,760H892", None, FONDO, 28),
]
OJO = (440 / 1024, 420 - 220, 581 - 220)      # escala, x, y
LOGO = "".join(f'<path android:pathData="{d}"' + (f' android:fillColor="{r}"' if r else "")
               + (f' android:strokeColor="{s}" android:strokeWidth="{g}" android:strokeLineCap="round" android:strokeLineJoin="round"' if s else "")
               + "/>" for d, r, s, g in TELE) \
    + f'<group android:scaleX="{OJO[0]}" android:scaleY="{OJO[0]}" android:translateX="{OJO[1]}" android:translateY="{OJO[2]}">{LLAMA}</group>'

def vector(lado, motivo):
    """El logo centrado, de `motivo` unidades, en un lienzo cuadrado de `lado`."""
    e, m = motivo / 1024, (lado - motivo) / 2
    return (f'<vector {NS} xmlns:aapt="http://schemas.android.com/aapt" android:width="{lado}dp" android:height="{lado}dp" '
            f'android:viewportWidth="{lado}" android:viewportHeight="{lado}"><group android:scaleX="{e}" android:scaleY="{e}" '
            f'android:translateX="{m}" android:translateY="{m}">{LOGO}</group></vector>\n')

def palabra(texto, x, base, escala):
    """Contorno del texto; devuelve (ruta SVG, x final)."""
    gl, cmap, pen = fuente.getGlyphSet(), fuente.getBestCmap(), None
    pen = SVGPathPen(gl)
    for c in texto:
        g = gl[cmap[ord(c)]]
        g.draw(TransformPen(pen, (escala, 0, 0, -escala, x, base)))
        x += (g.width + 40) * escala
    return pen.getCommands(), x

def ancho(texto, escala): return palabra(texto, 0, 0, escala)[1]

ALTO = fuente["OS/2"].sCapHeight
def rotulo(w, h):
    esc = h / ALTO
    esc = min(esc, w / ancho("NoxTv", 1))
    x0 = (w - ancho("NoxTv", esc)) / 2
    base = (h + ALTO * esc) / 2
    a, x = palabra("Nox", x0, base, esc)
    return a, palabra("Tv", x, base, esc)[0]

def png(svg, ruta, w, h):
    r = sal / ruta
    r.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.argv[4] if len(sys.argv) > 4 else "rsvg-convert", "-w", str(w), "-h", str(h), "-o", str(r)],
                   input=svg.encode(), check=True)

def incrustar(svg, x, y, lado):
    t = Path(svg).read_text()
    t = re.sub(r"<title>.*?</title>", "", t)
    return re.sub(r'<svg [^>]*viewBox="([^"]+)"[^>]*>', rf'<svg x="{x}" y="{y}" width="{lado}" height="{lado}" viewBox="\1">', t, count=1)

CAB = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {0} {1}">'
simbolo = sal.parent / "logo.svg"
simbolo.parent.mkdir(parents=True, exist_ok=True)
simbolo.write_text(CAB.format(1024, 1024) + "".join(
    f'<path d="{d}" fill="{r or "none"}" stroke="{s or "none"}" stroke-width="{g}" stroke-linecap="round" stroke-linejoin="round"/>' for d, r, s, g in TELE)
    + incrustar(kit / "assets/logo/simbolo.svg", OJO[1], OJO[2], 1024 * OJO[0]) + "</svg>\n")

# Rótulo de dentro de la app: OwnTV lo pinta en dos piezas («own» crema, «tv» acento) de 988 × 182.
for pieza, d in zip(("own", "tv"), rotulo(988, 150)):
    d2 = d
    escribir(f"drawable/owntv_wordmark_{pieza}.xml",
             f'<vector {NS} android:width="988dp" android:height="182dp" android:viewportWidth="988" android:viewportHeight="182">'
             f'<group android:translateY="16"><path android:pathData="{d2}" android:fillColor="#FFFFFFFF"/></group></vector>\n')

# El triángulo que OwnTV pinta encima de su logo no pinta nada aquí.
for n in ("owntv_mark_play", "owntv_mark_play_small"):
    escribir(f"drawable/{n}.xml", f'<vector {NS} android:width="56dp" android:height="56dp" android:viewportWidth="56" '
             'android:viewportHeight="56"><path android:pathData="M0,0h1v1h-1z" android:fillColor="#00000000"/></vector>\n')

a, b = rotulo(172, 40)
banner = (CAB.format(320, 180) + f'<rect width="320" height="180" fill="{FONDO}"/>' + incrustar(simbolo, 22, 44, 92)
          + f'<g transform="translate(126 70)"><path fill="{CREMA}" d="{a}"/><path fill="{NARANJA}" d="{b}"/></g></svg>')
a, b = rotulo(150, 32)
nombre = CAB.format(200, 80) + f'<g transform="translate(25 24)"><path fill="{CREMA}" d="{a}"/><path fill="{NARANJA}" d="{b}"/></g></svg>'
frente = CAB.format(108, 108) + incrustar(simbolo, 27, 27, 54) + "</svg>"

for c in COLORES:
    escribir(f"drawable/owntv_mark_{c}.xml", vector(56, 54))
    escribir(f"drawable/owntv_mark_small_{c}.xml", vector(56, 55))
    escribir(f"drawable/owntv_splash_static_{c}.xml", vector(108, 58))
    escribir(f"drawable/owntv_splash_{c}.xml", vector(108, 58))
    png(banner, f"drawable-xhdpi/owntv_banner_{c}.png", 640, 360)
    for d, k in dict(mdpi=1, hdpi=1.5, xhdpi=2, xxhdpi=3, xxxhdpi=4).items():
        png(nombre, f"drawable-{d}/owntv_splash_name_{c}.png", int(200 * k), int(80 * k))
        png(frente, f"mipmap-{d}/owntv_icon_{c}_foreground.png", int(108 * k), int(108 * k))

escribir("values/nox_marca.xml", '<resources>\n    <string name="app_name" translatable="false">NoxTv</string>\n'
         f'    <color name="owntv_window_bg">{FONDO}</color>\n'
         + "".join(f'    <color name="owntv_icon_bg_{c}">{FONDO}</color>\n' for c in COLORES) + "</resources>\n")
print(len(COLORES), "colores;", sum(1 for p in sal.rglob("*") if p.is_file()), "recursos")
