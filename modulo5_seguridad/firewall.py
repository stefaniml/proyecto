"""Módulo 5 · Semana 11 — Firewall: qué entra al servidor del hotel.

El servidor del hotel tiene que ofrecer tres cosas hacia afuera y nada más:
administración por SSH (22), la web de reservas (80 y 443). La base de datos
(3306) no tiene por qué verse desde internet: si se ve, cualquiera puede
intentar entrar a ella.

Un firewall es una LISTA ORDENADA de reglas. Para cada paquete se recorre la
lista de arriba abajo y GANA LA PRIMERA QUE COINCIDE; si no coincide ninguna,
decide la política por defecto. Dos consecuencias que hay que tener claras:

  EL ORDEN IMPORTA    una regla permisiva arriba puede dejar sin efecto a una
                      restrictiva de más abajo.
  LA POLÍTICA POR     con DROP por defecto se permite solo lo que está en la
  DEFECTO DECIDE      lista (lista blanca, lo recomendable); con ACCEPT por
  TODO LO DEMÁS       defecto se bloquea solo lo listado, y todo lo que no se
                      haya previsto queda abierto.

Las reglas son las de la práctica dirigida de la semana 11.
"""

REGLAS = [
    ("tcp", 22, "ACCEPT"),      # SSH: administracion
    ("tcp", 80, "ACCEPT"),      # web de reservas
    ("tcp", 443, "ACCEPT"),     # web de reservas, cifrada
    ("tcp", 3306, "DROP"),      # base de datos: no se expone
]

POLITICA_POR_DEFECTO = "DROP"

SERVICIOS = {22: "SSH", 80: "HTTP", 443: "HTTPS", 3306: "MySQL",
             23: "Telnet", 53: "DNS", 8080: "panel interno"}


def evaluar(protocolo: str, puerto: int, reglas=None, politica=None) -> dict:
    """Qué pasa con un paquete. Devuelve la decisión y por qué regla."""
    reglas = REGLAS if reglas is None else reglas
    politica = POLITICA_POR_DEFECTO if politica is None else politica
    for numero, (proto, pto, decision) in enumerate(reglas, start=1):
        if proto == protocolo and pto == puerto:
            # GANA LA PRIMERA QUE COINCIDE: no se sigue mirando
            return {"decision": decision, "regla": numero,
                    "motivo": f"regla {numero}: {proto}/{pto} -> {decision}"}
    # NINGUNA COINCIDIÓ: decide la política por defecto
    return {"decision": politica, "regla": None,
            "motivo": f"ninguna regla coincide -> politica {politica}"}


def probar(paquetes=None, reglas=None, politica=None) -> list:
    """Pasa una lista de paquetes por el firewall."""
    paquetes = paquetes or [("tcp", 22), ("tcp", 80), ("tcp", 443),
                            ("tcp", 3306), ("tcp", 23), ("udp", 53)]
    filas = []
    for protocolo, puerto in paquetes:
        r = evaluar(protocolo, puerto, reglas, politica)
        filas.append({"paquete": f"{protocolo}/{puerto}",
                      "servicio": SERVICIOS.get(puerto, "?"),
                      "decision": r["decision"], "motivo": r["motivo"]})
    return filas


def con_panel_interno(puerto: int = 8080) -> list:
    """Añadir el panel interno es añadir una regla a la lista."""
    return REGLAS + [("tcp", puerto, "ACCEPT")]


def comparar_politicas(protocolo: str = "tcp", puerto: int = 23) -> dict:
    """El mismo paquete no listado, con cada política por defecto."""
    return {politica: evaluar(protocolo, puerto, politica=politica)["decision"]
            for politica in ("DROP", "ACCEPT")}
