"""Módulo 6 · Semana 13 — Réplicas y quórum: el precio en cinco servidores.

La tarifa de la suite está copiada en N = 5 servidores de la cadena, para que
si uno se cae el precio siga disponible. Pero copiar trae un problema nuevo:
que las copias no digan lo mismo.

Cuando el gerente cambia el precio, el cambio llega a W servidores. Cuando
una sede lo consulta, pregunta a R servidores y se queda con el dato más
reciente. La regla que lo decide todo:

    R + W > N   ->   la lectura SIEMPRE ve el último precio

El porqué es de conjuntos, no de redes: si los W que recibieron el cambio y
los R que se consultan suman más que el total, es imposible que no se pisen
en al menos uno. Y ese uno trae el dato nuevo.

El intercambio:
  W ALTO   escritura segura pero lenta, y aguanta menos caídas al escribir.
  R ALTO   lectura segura pero lenta.
  AMBOS BAJOS  todo rapidísimo, y de vez en cuando alguien ve el precio viejo.

Cuántas caídas se toleran: para escribir hacen falta W servidores vivos, así
que se aguantan N - W caídas; para leer, N - R.
"""
from itertools import combinations

N = 5
NODOS = tuple("ABCDE")


def hay_lectura_vieja(w: int, r: int, nodos=NODOS) -> int:
    """Combinaciones de escritura y lectura que NO se pisan en ningun nodo."""
    viejas = 0
    for escritos in combinations(nodos, w):
        for leidos in combinations(nodos, r):
            # SI NO COMPARTEN NINGÚN NODO, el lector no ve el cambio
            if not set(escritos) & set(leidos):
                viejas += 1
    return viejas


def total_combinaciones(w: int, r: int, n: int = N) -> int:
    from math import comb
    return comb(n, w) * comb(n, r)


def evaluar(w: int, r: int, n: int = N) -> dict:
    """Una configuración W/R: si garantiza el dato nuevo y qué aguanta."""
    viejas = hay_lectura_vieja(w, r, NODOS[:n])
    total = total_combinaciones(w, r, n)
    return {
        "W": w, "R": r,
        "regla": r + w > n,                       # la condición del quórum
        "lecturas_viejas": viejas,
        "total": total,
        "porcentaje_viejas": 100.0 * viejas / total,
        "tolera_caidas_escritura": n - w,
        "tolera_caidas_lectura": n - r,
    }


def tabla(casos=((1, 1), (2, 2), (3, 3), (4, 2), (3, 2))) -> list:
    """La tabla de la práctica, con todas las configuraciones."""
    return [evaluar(w, r) for w, r in casos]


def recomendacion() -> dict:
    """Para el hotel: el precio tiene que ser igual en todas las sedes."""
    return {
        "eleccion": "W=3, R=3",
        "por_que": ("3 + 3 > 5, así que una sede nunca ve el precio viejo, y "
                    "aguanta 2 servidores caidos tanto al escribir como al leer"),
    }
