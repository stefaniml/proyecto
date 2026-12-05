"""Módulo 6 · Semana 13 — RPC: Callao le pregunta a la central.

Una llamada a procedimiento remoto (RPC) se escribe igual que una llamada
normal —`central.disponibilidad("doble")`— pero por debajo viaja por la red
hasta otra máquina, se ejecuta allá y vuelve el resultado.

Esa es su gracia y también su trampa: PARECE una llamada local y no lo es.
Una llamada local no puede fallar porque la otra función esté apagada. Una
remota sí, y además de tres maneras distintas que conviene no confundir:

  ERROR DE APLICACIÓN   la central respondió, y lo que respondió es que no.
                        "No quedan suites." El sistema funciona bien.
  ERROR DE PROTOCOLO    la central respondió que esa función no existe. Hubo
                        comunicación; el error es del programa que llama.
  FALLO DE RED          la central no respondió. Y aquí está lo peor de un
                        sistema distribuido: quien llamó NO SABE si la
                        central nunca recibió el pedido, o si lo recibió, lo
                        ejecutó y se cayó la respuesta de vuelta. Reintentar
                        puede duplicar la reserva.

Usa xmlrpc de la biblioteca estándar, como la práctica dirigida de la semana
13. Las tres sedes corren en la misma máquina, en localhost: lo que se simula
es la separación entre nodos, no la distancia.
"""
import threading
import xmlrpc.client
from xmlrpc.server import SimpleXMLRPCServer

from modulo6_distribuidos.sedes import CATALOGO


class CentralDeReservas:
    """Lo que la central ofrece hacia afuera. Cada método es una RPC."""

    def __init__(self):
        self.catalogo = dict(CATALOGO)
        self.llamadas = []

    def disponibilidad(self, tipo):
        self.llamadas.append(("disponibilidad", tipo))
        if tipo not in self.catalogo:
            # ERROR DE APLICACIÓN: la central contesta, y contesta que no
            raise ValueError(f"el tipo '{tipo}' no existe en el catalogo")
        return self.catalogo[tipo]

    def reservar(self, tipo, cantidad):
        self.llamadas.append(("reservar", tipo, cantidad))
        if tipo not in self.catalogo:
            raise ValueError(f"el tipo '{tipo}' no existe en el catalogo")
        if cantidad > self.catalogo[tipo]:
            raise ValueError(f"solo quedan {self.catalogo[tipo]} de tipo {tipo}")
        self.catalogo[tipo] -= cantidad
        return {"tipo": tipo, "cantidad": cantidad, "quedan": self.catalogo[tipo]}


class ServidorCentral:
    """Levanta la central en localhost y la apaga al salir."""

    def __init__(self, puerto=0):
        self.central = CentralDeReservas()
        # PUERTO 0: que el sistema elija uno libre, para no chocar con nada
        self.servidor = SimpleXMLRPCServer(("127.0.0.1", puerto),
                                           logRequests=False, allow_none=True)
        self.servidor.register_instance(self.central)
        self.puerto = self.servidor.server_address[1]
        self.hilo = None

    @property
    def direccion(self):
        return f"http://127.0.0.1:{self.puerto}"

    def encender(self):
        self.hilo = threading.Thread(target=self.servidor.serve_forever, daemon=True)
        self.hilo.start()
        return self

    def apagar(self):
        self.servidor.shutdown()
        self.servidor.server_close()
        if self.hilo:
            self.hilo.join(timeout=2)

    def __enter__(self):
        return self.encender()

    def __exit__(self, *_):
        self.apagar()


def sede(direccion):
    """El cliente que usa una sede. Se ve igual que un objeto local."""
    return xmlrpc.client.ServerProxy(direccion, allow_none=True)


def llamar(direccion, metodo, *args):
    """Una llamada remota con sus tres finales posibles, ya clasificados."""
    try:
        resultado = getattr(sede(direccion), metodo)(*args)
        return {"ok": True, "tipo": "respuesta", "valor": resultado}
    except xmlrpc.client.Fault as fallo:
        # LA CENTRAL CONTESTÓ: o el pedido no se puede, o el metodo no existe
        existe = "method" not in fallo.faultString.lower()
        return {"ok": False,
                "tipo": "error de aplicacion" if existe else "error de protocolo",
                "valor": fallo.faultString}
    except (ConnectionError, OSError) as error:
        # LA CENTRAL NO CONTESTÓ: no se sabe si el pedido llego o no
        return {"ok": False, "tipo": "fallo de red", "valor": str(error)}


def demostrar():
    """Las cinco llamadas de la práctica, incluida la del servidor apagado."""
    servidor = ServidorCentral().encender()
    direccion = servidor.direccion
    pasos = [
        ("disponibilidad de dobles", ("disponibilidad", "doble")),
        ("reservar 3 dobles", ("reservar", "doble", 3)),
        ("reservar 9 suites", ("reservar", "suite", 9)),
        ("consultar un tipo que no existe", ("disponibilidad", "bungalow")),
        ("llamar a un metodo que no existe", ("cancelar", "doble")),
    ]
    salida = [{"paso": nombre, **llamar(direccion, *args)} for nombre, args in pasos]
    servidor.apagar()
    # LA SEXTA con la central ya apagada: nadie contesta
    salida.append({"paso": "llamar con la central apagada",
                   **llamar(direccion, "disponibilidad", "doble")})
    return salida
