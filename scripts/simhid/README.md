# SIMHID: actualización de los simuladores

Las páginas de `public/simhid/` **no se editan a mano**. Su fuente es el paquete `SIMHID_x.y.z.zip` que entrega el profesor Holger Benavides: los cálculos, los textos y el estilo se corrigen en el paquete y después se importan al sitio.

## Importar una versión nueva

Desde la raíz del repositorio, con Python 3 y Node.js (se usa `node --check` para validar el JavaScript):

```bash
python scripts/simhid/importar_paquete.py "<ruta>/SIMHID_1.0.0.zip"
```

También acepta la carpeta `SIMHID` ya descomprimida. El script:

- copia las cuatro herramientas y `assets/` (`simhid.css`, `simhid.js`, `favicon.svg`, logo);
- hace que el logo enlace a `/` y "Volver a SIMHID" a `/#simhid`;
- agrega `?v=<versión>` a `simhid.css` y `simhid.js`. La versión se lee del bloque `META` de `simhid.js`. Sin ese parámetro, la caché del servidor seguiría sirviendo los archivos anteriores;
- no copia la portada `index.html` ni `LEEME.txt` del paquete, porque en el sitio la lista está en la página Software.

Si el paquete cambió de forma (otro enlace, otro nombre de archivo), el script se detiene sin escribir nada.

Después de importar, revisa en `constants.tsx` (`SIMHID_GROUPS`) que los nombres y las descripciones coincidan con los de la portada del paquete.

## Agregar un simulador nuevo

1. El profesor lo incluye en el paquete, en su propia carpeta y con la misma barra superior que las demás.
2. Agrega la carpeta a `TOOLS` en `importar_paquete.py` e impórtalo.
3. Agrégalo a `SIMHID_GROUPS` en `constants.tsx`. Los enlaces usan la ruta completa `.../index.html`, porque el servidor de desarrollo de Vite no abre `index.html` en carpetas de `public/`.

## historico/

Scripts de la primera integración (diciembre de 2026), que generaban las páginas a partir de los HTML originales de cada simulador. Solo sirven de referencia: si se ejecutan, sobrescriben la versión del profesor con la anterior.
