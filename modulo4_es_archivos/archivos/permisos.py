"""Módulo 4 · Semana 10 — Permisos: quién puede tocar qué en el hotel.

En el hotel hay tres roles y tres archivos con información distinta:

  tarifas.csv   los precios. El gerente los fija; recepción solo los consulta.
  reservas.csv  las reservas del día. Recepción las crea y las modifica.
  caja.log      el registro de caja. Nadie lo edita: solo se lee, y solo el
                gerente, porque es la evidencia contable.

La MATRIZ DE ACCESO dice, para cada rol y cada archivo, qué puede hacer. De
ella salen las dos vistas de la teoría de la semana 10:

  ACL           se lee por COLUMNA: quiénes pueden tocar ESTE archivo.
                Es lo que guarda el sistema de archivos junto al archivo.
  CAPACIDADES   se lee por FILA: qué archivos puede tocar ESTE rol.
                Es lo que lleva el usuario consigo, como un llavero.

En Linux no se guarda la matriz entera: se guardan tres ternas rwx —dueño,
grupo y los demás— que es el modo octal. El dueño es el gerente, el grupo es
recepción, y 'los demás' son los practicantes.

Principio de mínimo privilegio: a cada rol se le da lo justo para su trabajo
y nada más.
"""

ROLES = ("gerente", "recepcionista", "practicante")
ACCIONES = ("leer", "escribir")

# La matriz de acceso. '' significa que ese rol no puede ni abrirlo.
MATRIZ = {
    "tarifas.csv": {"gerente": "rw", "recepcionista": "r", "practicante": ""},
    "reservas.csv": {"gerente": "rw", "recepcionista": "rw", "practicante": ""},
    "caja.log": {"gerente": "r", "recepcionista": "", "practicante": ""},
}

PARA_QUE = {
    "tarifas.csv": "los precios: el gerente los fija, recepción los consulta",
    "reservas.csv": "las reservas del día: recepción las crea y las modifica",
    "caja.log": "el registro de caja: evidencia contable, nadie lo edita",
}

_BIT = {"r": 4, "w": 2, "x": 1}


def puede(rol: str, archivo: str, accion: str) -> bool:
    """¿Este rol puede hacer esto con este archivo?"""
    if archivo not in MATRIZ:
        raise KeyError(f"no existe el archivo {archivo}")
    if rol not in ROLES:
        raise KeyError(f"no existe el rol {rol}")
    letra = {"leer": "r", "escribir": "w"}[accion]
    # EL PERMISO ES LO QUE DICE LA MATRIZ, no lo que el usuario quiera hacer
    return letra in MATRIZ[archivo][rol]


def acl(archivo: str) -> dict:
    """Vista por COLUMNA: quiénes pueden tocar este archivo."""
    return {rol: permisos or "-" for rol, permisos in MATRIZ[archivo].items()}


def capacidades(rol: str) -> dict:
    """Vista por FILA: qué puede tocar este rol. Su llavero."""
    return {archivo: permisos[rol] or "-" for archivo, permisos in MATRIZ.items()}


def modo_octal(archivo: str) -> int:
    """La matriz traducida a los tres dígitos de chmod.

    dueño = gerente, grupo = recepción, otros = practicantes.
    """
    fila = MATRIZ[archivo]
    digitos = [sum(_BIT[c] for c in fila[rol]) for rol in ROLES]
    # SE PIERDE INFORMACIÓN: Linux solo guarda tres ternas, no la matriz entera
    return digitos[0] * 100 + digitos[1] * 10 + digitos[2]


def tabla() -> list:
    """La matriz completa, lista para imprimir o para el informe."""
    filas = []
    for archivo in MATRIZ:
        fila = {"archivo": archivo, "modo": modo_octal(archivo)}
        for rol in ROLES:
            fila[rol] = "/".join("SI" if puede(rol, archivo, a) else "NO"
                                 for a in ACCIONES)
        filas.append(fila)
    return filas
