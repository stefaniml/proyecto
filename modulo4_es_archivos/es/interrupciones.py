"""Módulo 4 · Semana 9 — Interrupciones contra votación: el aviso del banco.

El recepcionista pasa la tarjeta por el verificador y el banco tarda en
responder. Mientras tanto hay cola en el mostrador. La pregunta es qué hace
él durante esa espera, y hay dos respuestas:

  VOTACIÓN       se queda mirando la pantalla del aparato y la consulta una
                 y otra vez. No pierde ni un aviso, pero tampoco atiende a
                 nadie: la espera es activa y el mostrador queda parado.
  INTERRUPCIONES el aparato pita cuando termina. El recepcionista sigue
                 registrando huéspedes y solo levanta la vista cuando suena.

Aquí las interrupciones son de verdad, no un modelo: una señal es la
interrupción por software que el sistema operativo entrega a un proceso.
SIGALRM llega desde el temporizador del núcleo, interrumpe lo que el
programa esté haciendo, ejecuta el manejador (la rutina de servicio) y
devuelve el control donde estaba. Por eso el trabajo útil no se detiene.

Las señales existen en Linux y macOS, pero NO en Windows; la parte de
votación, en cambio, corre en cualquier sistema. El menú oculta lo que no
esté disponible, igual que con la demostración en C.

Los tiempos son los de la práctica dirigida de la semana 9.
"""
import signal
import time

HAY_SENALES = hasattr(signal, "SIGALRM") and hasattr(signal, "setitimer")

PERIODO = 0.5          # cada cuánto avisa el banco, en segundos
DURACION = 3.0         # cuánto dura la jornada medida, en segundos
POR_HUESPED = 0.001    # lo que cuesta registrar a un huésped
MARGEN = 0.05          # para no cortar la jornada justo antes del último aviso


def avisos_esperados(periodo=PERIODO, duracion=DURACION):
    """Cuántos avisos caben en la jornada. Se predice antes de ejecutar."""
    return int(duracion / periodo)


def _registrar_huesped():
    """Una unidad de trabajo útil del mostrador."""
    time.sleep(POR_HUESPED)


def con_interrupciones(periodo=PERIODO, duracion=DURACION):
    """El aparato avisa; el recepcionista trabaja entre aviso y aviso."""
    if not HAY_SENALES:
        raise RuntimeError("SIGALRM no existe en este sistema operativo")

    avisos = []
    inicio = time.perf_counter()

    def rutina_de_servicio(numero, marco):
        # ESTO ES LA ISR: se ejecuta interrumpiendo al mostrador y vuelve
        avisos.append(round(time.perf_counter() - inicio, 2))

    anterior = signal.signal(signal.SIGALRM, rutina_de_servicio)
    signal.setitimer(signal.ITIMER_REAL, periodo, periodo)
    try:
        huespedes = 0
        while time.perf_counter() - inicio < duracion + MARGEN:
            _registrar_huesped()          # el mostrador NO se detiene
            huespedes += 1
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, anterior)

    return {"metodo": "interrupciones", "avisos": avisos,
            "n_avisos": len(avisos), "consultas": 0,
            "huespedes_atendidos": huespedes,
            "segundos": round(time.perf_counter() - inicio, 2)}


def con_votacion(periodo=PERIODO, duracion=DURACION):
    """El recepcionista mira la pantalla sin parar: espera activa."""
    avisos, consultas, huespedes = [], 0, 0
    inicio = time.perf_counter()
    proximo = periodo
    while True:
        ahora = time.perf_counter() - inicio
        consultas += 1                    # CADA VUELTA ES UNA CONSULTA
        if ahora >= duracion + MARGEN:
            break
        if ahora >= proximo:
            avisos.append(round(ahora, 2))
            proximo += periodo
        # no se registra a nadie: el mostrador está ocupado vigilando

    return {"metodo": "votacion", "avisos": avisos,
            "n_avisos": len(avisos), "consultas": consultas,
            "huespedes_atendidos": huespedes,
            "segundos": round(time.perf_counter() - inicio, 2)}


def comparar(periodo=PERIODO, duracion=DURACION):
    """Las dos maneras de esperar al mismo aparato, lado a lado."""
    filas = [con_votacion(periodo, duracion)]
    if HAY_SENALES:
        filas.append(con_interrupciones(periodo, duracion))
    return filas


def demostrar(periodo=PERIODO, duracion=DURACION):
    print(f"  El banco avisa cada {periodo} s durante {duracion} s: "
          f"se esperan {avisos_esperados(periodo, duracion)} avisos.")
    if not HAY_SENALES:
        print("  (Este sistema no tiene SIGALRM: solo se muestra la votación.)")
    print(f"\n  {'Método':<16}{'Avisos':>8}{'Consultas':>14}{'Huéspedes':>12}")
    for d in comparar(periodo, duracion):
        consultas = f"{d['consultas']:,}".replace(",", " ")
        print(f"  {d['metodo']:<16}{d['n_avisos']:>8}{consultas:>14}"
              f"{d['huespedes_atendidos']:>12}")
    print("\n  Con votación el mostrador se pasa la espera preguntando y no")
    print("  atiende a nadie. Con interrupciones el aparato avisa y, mientras,")
    print("  el recepcionista sigue registrando huéspedes.")


if __name__ == "__main__":
    demostrar()
