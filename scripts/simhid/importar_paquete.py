"""Importa al sitio el paquete SIMHID que entrega el profesor Holger Benavides.

Uso, desde la raíz del repositorio:

    python scripts/simhid/importar_paquete.py "<SIMHID_x.y.z.zip o carpeta del paquete>"

Busca dentro del zip o de la carpeta la copia web de SIMHID: la carpeta que tiene
assets/simhid.js (desde la 1.2.0 es 1_pagina_web/simhid; los componentes
individuales no se usan en el sitio). Cada subcarpeta con index.html es un simulador.

El paquete es la fuente: las páginas se copian sin tocar sus cálculos ni sus textos.
Solo se ajusta lo necesario para que funcionen dentro del sitio, y solo si el paquete
no lo trae ya hecho (desde la 1.2.0 viene adaptado):

- el logo enlaza a la portada del sitio (/) y "Volver a SIMHID" al bloque /#simhid;
- los archivos comunes de assets/ y el i18n.js propio llevan ?v=<versión>, porque el
  servidor guarda en caché los archivos estáticos;
- no se copian la portada index.html ni LEEME.txt: en el sitio la lista de
  simuladores está en la página Software (SIMHID_GROUPS en constants.tsx).

Cada reemplazo comprueba cuántas veces aparece el texto. Si el paquete cambió de forma,
el script se detiene antes de escribir.
"""
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEST = REPO / "public" / "simhid"
# Archivos comunes que se copian si existen; simhid.css y simhid.js son obligatorios.
ASSETS = ["simhid.css", "simhid.js", "i18n.js", "favicon.svg", "swam-logo-full.png"]
REQUIRED_ASSETS = ["simhid.css", "simhid.js", "favicon.svg", "swam-logo-full.png"]
# Archivos propios de cada simulador, además de index.html.
TOOL_FILES = ["i18n.js"]
PROHIBIDO = ["gemini", "bard", "firebase", "generativelanguage", "downloadhtml"]


def fail(msg):
    sys.exit(f"ERROR: {msg}")


def find_root(path: Path, tmp: Path) -> Path:
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if name.startswith("/") or ".." in Path(name).parts:
                    fail(f"ruta no permitida en el zip: {name}")
            z.extractall(tmp)
        path = tmp
    hits = [p.parent.parent for p in path.rglob("assets/simhid.js")]
    if len(hits) != 1:
        fail(f"se esperaba una sola carpeta con assets/simhid.js dentro de {path}, hay {len(hits)}")
    return hits[0]


def rep(s, old, new, label):
    c = s.count(old)
    if c != 1:
        fail(f"{label}: '{old}' aparece {c} veces, se esperaba 1")
    return s.replace(old, new)


def adapt(s, slug, version):
    """Deja la página lista para el sitio. Acepta páginas ya adaptadas."""
    # Navegación: logo a la portada del sitio, "Volver" al bloque SIMHID.
    if '<a class="sh-brand" href="/"' not in s:
        s = rep(s, '<a class="sh-brand" href="../index.html"', '<a class="sh-brand" href="/"', slug)
    if '<a class="sh-back" href="/#simhid">' not in s:
        s = rep(s, '<a class="sh-back" href="../index.html">', '<a class="sh-back" href="/#simhid">', slug)
    # Versión en los archivos enlazados: se quita la que traiga y se pone la del paquete.
    refs = r'((?:href|src)="(?:\.\./assets/(?:simhid\.css|simhid\.js|i18n\.js)|i18n\.js))(?:\?v=[^"]*)?"'
    s, n = re.subn(refs, rf'\1?v={version}"', s)
    if n < 2:
        fail(f"{slug}: no enlaza simhid.css y simhid.js")
    if 'href="../index.html"' in s:
        fail(f"{slug}: queda un enlace a la portada del paquete")
    return s


def node_check(code, label):
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as t:
        t.write(code)
    r = subprocess.run(["node", "--check", t.name], capture_output=True, text=True)
    Path(t.name).unlink()
    if r.returncode:
        fail(f"JavaScript inválido en {label}:\n{r.stderr}")


def check_content(text, label):
    low = text.lower()
    for bad in PROHIBIDO:
        if bad in low:
            fail(f"{label}: contiene '{bad}'")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def main():
    if len(sys.argv) != 2:
        fail(__doc__)
    with tempfile.TemporaryDirectory() as tmp:
        root = find_root(Path(sys.argv[1]), Path(tmp))
        js = (root / "assets" / "simhid.js").read_text(encoding="utf-8")
        m = re.search(r'version:\s*"([^"]+)"', js)
        if not m:
            fail("no se encontró la versión en el bloque META de simhid.js")
        version = m.group(1)

        for name in REQUIRED_ASSETS:
            if not (root / "assets" / name).exists():
                fail(f"falta assets/{name}")
        for name in ASSETS:
            p = root / "assets" / name
            if p.suffix == ".js" and p.exists():
                text = p.read_text(encoding="utf-8")
                node_check(text, f"assets/{name}")
                check_content(text, f"assets/{name}")

        tools = sorted(p.parent.name for p in root.glob("*/index.html") if p.parent.name != "assets")
        if not tools:
            fail("el paquete no tiene simuladores")

        pages, extras = {}, {}
        for slug in tools:
            s = adapt((root / slug / "index.html").read_text(encoding="utf-8"), slug, version)
            check_content(s, slug)
            for i, code in enumerate(re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", s, re.S)):
                node_check(code, f"{slug} (script {i})")
            pages[slug] = s
            for name in TOOL_FILES:
                p = root / slug / name
                if p.exists():
                    text = p.read_text(encoding="utf-8")
                    node_check(text, f"{slug}/{name}")
                    check_content(text, f"{slug}/{name}")
                    extras[(slug, name)] = text
                elif f'src="{name}?v=' in s:
                    fail(f"{slug}: enlaza {name} pero el archivo no está en el paquete")

        # Todo validado: se escribe.
        (DEST / "assets").mkdir(parents=True, exist_ok=True)
        for name in ASSETS:
            if (root / "assets" / name).exists():
                shutil.copy2(root / "assets" / name, DEST / "assets" / name)
        for slug, s in pages.items():
            write(DEST / slug / "index.html", s)
        for (slug, name), text in extras.items():
            write(DEST / slug / name, text)

    print(f"SIMHID {version} importado en {DEST}")
    for slug in tools:
        print(f"  /simhid/{slug}/index.html")
    print("Revise SIMHID_GROUPS en constants.tsx: cada simulador debe estar en la lista.")


if __name__ == "__main__":
    main()
