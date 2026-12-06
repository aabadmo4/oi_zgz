#!/usr/bin/env bash
# Construye el sitio publicable en una carpeta (por defecto _site), igual en local, en CI y en CD:
# copia los archivos estáticos y data/, y genera páginas de vías, cortes de agua, datos.html,
# sitemap.xml, robots.txt y llms.txt, además de rellenar los bloques de la portada.
#
# Uso: scripts/construir_sitio.sh [carpeta_salida]   (ruta relativa a la raíz del repo; PYTHON=... para elegir intérprete)
# Ojo: generar_paginas.py también actualiza data/vias_conocidas.json y data/historial_vias.json.
set -euo pipefail

cd "$(dirname "$0")/.."
salida="${1:-_site}"

if [ -e "$salida" ]; then
  echo "La carpeta de salida '$salida' ya existe; bórrala antes de construir." >&2
  exit 1
fi

mkdir -p "$salida"
# Si añades a la web un archivo de otro tipo (CSS, JS externo...), inclúyelo aquí.
cp -r ./*.html ./*.jpg ./*.png ./*.ico CNAME ads.txt robots.txt sitemap.xml data "$salida"/
touch "$salida/.nojekyll"
"${PYTHON:-python3}" scripts/generar_paginas.py "$salida"
