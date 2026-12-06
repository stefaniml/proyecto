"""Módulo 4 · Complemento — Planificación de E/S: el montacargas del archivo.

El sótano del hotel guarda los expedientes en una torre de 200 niveles y un
montacargas los va a buscar. Mover el montacargas es lo caro: subir o bajar
un nivel cuesta tiempo, leer la caja una vez que está delante no cuesta casi
nada. Es exactamente el problema del brazo de un disco, donde el
desplazamiento del cabezal entre cilindros domina el tiempo de acceso.

La pregunta es en qué ORDEN atender los pedidos que están en la cola:

  FCFS    por orden de llegada. Es justo y nadie se queda sin atender, pero
          el montacargas cruza la torre de arriba abajo sin necesidad.
  SSTF    siempre el pedido más cercano. Recorre mucho menos, pero un pedido
          en un extremo puede esperar indefinidamente si siguen llegando
          pedidos cerca del montacargas: es inanición, el mismo problema que
          SJF tiene en la planificación de CPU.
  SCAN    barre en un sentido atendiendo todo lo que encuentra, llega al
          extremo y vuelve atendiendo en el otro sentido. Nadie espera más
          de dos barridos.
  C-SCAN  barre en un solo sentido; al llegar al extremo vuelve al principio
          SIN atender y empieza otra vez. Recorre más que SCAN, pero todos
          los niveles esperan lo mismo: es el más equitativo de los cuatro.

Este bloque NO corresponde a ninguna sesión del curso: las semanas 9 y 10
cubren sondeo/interrupciones/DMA, búfer, spooling y sistemas de archivos. La
planificación del brazo del disco es el otro gran problema de E/S y se añade
aquí para completar el módulo. Los datos son el ejemplo canónico de
Silberschatz et al. (2018): cabezal en 53 y ocho solicitudes.
"""

NIVELES = 200                  # la torre va del nivel 0 al 199
MINIMO, MAXIMO = 0, NIVELES - 1
INICIO = 53                    # dónde está el montacargas al empezar
COLA = (98, 183, 37, 122, 14, 124, 65, 67)

METODOS = ("fcfs", "sstf", "scan", "cscan")
NOMBRE = {"fcfs": "FCFS", "sstf": "SSTF", "scan": "SCAN", "cscan": "C-SCAN"}


def _recorrido(inicio, paradas):
    """Niveles que sube o baja el montacargas siguiendo esas paradas."""
    total, actual = 0, inicio
    for p in paradas:
        total += abs(p - actual)
        actual = p
    return total


def fcfs(inicio=INICIO, cola=COLA):
    """Por orden de llegada: no reordena nada."""
    return list(cola)


def sstf(inicio=INICIO, cola=COLA):
    """Siempre el pedido más cercano al montacargas."""
    pendientes, actual, orden = list(cola), inicio, []
    while pendientes:
        # EL MÁS CERCANO: igual que SJF, mira solo el paso siguiente
        proximo = min(pendientes, key=lambda p: abs(p - actual))
        pendientes.remove(proximo)
        orden.append(proximo)
        actual = proximo
    return orden


def scan(inicio=INICIO, cola=COLA, sentido="arriba"):
    """Barre hasta el extremo, da la vuelta y barre de regreso."""
    abajo = sorted(p for p in cola if p < inicio)
    arriba = sorted(p for p in cola if p >= inicio)
    if sentido == "arriba":
        # sube atendiendo, TOCA EL EXTREMO y baja atendiendo el resto
        return arriba + [MAXIMO] + abajo[::-1] if abajo else arriba
    return abajo[::-1] + [MINIMO] + arriba if arriba else abajo[::-1]


def cscan(inicio=INICIO, cola=COLA, sentido="arriba"):
    """Barre en un solo sentido; vuelve al principio sin atender a nadie."""
    abajo = sorted(p for p in cola if p < inicio)
    arriba = sorted(p for p in cola if p >= inicio)
    if sentido == "arriba":
        # sube, toca el techo, VUELVE AL SUELO en vacío y sigue subiendo
        return arriba + [MAXIMO, MINIMO] + abajo if abajo else arriba
    return abajo[::-1] + [MINIMO, MAXIMO] + arriba[::-1] if arriba else abajo[::-1]


_FUNCIONES = {"fcfs": fcfs, "sstf": sstf, "scan": scan, "cscan": cscan}


def planificar(metodo, inicio=INICIO, cola=COLA):
    """Orden de atención y niveles recorridos por uno de los cuatro métodos."""
    if metodo not in _FUNCIONES:
        raise ValueError(f"método desconocido: {metodo}")
    paradas = _FUNCIONES[metodo](inicio, cola)
    atendidos = [p for p in paradas if p in cola]
    # ESPERA DE CADA PEDIDO: cuánto recorre el montacargas hasta llegar a él
    espera = {}
    actual, acumulado = inicio, 0
    for p in paradas:
        acumulado += abs(p - actual)
        actual = p
        if p in cola and p not in espera:
            espera[p] = acumulado
    return {
        "metodo": metodo,
        "nombre": NOMBRE[metodo],
        "paradas": paradas,
        "recorrido": _recorrido(inicio, paradas),
        "espera_maxima": max(espera.values()),
        "ultimo_en_ser_atendido": max(espera, key=espera.get),
        "atendidos": len(atendidos),
    }


def tabla(inicio=INICIO, cola=COLA):
    """Los cuatro métodos sobre la misma cola, para compararlos."""
    base = planificar("fcfs", inicio, cola)["recorrido"]
    filas = []
    for metodo in METODOS:
        d = planificar(metodo, inicio, cola)
        d["ahorro"] = round(100 * (base - d["recorrido"]) / base, 1)
        filas.append(d)
    return filas


def demostrar(inicio=INICIO, cola=COLA):
    print(f"  El montacargas está en el nivel {inicio}. Pedidos en cola: "
          f"{', '.join(str(p) for p in cola)}")
    for d in tabla(inicio, cola):
        print(f"\n  {d['nombre']}: {d['recorrido']} niveles recorridos "
              f"({d['ahorro']:+.1f} % frente a FCFS)")
        print(f"    ruta: {inicio} -> " + " -> ".join(str(p) for p in d["paradas"]))
        print(f"    el pedido {d['ultimo_en_ser_atendido']} es el último: espera "
              f"{d['espera_maxima']} niveles")


if __name__ == "__main__":
    demostrar()
