# Descripción para el formulario de Devpost (borrador listo para pegar)

**Nombre del proyecto:** RutaConectada

**Frase corta:** El contexto conectado de una operación de mensajería
en un solo grafo: incidentes, relevos, rutas entre bodegas y clientes
conectados, respondidos desde las relaciones.

## Qué hace

RutaConectada modela una operación de mensajería y envíos completa
(clientes, envíos, rutas, mensajeros, vehículos, bodegas, zonas e
incidentes) como un único grafo, y responde las preguntas que una
tabla plana no puede responder sin cruzar fuentes a mano:

1. Si un incidente afecta una ruta, ¿qué envíos se golpean y a qué
   clientes hay que avisar?
2. Si un mensajero no puede salir, ¿quién lo releva — alguien que
   conozca sus zonas y conduzca el mismo tipo de vehículo?
3. ¿Cuál es el camino más corto entre dos bodegas y cuántos
   kilómetros suma?
4. ¿Qué clientes comparten ruta con un cliente dado, para avisar en
   bloque?
5. ¿Cuál es la cadena completa de un envío, de punta a punta?

## Cómo usa Relate

El proyecto está diseñado sobre Relate en modo de archivo único: el
grafo vive dentro de la aplicación, en un solo almacén inspeccionable,
sin servidor que desplegar — el caso natural de una base embebida para
una operación que no puede depender de infraestructura externa. Cada
consulta incluye su equivalente en Cypher. La capa de acceso admite el
paquete oficial `relate-db` y un motor local de igual modelación; en el
entorno de desarrollo la ejecución del paquete quedó bloqueada por una
verificación de seguridad, por lo que las pruebas incluidas corren
sobre el motor local con los mismos resultados (declarado con
transparencia en el README).

## Capacidades del producto y herramientas usadas (declaración)

- Relate by Neo4j: modelación de grafos embebida, modo archivo único,
  consultas Cypher de referencia.
- Python 3 (biblioteca estándar) para la aplicación, el motor local
  y las pruebas.
- Asistencia de IA: se usó un asistente de IA (Muse) en la
  redacción de código y documentación, bajo dirección y revisión
  del equipo.

## Estado de la entrega (checklist oficial)

- [x] Descripción del proyecto: caso de uso y qué se conecta con qué
      (este documento y el README).
- [x] Código funcional que corre de verdad, con demo por consola.
- [x] Almacén persistente inspeccionable: `data/grafo.rl.json`.
- [x] README con instalación y uso.
- [ ] **Repositorio público en GitHub** con este contenido.
- [ ] **Etiqueta (topic) `relate`** en el repositorio — obligatoria;
      recomendada también `relate-neo4j-hackathon`.
- [ ] **Video demo de 1–2 minutos** (grabación de pantalla de la demo
      corriendo basta).
- [ ] **Enviar el formulario** en relate.devpost.com antes del
      11 dic 2026, 21:00 EST.
