# RutaConectada — contexto conectado para mensajería y envíos

**Equipo HACK-BLACKSITE · GlobalTrackExpress · Panamá**
Proyecto para el hackathon **Relate by Neo4j** (Devpost) — tema: *Context, Connected*.

## El problema

En una empresa de mensajería, las preguntas que importan no viven en
una tabla: viven en las **relaciones**. Cuando cierra una vía, ¿qué
envíos se quedan atrapados y a qué clientes hay que avisar? Si un
mensajero no puede salir, ¿quién lo releva de verdad — alguien que
conozca sus zonas **y** conduzca el mismo tipo de vehículo? ¿Qué
clientes comparten ruta con un cliente afectado? Responder eso con
tablas sueltas exige cruzar hojas de cálculo a mano, bajo presión.

## Qué hace RutaConectada

Modela la operación completa como **un solo grafo** y responde cinco
preguntas de contexto en milisegundos:

1. **Impacto de un incidente** — dado un incidente (cierre vial,
   lluvia), lista los envíos afectados y los clientes a los que hay
   que avisar.
2. **Relevo de un mensajero** — encuentra quién puede sustituir a un
   mensajero: comparte al menos una de sus zonas **y** conduce un
   vehículo del mismo tipo.
3. **Ruta más corta entre bodegas** — camino mínimo entre bodegas con
   la distancia total, para mover carga entre sucursales.
4. **Clientes conectados** — qué clientes comparten rutas con un
   cliente dado, para avisar en bloque cuando algo afecta a una ruta.
5. **Cadena completa de un envío** — cliente, ruta, mensajero,
   vehículo, bodega y zona de destino de un envío, de punta a punta.

## Qué se conecta con qué

```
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
```

La red de demostración trae 36 nodos y 62 relaciones: 5 clientes,
7 envíos, 4 rutas, 4 mensajeros, 4 vehículos, 4 bodegas, 6 zonas y
2 incidentes (datos ficticios, en `data/semilla.json`).

## Cómo usa Relate, y por qué

**Respuesta directa a la pregunta del hackathon:** el proyecto está
diseñado para correr sobre **Relate**, la base de grafos embebida de
Neo4j, en **modo de archivo único** (single file). ¿Por qué ese modo?
Porque la operación de una mensajería no puede depender de un
servidor: el grafo tiene que vivir **dentro** de la aplicación, en un
solo archivo que se copia, se respalda y se inspecciona sin desplegar
nada — exactamente el caso de uso de una base embebida. Cada consulta
de `src/consultas.py` lleva escrito su equivalente en **Cypher**, que
es el lenguaje con el que se expresa el mismo recorrido sobre Relate.

La aplicación habla con el grafo a través de una capa de acceso
(`src/relate_adapter.py`) con dos motores intercambiables:

- **Relate real** — paquete oficial `relate-db`
  (`pip install relate-db`, `import relate`), que abre el almacén
  `.rl` en modo archivo único y ejecuta Cypher.
- **Motor local** — la misma modelación de grafos (nodos con
  etiquetas y propiedades, relaciones con tipo y propiedades,
  recorridos y camino más corto) en Python puro, con persistencia en
  un único archivo JSON inspeccionable.

**Nota de transparencia:** en la máquina donde se desarrolló este
proyecto, el paquete `relate-db` 1.6.0 se descargó de PyPI pero su
ejecución quedó bloqueada por una verificación de seguridad del
entorno, así que la batería de pruebas incluida corre sobre el motor
local. La ruta de Relate queda escrita y documentada en el adaptador,
y se activa automáticamente donde el paquete puede ejecutarse
(`motor_activo()` reporta cuál motor está en uso; la demo lo imprime
al arrancar). Nada de la lógica de negocio depende del motor: las
cinco consultas dan los mismos resultados en ambos.

## Cómo correrlo

Requisitos: Python 3.10 o superior. Sin dependencias obligatorias.

```bash
# Demo completa (construye el grafo, lo guarda y responde las 5 preguntas)
python3 src/demo.py

# Pruebas
python3 -m unittest discover -s tests -v
```

La demo guarda el grafo en **`data/grafo.rl.json`**: ese es el
almacén persistente del proyecto. Se puede abrir con cualquier editor
de texto y recorrer nodos y relaciones sin ejecutar código, y la
aplicación lo reabre con `relate_adapter.abrir_grafo(...)`.

## Estructura

```
src/motor_grafo.py     Motor de grafos embebido (Python puro)
src/relate_adapter.py  Capa de acceso: Relate real o motor local
src/datos.py           Construcción del grafo desde la semilla
src/consultas.py       Las cinco consultas de contexto (con su Cypher)
src/demo.py            Demo por consola
data/semilla.json      Datos de demostración (ficticios)
data/grafo.rl.json     Almacén persistente generado por la demo
tests/                 19 pruebas (motor, consultas, adaptador)
evidencia/             Salida real de la corrida de pruebas y demo
```

## Tecnologías y herramientas

- **Relate by Neo4j** (diseño y capa de acceso; paquete `relate-db`).
- **Python 3** estándar, sin dependencias obligatorias.
- **Cypher** como lenguaje de referencia de cada consulta.
- Datos de demostración ficticios, creados para este proyecto.

## Licencia de los datos

Los datos de `data/semilla.json` son ficticios y fueron creados por el
equipo para esta demostración; cualquier parecido con operaciones
reales es ilustrativo.

## Integración continua y seguridad

- `.github/workflows/ci.yml` ejecuta las pruebas unitarias en cada push y pull request hacia `main`.
- `.gitignore` excluye `.env`, claves y credenciales: este repositorio no contiene secretos y no deben versionarse.
