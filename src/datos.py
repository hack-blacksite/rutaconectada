"""Construcción del grafo desde los datos semilla.

Modelo (qué se conecta con qué):

    (Envio)-[:PERTENECE_A]->(Cliente)
    (Envio)-[:VA_EN]->(Ruta)
    (Envio)-[:SALE_DE]->(Bodega)
    (Envio)-[:CON_DESTINO_A]->(Zona)
    (Ruta)-[:ASIGNADA_A]->(Mensajero)
    (Ruta)-[:CUBRE]->(Zona)
    (Mensajero)-[:CONDUCE]->(Vehiculo)
    (Mensajero)-[:CONOCE]->(Zona)
    (Bodega)-[:CONECTA_CON {km}]->(Bodega)
    (Incidente)-[:AFECTA_A]->(Ruta)
"""

from __future__ import annotations

import json
from pathlib import Path

try:
    from .motor_grafo import MotorGrafo
except ImportError:  # direct script / tests adjusting sys.path
    from motor_grafo import MotorGrafo


def construir_grafo(semilla: dict) -> MotorGrafo:
    g = MotorGrafo()
    por_clave: dict[tuple[str, str], int] = {}

    def registrar(etiqueta: str, clave: str, nodo_id: int):
        por_clave[(etiqueta, clave)] = nodo_id

    def buscar_id(etiqueta: str, clave: str) -> int:
        return por_clave[(etiqueta, clave)]

    for z in semilla["zonas"]:
        n = g.crear_nodo(["Zona"], nombre=z["nombre"])
        registrar("Zona", z["nombre"], n.id)

    for b in semilla["bodegas"]:
        n = g.crear_nodo(["Bodega"], nombre=b["nombre"], ciudad=b["ciudad"])
        registrar("Bodega", b["nombre"], n.id)

    for c in semilla["clientes"]:
        n = g.crear_nodo(["Cliente"], nombre=c["nombre"])
        registrar("Cliente", c["nombre"], n.id)

    for v in semilla["vehiculos"]:
        n = g.crear_nodo(["Vehiculo"], placa=v["placa"], tipo=v["tipo"])
        registrar("Vehiculo", v["placa"], n.id)

    for m in semilla["mensajeros"]:
        n = g.crear_nodo(["Mensajero"], nombre=m["nombre"])
        registrar("Mensajero", m["nombre"], n.id)
        g.crear_relacion(n.id, buscar_id("Vehiculo", m["conduce"]), "CONDUCE")
        for zona in m["conoce"]:
            g.crear_relacion(n.id, buscar_id("Zona", zona), "CONOCE")

    for r in semilla["rutas"]:
        n = g.crear_nodo(["Ruta"], codigo=r["codigo"])
        registrar("Ruta", r["codigo"], n.id)
        g.crear_relacion(n.id, buscar_id("Mensajero", r["mensajero"]), "ASIGNADA_A")
        for zona in r["cubre"]:
            g.crear_relacion(n.id, buscar_id("Zona", zona), "CUBRE")

    for e in semilla["envios"]:
        n = g.crear_nodo(["Envio"], codigo=e["codigo"], estado=e["estado"])
        registrar("Envio", e["codigo"], n.id)
        g.crear_relacion(n.id, buscar_id("Cliente", e["cliente"]), "PERTENECE_A")
        g.crear_relacion(n.id, buscar_id("Ruta", e["ruta"]), "VA_EN")
        g.crear_relacion(n.id, buscar_id("Bodega", e["bodega"]), "SALE_DE")
        g.crear_relacion(n.id, buscar_id("Zona", e["zona"]), "CON_DESTINO_A")

    for c in semilla["conexiones_bodegas"]:
        g.crear_relacion(
            buscar_id("Bodega", c["desde"]),
            buscar_id("Bodega", c["hasta"]),
            "CONECTA_CON",
            km=c["km"],
        )

    for i in semilla["incidentes"]:
        n = g.crear_nodo(["Incidente"], nombre=i["nombre"], gravedad=i["gravedad"])
        g.crear_relacion(n.id, buscar_id("Ruta", i["afecta_a"]), "AFECTA_A")

    return g


def cargar_semilla(ruta: str | Path) -> dict:
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def construir_desde_archivo(ruta_semilla: str | Path) -> MotorGrafo:
    return construir_grafo(cargar_semilla(ruta_semilla))
