"""Motor de grafos embebido en Python puro.

Implementa el mismo modelo de datos que usa Relate (la base de grafos
embebida de Neo4j): nodos con etiquetas y propiedades, relaciones con
tipo y propiedades, y persistencia en un único archivo inspeccionable.

Este motor es el respaldo local del proyecto: la capa de acceso
(`relate_adapter.py`) usa Relate real cuando el paquete `relate-db`
está disponible y verificado, y este motor cuando no. La API pública
es la misma en ambos casos, así que el resto de la aplicación no
distingue qué motor está debajo.
"""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path


class Nodo:
    """Un nodo del grafo: id, conjunto de etiquetas y propiedades."""

    __slots__ = ("id", "etiquetas", "propiedades")

    def __init__(self, id: int, etiquetas, propiedades: dict):
        self.id = id
        self.etiquetas = set(etiquetas)
        self.propiedades = dict(propiedades)

    def __repr__(self):  # pragma: no cover - ayuda de depuración
        return f"Nodo({self.id}, {sorted(self.etiquetas)}, {self.propiedades})"


class Relacion:
    """Una relación dirigida con tipo y propiedades."""

    __slots__ = ("id", "origen", "destino", "tipo", "propiedades")

    def __init__(self, id: int, origen: int, destino: int, tipo: str, propiedades: dict):
        self.id = id
        self.origen = origen
        self.destino = destino
        self.tipo = tipo
        self.propiedades = dict(propiedades)

    def __repr__(self):  # pragma: no cover - ayuda de depuración
        return f"Relacion({self.origen} -[{self.tipo}]-> {self.destino})"


class MotorGrafo:
    """Grafo embebido con persistencia en un solo archivo JSON.

    El archivo resultante es el «almacén persistente» del proyecto:
    cualquier persona puede abrirlo y recorrer nodos y relaciones sin
    ejecutar código, igual que se inspecciona un almacén de Relate.
    """

    def __init__(self):
        self._nodos: dict[int, Nodo] = {}
        self._relaciones: dict[int, Relacion] = {}
        self._siguiente_nodo = 1
        self._siguiente_relacion = 1

    # ------------------------------------------------------------------
    # Escritura
    # ------------------------------------------------------------------
    def crear_nodo(self, etiquetas, **propiedades) -> Nodo:
        nodo = Nodo(self._siguiente_nodo, etiquetas, propiedades)
        self._nodos[nodo.id] = nodo
        self._siguiente_nodo += 1
        return nodo

    def crear_relacion(self, origen: int, destino: int, tipo: str, **propiedades) -> Relacion:
        if origen not in self._nodos or destino not in self._nodos:
            raise ValueError("Ambos extremos de la relación deben existir")
        rel = Relacion(self._siguiente_relacion, origen, destino, tipo, propiedades)
        self._relaciones[rel.id] = rel
        self._siguiente_relacion += 1
        return rel

    # ------------------------------------------------------------------
    # Lectura básica
    # ------------------------------------------------------------------
    def nodo(self, id: int) -> Nodo:
        return self._nodos[id]

    def total_nodos(self) -> int:
        return len(self._nodos)

    def total_relaciones(self) -> int:
        return len(self._relaciones)

    def buscar(self, etiqueta: str | None = None, **propiedades) -> list[Nodo]:
        """Equivale a MATCH (n:Etiqueta {clave: valor}) RETURN n."""
        resultado = []
        for nodo in self._nodos.values():
            if etiqueta is not None and etiqueta not in nodo.etiquetas:
                continue
            if all(nodo.propiedades.get(k) == v for k, v in propiedades.items()):
                resultado.append(nodo)
        return resultado

    def buscar_uno(self, etiqueta: str | None = None, **propiedades) -> Nodo | None:
        encontrados = self.buscar(etiqueta, **propiedades)
        return encontrados[0] if encontrados else None

    def relaciones_desde(self, nodo_id: int, tipo: str | None = None) -> list[Relacion]:
        return [
            r for r in self._relaciones.values()
            if r.origen == nodo_id and (tipo is None or r.tipo == tipo)
        ]

    def relaciones_hacia(self, nodo_id: int, tipo: str | None = None) -> list[Relacion]:
        return [
            r for r in self._relaciones.values()
            if r.destino == nodo_id and (tipo is None or r.tipo == tipo)
        ]

    def vecinos(self, nodo_id: int, tipo: str | None = None,
                direccion: str = "salida") -> list[Nodo]:
        """Nodos a un salto. direccion: 'salida', 'entrada' o 'ambas'."""
        ids: list[int] = []
        if direccion in ("salida", "ambas"):
            ids += [r.destino for r in self.relaciones_desde(nodo_id, tipo)]
        if direccion in ("entrada", "ambas"):
            ids += [r.origen for r in self.relaciones_hacia(nodo_id, tipo)]
        vistos: list[int] = []
        for i in ids:
            if i not in vistos:
                vistos.append(i)
        return [self._nodos[i] for i in vistos]

    # ------------------------------------------------------------------
    # Recorridos
    # ------------------------------------------------------------------
    def camino_mas_corto(self, origen: int, destino: int,
                         tipos: set[str] | None = None) -> list[int] | None:
        """BFS sobre las relaciones (en ambas direcciones).

        Equivale a shortestPath((a)-[*]-(b)) en Cypher, restringido a
        los tipos de relación indicados si se pasan.
        """
        if origen == destino:
            return [origen]
        visitados = {origen}
        padres: dict[int, int] = {}
        cola = deque([origen])
        while cola:
            actual = cola.popleft()
            for rel in self._relaciones.values():
                if tipos is not None and rel.tipo not in tipos:
                    continue
                if rel.origen == actual:
                    otro = rel.destino
                elif rel.destino == actual:
                    otro = rel.origen
                else:
                    continue
                if otro in visitados:
                    continue
                visitados.add(otro)
                padres[otro] = actual
                if otro == destino:
                    camino = [destino]
                    while camino[-1] != origen:
                        camino.append(padres[camino[-1]])
                    camino.reverse()
                    return camino
                cola.append(otro)
        return None

    def recorrer(self, inicio: int, pasos: list[tuple[str, str]]) -> list[Nodo]:
        """Recorrido por patrón: lista de (tipo_relacion, direccion).

        Equivale a encadenar patrones en Cypher, p. ej.
        (a)-[:TIPO1]->(b)<-[:TIPO2]-(c).
        direccion es 'salida' o 'entrada' en cada paso.
        """
        actuales = [inicio]
        for tipo, direccion in pasos:
            siguientes: list[int] = []
            for nodo_id in actuales:
                for vecino in self.vecinos(nodo_id, tipo, direccion):
                    if vecino.id not in siguientes:
                        siguientes.append(vecino.id)
            actuales = siguientes
        return [self._nodos[i] for i in actuales]

    # ------------------------------------------------------------------
    # Persistencia (un solo archivo, inspeccionable)
    # ------------------------------------------------------------------
    def guardar(self, ruta: str | Path) -> Path:
        ruta = Path(ruta)
        datos = {
            "formato": "grafo-embebido-v1",
            "nodos": [
                {
                    "id": n.id,
                    "etiquetas": sorted(n.etiquetas),
                    "propiedades": n.propiedades,
                }
                for n in sorted(self._nodos.values(), key=lambda x: x.id)
            ],
            "relaciones": [
                {
                    "id": r.id,
                    "origen": r.origen,
                    "destino": r.destino,
                    "tipo": r.tipo,
                    "propiedades": r.propiedades,
                }
                for r in sorted(self._relaciones.values(), key=lambda x: x.id)
            ],
        }
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        return ruta

    @classmethod
    def cargar(cls, ruta: str | Path) -> "MotorGrafo":
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
        motor = cls()
        for nd in datos["nodos"]:
            nodo = Nodo(nd["id"], nd["etiquetas"], nd["propiedades"])
            motor._nodos[nodo.id] = nodo
        for rd in datos["relaciones"]:
            rel = Relacion(rd["id"], rd["origen"], rd["destino"], rd["tipo"], rd["propiedades"])
            motor._relaciones[rel.id] = rel
        if motor._nodos:
            motor._siguiente_nodo = max(motor._nodos) + 1
        if motor._relaciones:
            motor._siguiente_relacion = max(motor._relaciones) + 1
        return motor
