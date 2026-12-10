"""Pruebas de la capa de acceso: selección de motor y reapertura
del almacén persistente."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import relate_adapter
from datos import construir_desde_archivo

SEMILLA = Path(__file__).resolve().parent.parent / "data" / "semilla.json"


class TestAdapter(unittest.TestCase):
    def test_motor_local_forzado(self):
        os.environ["RUTA_CONECTADA_FORZAR_LOCAL"] = "1"
        try:
            self.assertEqual(relate_adapter.motor_activo(), "local")
        finally:
            del os.environ["RUTA_CONECTADA_FORZAR_LOCAL"]

    def test_abrir_grafo_desde_almacen_guardado(self):
        grafo = construir_desde_archivo(SEMILLA)
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "grafo.rl.json"
            grafo.guardar(ruta)
            reabierto = relate_adapter.abrir_grafo(ruta)
            self.assertEqual(reabierto.total_nodos(), grafo.total_nodos())
            self.assertEqual(reabierto.total_relaciones(), grafo.total_relaciones())

    def test_abrir_grafo_sin_almacen_devuelve_grafo_vacio(self):
        grafo = relate_adapter.abrir_grafo()
        self.assertEqual(grafo.total_nodos(), 0)


if __name__ == "__main__":
    unittest.main()
