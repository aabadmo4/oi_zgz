"""Utilidades comunes de los scripts: lectura y escritura de JSON, rutas, sitemap y portada (sin red)."""

import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import actualizar_datos as a
import generar_paginas as g
import licencia


class TestJson(unittest.TestCase):
    def test_leer_json_devuelve_el_defecto_si_falta_o_no_es_valido(self):
        with tempfile.TemporaryDirectory() as tmp:
            roto = Path(tmp) / "roto.json"
            roto.write_text("{no es json", encoding="utf-8")
            for mod in (a, g):
                with self.subTest(modulo=mod.__name__):
                    self.assertEqual(mod.leer_json(Path(tmp) / "no-existe.json", {}), {})
                    self.assertEqual(mod.leer_json(roto, []), [])

    def test_escribir_json_crea_la_carpeta_y_conserva_los_acentos(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "sub" / "x.json"
            a.escribir_json(ruta, {"nombre": "Peñaflor"}, indent=1)
            self.assertEqual(ruta.read_text(encoding="utf-8"), '{\n "nombre": "Peñaflor"\n}')
            self.assertEqual(a.leer_json(ruta, None), {"nombre": "Peñaflor"})


class TestRutas(unittest.TestCase):
    def test_las_rutas_de_datos_no_dependen_del_directorio_actual(self):
        self.assertTrue(a.SALIDA.is_absolute())
        self.assertEqual(a.SALIDA, RAIZ / "data/incidencias.json")
        self.assertEqual(a.CACHE, RAIZ / "data/geocache_v2.json")
        self.assertTrue(all(f.is_file() for f in a.NOMBRES_MANUALES))

    def test_licencia_compartida(self):
        self.assertEqual(
            a.LICENCIA_DATOS,
            {"licencia": licencia.LICENCIA, "licencia_url": licencia.LICENCIA_URL, "atribucion": licencia.ATRIBUCION},
        )

    def test_plantillas_presentes(self):
        self.assertIn(":root{", g.CSS)
        self.assertIn("gtag(", g.GA_HEAD)
        self.assertIn("[hidden]", g.CSS_AGUA)
        self.assertIn("__PTS__", g.JS_AGUA)
        self.assertIn("__COLOR__", g.JS_AGUA)


class TestSitemapYPortada(unittest.TestCase):
    def test_sitemap(self):
        vias = {
            "coso": {"nombre": "Coso", "principal": True, "incidencias": [{"tipo": "Obras"}]},
            "gran-via": {"nombre": "Gran Vía", "principal": True, "incidencias": []},
        }
        urls = g.urls_sitemap(vias, {})
        self.assertIn(("/vias/coso.html", "daily", "0.7"), urls)
        self.assertNotIn("/vias/gran-via.html", [u for u, _, _ in urls])  # principal sin incidencias: noindex
        xml = g.sitemap_xml("https://ejemplo.es", urls, "2026-11-23")
        self.assertTrue(xml.startswith('<?xml version="1.0" encoding="UTF-8"?>'))
        self.assertIn("<loc>https://ejemplo.es/vias/coso.html</loc><lastmod>2026-11-23</lastmod>", xml)
        self.assertNotIn("<lastmod>", g.sitemap_xml("https://ejemplo.es", urls, None))

    def test_rellenar_portada(self):
        h = (
            '<span id="estado">Cargando…</span><p id="resumen">ejemplo</p>'
            "<!--INC-->x<!--/INC--><!--AGUA-->x<!--/AGUA--><!--VIAS-->x<!--/VIAS-->"
        )
        vias = {"coso": {"nombre": "Coso", "principal": True, "incidencias": []}}
        out = g.rellenar_portada(h, vias, [("coso", "Coso")], [], {}, "2026-11-23T10:01+01:00", "2026-11-23")
        self.assertIn('<li><a href="/vias/coso.html">Coso</a></li>', out)
        self.assertIn('<span id="estado">Actualizado ', out)
        self.assertNotIn("Cargando…", out)
        self.assertNotIn(">x<", out)
        self.assertEqual(out.count("<!--VIAS-->"), 1)

    def test_recordar_vias_conocidas_no_rompe_urls(self):
        vias = {"calle-a": {"nombre": "Calle A", "principal": False, "incidencias": []}}
        conocidas = g.recordar_vias_conocidas(vias, {"calle-b": "Calle B"})
        self.assertEqual(conocidas, {"calle-a": "Calle A", "calle-b": "Calle B"})
        self.assertIn("calle-b", vias)


if __name__ == "__main__":
    unittest.main()
