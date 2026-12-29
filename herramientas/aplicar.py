#!/usr/bin/env python3
"""Pone la marca Nox a una copia limpia de OwnTV, justo antes de compilar.

Uso: aplicar.py <OwnTV> <OwnTV_Core> <dueño/repo de las versiones>
Solo cambia tres líneas de código y añade un archivo propio y recursos en app/src/standard/res, que Android
antepone a los de OwnTV. Si OwnTV cambia algo de lo que dependemos, falla y no se publica nada.
"""
import re, shutil, sys
from pathlib import Path

NOMBRE, PAQUETE = "NoxTv", "nox.tv"
app, core, repo = Path(sys.argv[1]) / "app", Path(sys.argv[2]) / "core/src/main/res", sys.argv[3]
marca = Path(__file__).resolve().parent.parent / "marca/res"
destino = app / "src/standard/res"

def cambiar(ruta, viejo, nuevo):
    t = ruta.read_text()
    if t.count(viejo) != 1:
        sys.exit(f"OwnTV ha cambiado: esperaba una vez {viejo!r} en {ruta}, hay {t.count(viejo)}")
    ruta.write_text(t.replace(viejo, nuevo))

cambiar(app / "build.gradle.kts", 'applicationId = "tv.own.owntv"', f'applicationId = "{PAQUETE}"')
cambiar(app / "src/main/java/tv/own/owntv/OwnTVApp.kt", 'releaseRepo = "ahXN00/OwnTV"', f'releaseRepo = "{repo}"')
cambiar(app / "src/main/java/tv/own/owntv/OwnTVApp.kt", '        Perf.stamp("koin-started")\n',
        '        Perf.stamp("koin-started")\n        tv.own.owntv.nox.NoxInicio.aplicar(this)\n')
codigo = app / "src/standard/java/tv/own/owntv/nox"
codigo.mkdir(parents=True)
shutil.copy(marca.parent / "codigo/NoxInicio.kt", codigo)

if destino.exists():
    sys.exit(f"OwnTV ya trae {destino}; hay que elegir otro sitio para la marca")
shutil.copytree(marca, destino)

# Los dibujos de marca de OwnTV que no tengan sustituto (p. ej. un icono de un color nuevo) son un fallo.
patron = re.compile(r"owntv_(banner|mark|splash|wordmark|icon_\w+_foreground)")
faltan = sorted(str(p.relative_to(core)) for p in core.rglob("owntv_*")
                if patron.match(p.name) and not (destino / p.relative_to(core)).exists())
if faltan:
    sys.exit("Faltan recursos de marca, hay que volver a generarlos: " + ", ".join(faltan))

# Textos: «OwnTV» pasa a «NoxTv» en inglés (por defecto) y español. Se sacan de cada versión,
# así que los textos nuevos también salen con la marca.
total = 0
for carpeta in ("values", "values-es", "values-es-rUS"):
    vistos = {}
    for f in sorted((core / carpeta).glob("strings*.xml")):
        for m in re.finditer(r'<string name="([^"]+)"[^>]*>.*?</string>', f.read_text(), re.S):
            cuerpo = m.group(0)
            nuevo = re.sub(r"(?<![\w/.])OwnTV(?![\w/.]*[/_])", NOMBRE, cuerpo)
            if nuevo != cuerpo:
                vistos[m.group(1)] = nuevo
    if vistos:
        (destino / carpeta).mkdir(parents=True, exist_ok=True)
        (destino / carpeta / "nox_textos.xml").write_text(
            '<resources xmlns:tools="http://schemas.android.com/tools" xmlns:xliff="urn:oasis:names:tc:xliff:document:1.2">\n    '
            + "\n    ".join(vistos.values()) + "\n</resources>\n")
        total += len(vistos)
if not total:
    sys.exit("No he encontrado ningún texto con «OwnTV»: ha cambiado la estructura")
print(f"Marca aplicada: 3 líneas, {total} textos y {sum(1 for p in marca.rglob('*') if p.is_file())} recursos")
