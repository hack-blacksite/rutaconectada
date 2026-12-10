"""Pruebas de las cinco consultas de contexto sobre la red semilla."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import consultas
from datos import construir_desde_archivo

SEMILLA = Path(__file__).resolve().parent.parent / "data" / "semilla.json"


class TestConsultas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = construir_desde_archivo(SEMILLA)

    def test_conteos_del_grafo(self):
        # 6 zonas + 4 bodegas + 5 clientes + 4 vehículos + 4 mensajeros
        # + 4 rutas + 7 envíos + 2 incidentes = 36 nodos
        self.assertEqual(self.g.total_nodos(), 36)
        self.assertGreater(self.g.total_relaciones(), 50)

    def test_impacto_incidente_corredor_sur(self):
        filas = consultas.impacto_incidente(self.g, "Cierre vial en el Corredor Sur")
        self.assertEqual([f["envio"] for f in filas], ["ENV-001", "ENV-002"])
        clientes = {f["cliente"] for f in filas}
        self.assertEqual(clientes, {"Farmacias del Istmo", "TecnoHogar Panamá"})
        self.assertTrue(all(f["ruta"] == "R-101" for f in filas))

    def test_impacto_incidente_inexistente(self):
        self.assertEqual(consultas.impacto_incidente(self.g, "No existe"), [])

    def test_relevo_de_ana_rios(self):
        filas = consultas.relevos_para(self.g, "Ana Ríos")
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]["mensajero"], "Luis Herrera")
        self.assertEqual(filas[0]["tipo_vehiculo"], "furgoneta")
        self.assertEqual(set(filas[0]["zonas_compartidas"]), {"Oeste", "Norte"})

    def test_relevo_sin_candidato(self):
        # María Chen conduce camión y ningún otro mensajero de camión
        # comparte sus zonas: no hay relevo válido.
        self.assertEqual(consultas.relevos_para(self.g, "María Chen"), [])

    def test_ruta_colon_david_pasa_por_central(self):
        res = consultas.ruta_entre_bodegas(self.g, "Bodega Colón", "Bodega David")
        self.assertIsNotNone(res)
        self.assertEqual(
            res["bodegas"],
            ["Bodega Colón", "Bodega Central Tocumen", "Bodega David"],
        )
        self.assertEqual(res["km_total"], 78 + 420)
        self.assertEqual(res["saltos"], 2)

    def test_ruta_directa_central_colon(self):
        res = consultas.ruta_entre_bodegas(
            self.g, "Bodega Central Tocumen", "Bodega Colón"
        )
        self.assertEqual(res["km_total"], 78)
        self.assertEqual(res["saltos"], 1)

    def test_clientes_conectados_farmacias(self):
        filas = consultas.clientes_conectados(self.g, "Farmacias del Istmo")
        por_cliente = {f["cliente"]: f["rutas_compartidas"] for f in filas}
        self.assertEqual(por_cliente["TecnoHogar Panamá"], ["R-101"])
        self.assertEqual(por_cliente["Distribuidora Litoral"], ["R-102"])
        self.assertNotIn("Farmacias del Istmo", por_cliente)

    def test_cadena_envio_005(self):
        cadena = consultas.cadena_envio(self.g, "ENV-005")
        self.assertEqual(cadena["cliente"], "AgroExport Chiriquí")
        self.assertEqual(cadena["ruta"], "R-104")
        self.assertEqual(cadena["mensajero"], "María Chen")
        self.assertEqual(cadena["vehiculo"], "C-301 (camión)")
        self.assertEqual(cadena["bodega"], "Bodega Colón")
        self.assertEqual(cadena["zona_destino"], "Chiriquí")

    def test_cadena_envio_inexistente(self):
        self.assertIsNone(consultas.cadena_envio(self.g, "ENV-999"))


if __name__ == "__main__":
    unittest.main()
