"""Módulo 6 · Semana 13 — Las tres sedes de Hotel Las Estrellas.

Hasta aquí el simulador era un solo hotel en una sola máquina. Ahora la
cadena tiene tres sedes y cada una tiene su propio servidor:

  Miraflores   la central. Guarda el catálogo y responde a las otras.
  Callao       sede, consulta a la central.
  Surco        sede, consulta a la central.

Lo que cambia respecto de todo lo anterior: entre dos partes de un mismo
programa no se pierde nada, pero entre dos sedes hay una red en medio, y la
red se cae, se demora y pierde mensajes. Un sistema distribuido es el que
tiene que seguir funcionando a pesar de eso.
"""

SEDES = ("Miraflores", "Callao", "Surco")
CENTRAL = "Miraflores"

# El catálogo que la central guarda: habitaciones libres por tipo.
CATALOGO = {"simple": 12, "doble": 8, "suite": 3}

# Lo que vendió cada sede hoy: una lista de (tipo de habitación, noches).
VENTAS = {
    "Miraflores": [("simple", 2), ("doble", 3), ("simple", 1), ("suite", 2)],
    "Callao": [("simple", 4), ("simple", 2), ("doble", 1)],
    "Surco": [("doble", 2), ("suite", 1), ("simple", 3), ("doble", 2)],
}
