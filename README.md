# RutaConectada — Connected Context for Courier Operations

**By HACK-BLACKSITE.** Built for the **Relate by Neo4j** hackathon
(Devpost) — theme: *Context, Connected*.

## The problem

In a courier operation, the questions that matter do not live in a
table: they live in the **relationships**. When a road closes, which
shipments are trapped and which clients must be notified? If a courier
cannot go out, who can truly replace them — someone who knows their
zones **and** drives the same type of vehicle? Which clients share a
route with an affected client? Answering that with disconnected
spreadsheets means manual cross-checking, under pressure.

## What RutaConectada does

RutaConectada models the whole operation as one connected graph —
clients, shipments, routes, couriers, vehicles, warehouses, zones,
and incidents — and answers five context questions:

1. **Incident impact** — which shipments are affected by an incident,
   and which clients need to be notified.
2. **Courier replacement** — who can substitute for a courier: shares
   at least one of their zones **and** drives the same vehicle type.
3. **Shortest warehouse path** — the minimum route between warehouses
   for moving cargo between branches.
4. **Connected clients** — which clients share routes with a given
   client, for bulk notification when a route is affected.
5. **Full shipment chain** — client, route, courier, vehicle,
   warehouse, and destination zone of a shipment, end to end.

## Design idea

The project is designed around **Relate by Neo4j** and its embedded,
single-file graph model: a courier operation cannot depend on a
server being reachable, so the graph is meant to live inside the
application, in one file that can be copied, backed up, and inspected
without deploying anything. The same connected questions are expressed
as graph traversals, which is exactly what a graph model is for.

## Results and honest scope

- The demonstration network contains 36 nodes and 62 relationships,
  built from fictional data created for this project.
- 19 automated tests cover the graph model, the five context
  questions, and the data-access layer.
- The demonstration runs on fictional local data. No real operation,
  client, or shipment data is included.

## Data license

The demonstration data is fictional and was created for this project;
any resemblance to real operations is illustrative.
