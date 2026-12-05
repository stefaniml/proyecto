"""Módulo 5 · Semana 12 — Virtualización: un servidor o varios.

Esta parte del sílabo es conceptual: no hay un algoritmo que simular, hay una
decisión que justificar. El hotel tiene que montar tres servicios —la web de
reservas, la base de datos y el panel interno— y la pregunta es sobre qué.

  MÁQUINA VIRTUAL  un hipervisor reparte el hardware y cada máquina lleva su
                   propio sistema operativo completo. Aislamiento fuerte: si
                   una cae o la comprometen, las otras ni se enteran. A
                   cambio pesa, arranca en minutos y duplica kernels.
  CONTENEDOR       todos comparten el kernel del anfitrión y lo que se aísla
                   son los procesos y sus archivos. Arranca en segundos y
                   pesa poco, pero el aislamiento es más fino: una falla
                   grave del kernel los afecta a todos.

Para el hotel: contenedores para la web y el panel, que se despliegan seguido
y se pueden reiniciar sin consecuencias; máquina virtual para la base de
datos, que guarda los datos de los huéspedes y conviene tenerla separada de
verdad.

Las cifras son órdenes de magnitud típicos de la bibliografía, para comparar;
no son medidas de un equipo concreto.
"""

COMPARACION = [
    ("Que se aisla", "el hardware completo", "los procesos y sus archivos"),
    ("Sistema operativo", "uno completo por maquina", "comparten el del anfitrion"),
    ("Arranque", "minutos", "segundos"),
    ("Tamano tipico", "gigabytes", "megabytes"),
    ("Aislamiento", "fuerte: kernels separados", "mas fino: un solo kernel"),
    ("Cuantos caben", "decenas por servidor", "cientos por servidor"),
    ("Cuando conviene", "sistemas distintos o datos sensibles",
     "desplegar seguido y escalar rapido"),
]

RECOMENDACION = {
    "web de reservas": ("contenedor", "se despliega seguido y se reinicia sin drama"),
    "panel interno": ("contenedor", "poco trafico, conviene que pese poco"),
    "base de datos": ("maquina virtual", "guarda datos de huespedes: aislamiento fuerte"),
}


def tabla() -> list:
    return [{"aspecto": a, "maquina_virtual": mv, "contenedor": c}
            for a, mv, c in COMPARACION]
