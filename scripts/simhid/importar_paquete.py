"""Importa al sitio el paquete SIMHID que entrega el profesor Holger Benavides.

Uso, desde la raíz del repositorio:

    python scripts/simhid/importar_paquete.py "<SIMHID_x.y.z.zip o carpeta SIMHID>"

El paquete es la fuente: las páginas se copian sin tocar sus cálculos ni sus textos.
Solo cambian tres cosas para que funcionen dentro del sitio:

- el logo enlaza a la portada del sitio (/) y "Volver a SIMHID" al bloque /#simhid;
- simhid.css y simhid.js llevan ?v=<versión>, porque el servidor guarda en caché
  los archivos estáticos y sin ese parámetro los navegadores seguirían usando los anteriores;
- no se copian la portada index.html ni LEEME.txt del paquete: en el sitio la lista
  de simuladores está en la página Software (SIMHID_GROUPS en constants.tsx).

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
TOOLS = [
    "maxima-eficiencia-hidraulica",
    "filtracion-seccion-optima",
    "tuberias-parcialmente-llenas",
    "perdidas-de-carga",
]
ASSETS = ["simhid.css", "simhid.js", "favicon.svg", "swam-logo-full.png"]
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
        fail(f"se esperaba una carpeta con assets/simhid.js dentro de {path}, hay {len(hits)}")
    return hits[0]


def rep(s, old, new, n, label):
    c = s.count(old)
    if c != n:
        fail(f"{label}: '{old}' aparece {c} veces, se esperaban {n}")
    return s.replace(old, new)


def node_check(code, label):
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as t:
        t.write(code)
    r = subprocess.run(["node", "--check", t.name], capture_output=True, text=True)
    Path(t.name).unlink()
    if r.returncode:
        fail(f"JavaScript inválido en {label}:\n{r.stderr}")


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
        node_check(js, "assets/simhid.js")

        pages = {}
        for slug in TOOLS:
            src = root / slug / "index.html"
            if not src.exists():
                fail(f"falta {slug}/index.html")
            s = src.read_text(encoding="utf-8")
            s = rep(s, '<a class="sh-brand" href="../index.html"', '<a class="sh-brand" href="/"', 1, slug)
            s = rep(s, '<a class="sh-back" href="../index.html">', '<a class="sh-back" href="/#simhid">', 1, slug)
            s = rep(s, 'href="../assets/simhid.css"', f'href="../assets/simhid.css?v={version}"', 1, slug)
            s = rep(s, 'src="../assets/simhid.js"', f'src="../assets/simhid.js?v={version}"', 1, slug)
            if 'href="../index.html"' in s:
                fail(f"{slug}: queda un enlace a la portada del paquete")
            low = s.lower()
            for bad in PROHIBIDO:
                if bad in low:
                    fail(f"{slug}: contiene '{bad}'")
            for i, code in enumerate(re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", s, re.S)):
                node_check(code, f"{slug} (script {i})")
            pages[slug] = s

        for name in ASSETS:
            if not (root / "assets" / name).exists():
                fail(f"falta assets/{name}")

        # Todo validado: se escribe.
        (DEST / "assets").mkdir(parents=True, exist_ok=True)
        for name in ASSETS:
            shutil.copy2(root / "assets" / name, DEST / "assets" / name)
        for slug, s in pages.items():
            (DEST / slug).mkdir(parents=True, exist_ok=True)
            with open(DEST / slug / "index.html", "w", encoding="utf-8", newline="\n") as fh:
                fh.write(s)

    print(f"SIMHID {version} importado en {DEST}")
    for slug in TOOLS:
        print(f"  /simhid/{slug}/index.html")


if __name__ == "__main__":
    main()
