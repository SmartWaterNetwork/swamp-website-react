# SIMHID: actualización de los simuladores

Las páginas de `public/simhid/` **no se editan a mano**. Su fuente es el paquete `SIMHID_x.y.z.zip` que entrega el profesor Holger Benavides: los cálculos, los textos y el estilo se corrigen en el paquete y después se importan al sitio.

## Importar una versión nueva

Desde la raíz del repositorio, con Python 3 y Node.js (se usa `node --check` para validar el JavaScript):

```bash
python scripts/simhid/importar_paquete.py "<ruta>/SIMHID 1.2.0"
```

Acepta el zip o la carpeta del paquete. Busca dentro la copia web, la carpeta que tiene `assets/simhid.js` (desde la 1.2.0, `1_pagina_web/simhid`). Los componentes individuales (`2_componentes_individuales`) no se usan en el sitio. El script:

- copia cada simulador (toda subcarpeta con `index.html`, con su `i18n.js` si lo tiene) y `assets/` (`simhid.css`, `simhid.js`, `i18n.js`, `favicon.svg`, logo);
- si hace falta, hace que el logo enlace a `/` y "Volver a SIMHID" a `/#simhid`. Desde la 1.2.0 el paquete ya viene así;
- deja `?v=<versión>` en los CSS y JS enlazados. La versión se lee del bloque `META` de `simhid.js`. Sin ese parámetro, la caché del servidor seguiría sirviendo los archivos anteriores;
- no copia una portada `index.html` ni `LEEME.txt`, porque en el sitio la lista está en la página Software.

Si el paquete cambió de forma (otro enlace, un archivo que falta, JavaScript inválido), el script se detiene sin escribir nada.

Después de importar, revisa en `constants.tsx` (`SIMHID_GROUPS`) que estén todos los simuladores y que los nombres y las descripciones coincidan con los del LEEME del paquete.

## Agregar un simulador nuevo

1. El profesor lo incluye en el paquete, en su propia carpeta y con la misma barra superior que las demás.
2. Impórtalo: el script detecta la carpeta nueva.
3. Agrégalo a `SIMHID_GROUPS` en `constants.tsx`. Los enlaces usan la ruta completa `.../index.html`, porque el servidor de desarrollo de Vite no abre `index.html` en carpetas de `public/`.

## historico/

Scripts de la primera integración (diciembre de 2026), que generaban las páginas a partir de los HTML originales de cada simulador. Solo sirven de referencia: si se ejecutan, sobrescriben la versión del profesor con la anterior.
