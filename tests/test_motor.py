"""Pruebas del motor de grafos local y de la persistencia."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from motor_grafo import MotorGrafo


class TestMotorGrafo(unittest.TestCase):
    def setUp(self):
        self.g = MotorGrafo()
        self.a = self.g.crear_nodo(["Ciudad"], nombre="Panamá")
        self.b = self.g.crear_nodo(["Ciudad"], nombre="Colón")
        self.c = self.g.crear_nodo(["Ciudad"], nombre="David")
        self.g.crear_relacion(self.a.id, self.b.id, "CONECTA_CON", km=78)
        self.g.crear_relacion(self.b.id, self.c.id, "CONECTA_CON", km=498)

    def test_crear_y_buscar(self):
        encontrados = self.g.buscar("Ciudad", nombre="Colón")
        self.assertEqual(len(encontrados), 1)
        self.assertEqual(encontrados[0].id, self.b.id)
        self.assertEqual(self.g.total_nodos(), 3)
        self.assertEqual(self.g.total_relaciones(), 2)

    def test_relacion_con_extremo_inexistente_falla(self):
        with self.assertRaises(ValueError):
            self.g.crear_relacion(self.a.id, 9999, "CONECTA_CON")

    def test_vecinos_ambas_direcciones(self):
        nombres = {n.propiedades["nombre"] for n in self.g.vecinos(self.b.id, direccion="ambas")}
        self.assertEqual(nombres, {"Panamá", "David"})

    def test_camino_mas_corto(self):
        camino = self.g.camino_mas_corto(self.a.id, self.c.id)
        self.assertEqual(camino, [self.a.id, self.b.id, self.c.id])

    def test_camino_inexistente(self):
        aislado = self.g.crear_nodo(["Ciudad"], nombre="Isla")
        self.assertIsNone(self.g.camino_mas_corto(self.a.id, aislado.id))

    def test_persistencia_ida_y_vuelta(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "grafo.rl.json"
            self.g.guardar(ruta)
            cargado = MotorGrafo.cargar(ruta)
            self.assertEqual(cargado.total_nodos(), 3)
            self.assertEqual(cargado.total_relaciones(), 2)
            colon = cargado.buscar_uno("Ciudad", nombre="Colón")
            self.assertIsNotNone(colon)
            camino = cargado.camino_mas_corto(
                cargado.buscar_uno("Ciudad", nombre="Panamá").id,
                cargado.buscar_uno("Ciudad", nombre="David").id,
            )
            self.assertEqual(len(camino), 3)


if __name__ == "__main__":
    unittest.main()
