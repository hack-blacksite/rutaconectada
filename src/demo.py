"""Demo de RutaConectada: contexto conectado para una operación de
mensajería y envíos.

Uso:
    python3 src/demo.py

Construye el grafo desde data/semilla.json, lo guarda en el almacén
persistente data/grafo.rl.json (inspeccionable sin ejecutar código) y
responde en pantalla las cinco preguntas de contexto del proyecto.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import consultas
from datos import construir_desde_archivo
from relate_adapter import motor_activo

RAIZ = Path(__file__).resolve().parent.parent
RUTA_SEMILLA = RAIZ / "data" / "semilla.json"
RUTA_ALMACEN = RAIZ / "data" / "grafo.rl.json"


def main() -> int:
    print("=" * 68)
    print("RutaConectada — contexto conectado para mensajería y envíos")
    print("Equipo HACK-BLACKSITE · GlobalTrackExpress · Panamá")
    print(f"Motor de grafos activo: {motor_activo()}")
    print("=" * 68)

    grafo = construir_desde_archivo(RUTA_SEMILLA)
    almacen = grafo.guardar(RUTA_ALMACEN)
    print(f"\nGrafo construido: {grafo.total_nodos()} nodos, "
          f"{grafo.total_relaciones()} relaciones.")
    print(f"Almacén persistente guardado en: {almacen}")

    print("\n--- 1. Impacto de un incidente ---")
    print("Pregunta: el Corredor Sur está cerrado, ¿a quién golpea?")
    for fila in consultas.impacto_incidente(grafo, "Cierre vial en el Corredor Sur"):
        print(f"  {fila['envio']} ({fila['estado']}) de {fila['cliente']} "
              f"viaja en la ruta {fila['ruta']} → hay que avisar a ese cliente.")

    print("\n--- 2. Relevo de un mensajero ---")
    print("Pregunta: Ana Ríos no puede salir, ¿quién la releva en furgoneta?")
    for fila in consultas.relevos_para(grafo, "Ana Ríos"):
        print(f"  {fila['mensajero']} — conduce {fila['tipo_vehiculo']} y "
              f"comparte las zonas {', '.join(fila['zonas_compartidas'])}.")

    print("\n--- 3. Ruta más corta entre bodegas ---")
    print("Pregunta: ¿cómo muevo carga de Colón a David con menos kilómetros?")
    res = consultas.ruta_entre_bodegas(grafo, "Bodega Colón", "Bodega David")
    if res:
        print(f"  {' → '.join(res['bodegas'])}: {res['km_total']} km "
              f"en {res['saltos']} tramos.")

    print("\n--- 4. Clientes conectados ---")
    print("Pregunta: ¿qué clientes comparten ruta con Farmacias del Istmo?")
    for fila in consultas.clientes_conectados(grafo, "Farmacias del Istmo"):
        print(f"  {fila['cliente']} comparte la(s) ruta(s) "
              f"{', '.join(fila['rutas_compartidas'])}.")

    print("\n--- 5. Cadena completa de un envío ---")
    print("Pregunta: ¿quién responde por el envío ENV-005, de punta a punta?")
    cadena = consultas.cadena_envio(grafo, "ENV-005")
    if cadena:
        for clave, valor in cadena.items():
            print(f"  {clave}: {valor}")

    print("\nDemo terminada. El grafo quedó guardado y se puede reabrir")
    print("desde data/grafo.rl.json sin reconstruirlo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
