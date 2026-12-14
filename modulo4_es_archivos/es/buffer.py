"""Módulo 4 · Semana 9 — Almacenamiento en búfer: la impresora de boletas.

La impresora del mostrador imprime la boleta de un huésped mientras el
recepcionista revisa los datos de la siguiente. Son dos cosas que pueden
pasar a la vez, y ahí está toda la ganancia.

  SIN BÚFER     imprime una boleta, el recepcionista la revisa, imprime la
                siguiente... Nadie hace nada mientras el otro trabaja.
  DOBLE BÚFER   mientras el recepcionista revisa una boleta, la impresora ya
                está sacando la siguiente. Se solapan.

Un búfer NO hace más rápida a la impresora: el aparato tarda lo mismo. Lo que
hace es que el mostrador no se quede parado esperándola.

Quien marca el ritmo es el más lento de los dos: ese es el cuello de botella.
Los tiempos son los de la práctica dirigida de la semana 9.
"""


def sin_buffer(bloques, lectura_ms, proceso_ms):
    """Uno tras otro: imprimir, revisar, imprimir, revisar..."""
    # NADA SE SOLAPA: se suman los dos tiempos, tantas veces como boletas
    return bloques * (lectura_ms + proceso_ms)


def doble_buffer(bloques, lectura_ms, proceso_ms):
    """Solapado: mientras se revisa una, la impresora saca la siguiente."""
    # LA PRIMERA no se puede solapar con nada y LA ÚLTIMA revisión tampoco;
    # en medio, cada paso cuesta solo lo que tarde EL MÁS LENTO de los dos.
    return lectura_ms + (bloques - 1) * max(lectura_ms, proceso_ms) + proceso_ms


def cuello_de_botella(lectura_ms, proceso_ms):
    """Quién marca el ritmo cuando los dos trabajan a la vez."""
    return "la impresora" if lectura_ms >= proceso_ms else "el mostrador"


def comparar(bloques, lectura_ms, proceso_ms):
    sin_b = sin_buffer(bloques, lectura_ms, proceso_ms)
    con_b = doble_buffer(bloques, lectura_ms, proceso_ms)
    return {
        "bloques": bloques,
        "lectura_ms": lectura_ms,
        "proceso_ms": proceso_ms,
        "sin_buffer_ms": sin_b,
        "doble_buffer_ms": con_b,
        "ahorro_ms": sin_b - con_b,
        "cuello_de_botella": cuello_de_botella(lectura_ms, proceso_ms),
    }
