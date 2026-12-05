"""Módulo 6 · Semana 13 — Latidos: cómo saber que una sede se cayó.

En una sola máquina, si un proceso muere, el sistema operativo lo sabe. Entre
sedes no: la central no tiene forma de distinguir estas dos situaciones.

  Callao se apagó.
  Callao está bien, pero la red entre los dos está lenta o cortada.

Desde la central se ven idénticas: no llega nada. Por eso **la caída no se
detecta, se SUPONE**: cada sede manda un latido cada pocos segundos, y si
pasa demasiado tiempo sin uno, la central la da por caída.

Elegir ese «demasiado tiempo» —el timeout— es la decisión del módulo:

  TIMEOUT CORTO  detecta rápido la caída de verdad, pero ante un retraso de
                 red declara caída a una sede que estaba viva. Es una FALSA
                 ALARMA, y cuesta cara: se desvían reservas de una sede que
                 funcionaba.
  TIMEOUT LARGO  casi nunca se equivoca, pero tarda en darse cuenta, y
                 mientras tanto manda huéspedes a una sede apagada.

No hay un valor correcto: hay un intercambio entre equivocarse rápido y
enterarse tarde. Esto no se simula con el reloj real: se calcula sobre una
lista de instantes, para que dé siempre el mismo resultado.
"""

INTERVALO = 2        # cada cuántos segundos late una sede sana
FIN = 40             # hasta cuándo observa la central

# Escenario fijo. Callao se apaga de verdad; Surco solo tiene un bache de red.
LLEGADAS = {
    "Callao": list(range(0, 21, INTERVALO)),                       # calla en t=20
    "Surco": list(range(0, 11, INTERVALO)) + list(range(15, FIN + 1, INTERVALO)),
    "Miraflores": list(range(0, FIN + 1, INTERVALO)),              # nunca falla
}


def declarar_caida(llegadas, timeout, fin=FIN):
    """Primer instante en que la central da por caída a una sede.

    Devuelve None si nunca la declara caída.
    """
    anterior = 0
    for latido in llegadas:
        # SI EL SILENCIO SUPERA EL TIMEOUT, se la da por caída en ese momento
        if latido - anterior > timeout:
            return anterior + timeout
        anterior = latido
    # Y también cuenta el silencio desde el último latido hasta el final
    if fin - anterior > timeout:
        return anterior + timeout
    return None


def falsa_alarma(sede, timeout, llegadas=None, fin=FIN):
    """¿Se declaró caída una sede que después siguió latiendo?"""
    llegadas = (LLEGADAS if llegadas is None else llegadas)[sede]
    momento = declarar_caida(llegadas, timeout, fin)
    if momento is None:
        return None
    # SIGUIÓ LATIENDO DESPUÉS: entonces estaba viva y nos equivocamos
    return momento if any(l > momento for l in llegadas) else None


def tabla(timeouts=(4, 6, 8)) -> list:
    """La tabla de la práctica: qué pasa con cada timeout."""
    filas = []
    for timeout in timeouts:
        caida = declarar_caida(LLEGADAS["Callao"], timeout)
        alarma = falsa_alarma("Surco", timeout)
        filas.append({
            "timeout": timeout,
            "callao_caido_en": caida,
            "surco_falsa_alarma": alarma,
            "veredicto": ("falsa alarma en Surco" if alarma is not None
                          else "sin falsas alarmas"),
        })
    return filas
