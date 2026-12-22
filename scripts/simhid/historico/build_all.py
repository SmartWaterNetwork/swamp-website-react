"""Regenera las 4 páginas SIMHID en public/simhid/ a partir de los HTML originales.

Uso (desde la raíz del repositorio):
    python scripts/simhid/build_all.py "<carpeta con los HTML originales>"

Cada script falla, sin escribir nada, si el original cambió de forma que algún
reemplazo ya no coincide. En ese caso hay que ajustar el script de esa herramienta.
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = REPO / "public" / "simhid"

TOOLS = [
    ("build_meh.py", "Simulador_Maxima_Eficiencia_Hidraulica.html", "maxima-eficiencia-hidraulica"),
    ("build_filtracion.py", "minima_filtracion_meh_seccion_optima_4_secciones.html", "filtracion-seccion-optima"),
    ("build_tuberias.py", "hidraulica_tuberias_circulares_manning_tau.html", "tuberias-parcialmente-llenas"),
    ("build_perdidas.py", "perdidas_carga_tuberias_presion_comparativa_metodos.html", "perdidas-de-carga"),
]


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    src_dir = pathlib.Path(sys.argv[1])
    failed = []
    for script, original, slug in TOOLS:
        src = src_dir / original
        if not src.is_file():
            print(f"[omitido] no existe {src}")
            failed.append(slug)
            continue
        dst = OUT / slug / "index.html"
        result = subprocess.run([sys.executable, "-I", str(HERE / script), str(src), str(dst)])
        if result.returncode != 0:
            failed.append(slug)
    if failed:
        print("Con errores:", ", ".join(failed))
        return 1
    print("Las 4 páginas SIMHID se regeneraron correctamente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
