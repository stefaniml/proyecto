"""Módulo 6 · Semana 13 — MapReduce: el cierre de caja de las tres sedes.

A fin de día la cadena quiere saber cuántas noches se vendieron de cada tipo
de habitación, sumando las tres sedes. Lo obvio sería mandar todas las ventas
a la central y que ella sume. MapReduce hace lo contrario, y por una razón
práctica: **mover los datos cuesta más que mover el cálculo**.

  MAP        cada sede procesa SUS PROPIAS ventas, donde están, sin mandarlas
             a ninguna parte. Produce pares (tipo de habitacion, noches).
  SHUFFLE    los pares se agrupan por tipo: todos los "doble" juntos.
  REDUCE     se suman los de cada grupo y sale el total de la cadena.

Lo que viaja por la red son los pares ya resumidos, no las ventas en bruto.
Con tres sedes da igual; con trescientas es la diferencia entre que funcione
y que no.

Y se nota una propiedad del modelo: cada sede hace su map sin saber de las
otras, así que el orden en que terminen no cambia el resultado. Por eso se
puede repartir entre máquinas y por eso, si una se cae, basta con repetir su
parte.
"""
from collections import defaultdict

from modulo6_distribuidos.sedes import VENTAS


def mapear(ventas_de_la_sede) -> list:
    """Lo que hace UNA sede con sus propias ventas."""
    # CADA VENTA SE CONVIERTE EN UN PAR (clave, valor). Nada sale de la sede.
    return [(tipo, noches) for tipo, noches in ventas_de_la_sede]


def agrupar(pares) -> dict:
    """Shuffle: juntar los pares que comparten clave."""
    grupos = defaultdict(list)
    for clave, valor in pares:
        grupos[clave].append(valor)
    return dict(grupos)


def reducir(grupos) -> dict:
    """Reduce: una sola cifra por clave."""
    return {clave: sum(valores) for clave, valores in grupos.items()}


def ejecutar(ventas=None) -> dict:
    """El trabajo completo, paso a paso, para poder mostrarlo."""
    ventas = VENTAS if ventas is None else ventas

    # 1. MAP, en cada sede por separado
    por_sede = {sede: mapear(v) for sede, v in ventas.items()}

    # 2. SHUFFLE, ya con los pares reunidos
    todos = [par for pares in por_sede.values() for par in pares]
    grupos = agrupar(todos)

    # 3. REDUCE
    totales = reducir(grupos)

    return {
        "pares_por_sede": {s: len(p) for s, p in por_sede.items()},
        "noches_por_sede": {s: sum(n for _, n in p) for s, p in por_sede.items()},
        "grupos": {k: sorted(v) for k, v in grupos.items()},
        "totales": totales,
        "total_cadena": sum(totales.values()),
    }
