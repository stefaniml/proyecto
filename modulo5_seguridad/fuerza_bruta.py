"""Módulo 5 · Semana 11 — Fuerza bruta: cuánto aguanta una contraseña.

Probar todas las combinaciones hasta dar con la clave. Lo único que decide
cuánto tarda es cuántas combinaciones hay, y eso depende de dos cosas:

  el ALFABETO   de cuántos símbolos distintos se puede elegir cada carácter
  la LONGITUD   cuántos caracteres tiene la contraseña

Las combinaciones son alfabeto elevado a la longitud. Por eso la longitud pesa
muchísimo más que la variedad: añadir un carácter MULTIPLICA el total, mientras
que ampliar el alfabeto solo cambia la base.

La velocidad de 10^9 intentos por segundo es el supuesto de la práctica
dirigida de la semana 11: un valor didáctico, no medido.
"""

VELOCIDAD = 10 ** 9        # intentos por segundo (supuesto)

ALFABETOS = {
    "minúsculas": 26,
    "letras y dígitos": 62,
    "imprimibles": 95,
}

SEGUNDOS = {"minuto": 60, "hora": 3600, "dia": 86_400, "ano": 31_536_000}


def combinaciones(alfabeto: int, longitud: int) -> int:
    """Cuántas contraseñas distintas se pueden formar."""
    # LA LONGITUD VA EN EL EXPONENTE: ahí está toda la diferencia
    return alfabeto ** longitud


def segundos_peor_caso(alfabeto: int, longitud: int,
                       velocidad: int = VELOCIDAD) -> float:
    """Tiempo si la clave es la última que se prueba."""
    return combinaciones(alfabeto, longitud) / velocidad



def _dec(x):
    """Un decimal, con coma a la española."""
    return f"{x:.1f}".replace(".", ",")


def en_palabras(segundos: float) -> str:
    """El tiempo en la unidad que se entienda."""
    if segundos < 1:
        return _dec(segundos * 1000) + " ms"
    if segundos < SEGUNDOS["minuto"]:
        return _dec(segundos) + " s"
    if segundos < SEGUNDOS["hora"]:
        return _dec(segundos / SEGUNDOS['minuto']) + " minutos"
    if segundos < SEGUNDOS["dia"]:
        return _dec(segundos / SEGUNDOS['hora']) + " horas"
    if segundos < SEGUNDOS["ano"]:
        return _dec(segundos / SEGUNDOS['dia']) + " días"
    return f"{segundos / SEGUNDOS['ano']:,.0f}".replace(',', ' ') + " años"


def tabla(casos=None) -> list:
    """La tabla de la práctica: longitud, alfabeto, combinaciones y tiempo."""
    casos = casos or [(8, "minúsculas"), (8, "letras y dígitos"),
                      (8, "imprimibles"), (12, "minúsculas"),
                      (12, "letras y dígitos")]
    filas = []
    for longitud, nombre in casos:
        alfabeto = ALFABETOS[nombre]
        s = segundos_peor_caso(alfabeto, longitud)
        filas.append({"descripcion": f"{longitud} {nombre}",
                      "alfabeto": alfabeto, "longitud": longitud,
                      "combinaciones": combinaciones(alfabeto, longitud),
                      "segundos": s, "tiempo": en_palabras(s)})
    return filas


def pesa_mas_la_longitud() -> dict:
    """Alargar contra ampliar: cuál de los dos cambios rinde más.

    Se parte de 8 minúsculas y se compara añadir 4 caracteres contra pasar a
    un alfabeto de 95 símbolos manteniendo la longitud.
    """
    base = combinaciones(26, 8)
    return {
        "base": base,
        "alargar_a_12": combinaciones(26, 12) // base,     # cuántas veces más
        "ampliar_a_95": combinaciones(95, 8) // base,
    }
