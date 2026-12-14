"""Consultas de contexto conectado.

Cada consulta responde una pregunta que una tabla plana no puede
responder sin cruzar muchas fuentes: la respuesta vive en las
relaciones, no en los datos sueltos. Al lado de cada función va el
Cypher equivalente que corre sobre Relate.
"""

from __future__ import annotations

try:
    from .motor_grafo import MotorGrafo
except ImportError:  # direct script / tests adjusting sys.path
    from motor_grafo import MotorGrafo


def _nombre(g: MotorGrafo, nodo_id: int, clave: str = "nombre") -> str:
    nodo = g.nodo(nodo_id)
    return nodo.propiedades.get(clave) or nodo.propiedades.get("codigo") or str(nodo_id)


def impacto_incidente(g: MotorGrafo, nombre_incidente: str) -> list[dict]:
    """¿Qué envíos y qué clientes golpea un incidente?

    Cypher:
        MATCH (i:Incidente {nombre: $n})-[:AFECTA_A]->(r:Ruta)
              <-[:VA_EN]-(e:Envio)-[:PERTENECE_A]->(c:Cliente)
        RETURN e.codigo, c.nombre
    """
    incidente = g.buscar_uno("Incidente", nombre=nombre_incidente)
    if incidente is None:
        return []
    rutas = g.vecinos(incidente.id, "AFECTA_A", "salida")
    resultado = []
    for ruta in rutas:
        envios = g.vecinos(ruta.id, "VA_EN", "entrada")
        for envio in envios:
            clientes = g.vecinos(envio.id, "PERTENECE_A", "salida")
            resultado.append({
                "envio": envio.propiedades["codigo"],
                "estado": envio.propiedades.get("estado"),
                "ruta": ruta.propiedades["codigo"],
                "cliente": _nombre(g, clientes[0].id) if clientes else None,
            })
    return sorted(resultado, key=lambda x: x["envio"])


def relevos_para(g: MotorGrafo, nombre_mensajero: str) -> list[dict]:
    """¿Quién puede relevar a un mensajero que no puede salir?

    Un relevo válido conoce al menos una de las zonas del mensajero y
    conduce un vehículo del mismo tipo.

    Cypher:
        MATCH (m:Mensajero {nombre: $n})-[:CONOCE]->(z:Zona)
              <-[:CONOCE]-(otro:Mensajero)-[:CONDUCE]->(v:Vehiculo),
              (m)-[:CONDUCE]->(vm:Vehiculo)
        WHERE otro <> m AND v.tipo = vm.tipo
        RETURN otro.nombre, count(z) AS zonas_compartidas
    """
    mensajero = g.buscar_uno("Mensajero", nombre=nombre_mensajero)
    if mensajero is None:
        return []
    mis_zonas = {z.id for z in g.vecinos(mensajero.id, "CONOCE", "salida")}
    mi_vehiculo = g.vecinos(mensajero.id, "CONDUCE", "salida")
    mi_tipo = mi_vehiculo[0].propiedades["tipo"] if mi_vehiculo else None

    candidatos = []
    for otro in g.buscar("Mensajero"):
        if otro.id == mensajero.id:
            continue
        zonas_otro = {z.id for z in g.vecinos(otro.id, "CONOCE", "salida")}
        compartidas = mis_zonas & zonas_otro
        if not compartidas:
            continue
        vehiculo = g.vecinos(otro.id, "CONDUCE", "salida")
        tipo = vehiculo[0].propiedades["tipo"] if vehiculo else None
        if tipo != mi_tipo:
            continue
        candidatos.append({
            "mensajero": otro.propiedades["nombre"],
            "zonas_compartidas": sorted(_nombre(g, z) for z in compartidas),
            "tipo_vehiculo": tipo,
        })
    return sorted(candidatos, key=lambda x: -len(x["zonas_compartidas"]))


def ruta_entre_bodegas(g: MotorGrafo, desde: str, hasta: str) -> dict | None:
    """Camino más corto entre dos bodegas y distancia total.

    Cypher:
        MATCH p = shortestPath((a:Bodega {nombre: $a})-[:CONECTA_CON*]-(b:Bodega {nombre: $b}))
        RETURN [n IN nodes(p) | n.nombre], reduce(s = 0, r IN relationships(p) | s + r.km)
    """
    a = g.buscar_uno("Bodega", nombre=desde)
    b = g.buscar_uno("Bodega", nombre=hasta)
    if a is None or b is None:
        return None
    camino = g.camino_mas_corto(a.id, b.id, tipos={"CONECTA_CON"})
    if camino is None:
        return None
    km_total = 0
    for x, y in zip(camino, camino[1:]):
        for rel in g.relaciones_desde(x, "CONECTA_CON"):
            if rel.destino == y:
                km_total += rel.propiedades.get("km", 0)
        for rel in g.relaciones_hacia(x, "CONECTA_CON"):
            if rel.origen == y:
                km_total += rel.propiedades.get("km", 0)
    return {
        "bodegas": [_nombre(g, i) for i in camino],
        "saltos": len(camino) - 1,
        "km_total": km_total,
    }


def clientes_conectados(g: MotorGrafo, nombre_cliente: str) -> list[dict]:
    """¿Qué otros clientes comparten rutas o zonas con este cliente?

    Sirve para avisar en bloque cuando algo afecta a una ruta o zona.

    Cypher:
        MATCH (c:Cliente {nombre: $n})<-[:PERTENECE_A]-(e:Envio)-[:VA_EN]->(r:Ruta)
              <-[:VA_EN]-(e2:Envio)-[:PERTENECE_A]->(otro:Cliente)
        WHERE otro <> c
        RETURN otro.nombre, collect(DISTINCT r.codigo) AS rutas_compartidas
    """
    cliente = g.buscar_uno("Cliente", nombre=nombre_cliente)
    if cliente is None:
        return []
    mis_envios = g.vecinos(cliente.id, "PERTENECE_A", "entrada")
    compartidas: dict[int, set[str]] = {}
    for envio in mis_envios:
        for ruta in g.vecinos(envio.id, "VA_EN", "salida"):
            for otro_envio in g.vecinos(ruta.id, "VA_EN", "entrada"):
                for otro in g.vecinos(otro_envio.id, "PERTENECE_A", "salida"):
                    if otro.id != cliente.id:
                        compartidas.setdefault(otro.id, set()).add(ruta.propiedades["codigo"])
    return sorted(
        (
            {"cliente": _nombre(g, cid), "rutas_compartidas": sorted(cods)}
            for cid, cods in compartidas.items()
        ),
        key=lambda x: x["cliente"],
    )


def cadena_envio(g: MotorGrafo, codigo_envio: str) -> dict | None:
    """La cadena completa de un envío: cliente, ruta, mensajero,
    vehículo, bodega de salida y zona de destino.

    Cypher:
        MATCH (e:Envio {codigo: $c})-[:PERTENECE_A]->(cl:Cliente),
              (e)-[:VA_EN]->(r:Ruta)-[:ASIGNADA_A]->(m:Mensajero)-[:CONDUCE]->(v:Vehiculo),
              (e)-[:SALE_DE]->(b:Bodega), (e)-[:CON_DESTINO_A]->(z:Zona)
        RETURN cl.nombre, r.codigo, m.nombre, v.placa, v.tipo, b.nombre, z.nombre
    """
    envio = g.buscar_uno("Envio", codigo=codigo_envio)
    if envio is None:
        return None

    def primero(tipo: str, direccion: str = "salida", desde: int | None = None):
        vecinos = g.vecinos(desde if desde is not None else envio.id, tipo, direccion)
        return vecinos[0] if vecinos else None

    cliente = primero("PERTENECE_A")
    ruta = primero("VA_EN")
    bodega = primero("SALE_DE")
    zona = primero("CON_DESTINO_A")
    mensajero = None
    vehiculo = None
    if ruta is not None:
        asignados = g.vecinos(ruta.id, "ASIGNADA_A", "salida")
        if asignados:
            mensajero = asignados[0]
            vehiculos = g.vecinos(mensajero.id, "CONDUCE", "salida")
            vehiculo = vehiculos[0] if vehiculos else None
    return {
        "envio": codigo_envio,
        "estado": envio.propiedades.get("estado"),
        "cliente": _nombre(g, cliente.id) if cliente else None,
        "ruta": ruta.propiedades["codigo"] if ruta else None,
        "mensajero": _nombre(g, mensajero.id) if mensajero else None,
        "vehiculo": (
            f"{vehiculo.propiedades['placa']} ({vehiculo.propiedades['tipo']})"
            if vehiculo else None
        ),
        "bodega": _nombre(g, bodega.id) if bodega else None,
        "zona_destino": _nombre(g, zona.id) if zona else None,
    }
