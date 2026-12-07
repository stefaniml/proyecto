"""Módulo 5 · Semana 11 — Autenticación y autorización: dos cosas distintas.

Son dos preguntas seguidas, y conviene no confundirlas:

  AUTENTICACIÓN  ¿quién eres? Se responde con la contraseña, en
                 autenticación.py. Si falla, no se entra y punto.
  AUTORIZACIÓN   ya sé quién eres, ¿puedes hacer ESTO? Se responde con la
                 matriz de acceso, que es la del Módulo 4.

Por eso este archivo no inventa una matriz nueva: importa la del Módulo 4. Los
permisos del hotel son los mismos, se miren desde el sistema de archivos
(semana 10) o desde la seguridad (semana 11). Lo que agrega el Módulo 5 es la
sesión: quién está sentado en el mostrador en este momento.

El modelo que usa el hotel es RBAC, control de acceso basado en roles: los
permisos no cuelgan de la persona sino del puesto. Si Ana pasa de practicante
a recepcionista, no hay que tocar ningún archivo: cambia su rol y hereda los
permisos del puesto. Los otros dos modelos de la teoría:

  DAC  el dueño de cada archivo decide quién entra. Es lo de Linux con chmod.
  MAC  lo decide el sistema con etiquetas de nivel, y ni el dueño puede
       saltárselo. Es lo de los sistemas militares.

Todo intento denegado queda anotado. Un control de acceso sin registro no
sirve de nada: nadie se entera de que lo intentaron.
"""
from modulo4_es_archivos.archivos import permisos
from modulo5_seguridad.autenticacion import Usuarios

MODELOS = {
    "DAC": "el dueno de cada archivo decide; es chmod en Linux",
    "MAC": "lo decide el sistema con etiquetas; ni el dueno puede saltarselo",
    "RBAC": "los permisos cuelgan del puesto, no de la persona",
}

MODELO_DEL_HOTEL = "RBAC"


class SistemaDelHotel:
    """El sistema del mostrador: sesiones, permisos y registro de intentos."""

    def __init__(self, iteraciones: int = 20_000):
        self.usuarios = Usuarios(iteraciones=iteraciones)
        self.sesiones = {}       # nombre -> rol, mientras esté dentro
        self.bitacora = []       # todo lo que se intentó, salga bien o mal

    # ------------------------------------------------- autenticación ---
    def dar_de_alta(self, nombre: str, clave: str, rol: str) -> None:
        if rol not in permisos.ROLES:
            raise ValueError(f"rol desconocido: {rol}")
        self.usuarios.registrar(nombre, clave, rol)

    def entrar(self, nombre: str, clave: str) -> dict:
        resultado = self.usuarios.entrar(nombre, clave)
        if resultado["entro"]:
            # LA SESIÓN GUARDA EL ROL, no la contraseña
            self.sesiones[nombre] = resultado["rol"]
        self._anotar(nombre, "iniciar sesión", "-", resultado["entro"],
                     resultado["motivo"])
        return resultado

    def salir(self, nombre: str) -> None:
        self.sesiones.pop(nombre, None)
        self._anotar(nombre, "cerrar sesión", "-", True, "correcto")

    # -------------------------------------------------- autorización ---
    def operar(self, nombre: str, accion: str, archivo: str) -> dict:
        """Intentar leer o escribir un archivo con la sesión abierta."""
        rol = self.sesiones.get(nombre)
        if rol is None:
            # NO AUTENTICADO: ni se mira la matriz
            return self._anotar(nombre, accion, archivo, False, "sin sesión")
        if not permisos.puede(rol, archivo, accion):
            # AUTENTICADO PERO NO AUTORIZADO: es quien dice, pero no le toca
            return self._anotar(nombre, accion, archivo, False,
                                f"el rol {rol} no puede {accion} este archivo")
        return self._anotar(nombre, accion, archivo, True, "permitido")

    def permisos_de(self, nombre: str) -> dict:
        """El llavero del que está dentro: qué puede tocar ahora mismo."""
        rol = self.sesiones.get(nombre)
        return {} if rol is None else permisos.capacidades(rol)

    def cambiar_de_puesto(self, nombre: str, rol_nuevo: str) -> None:
        """RBAC en una línea: cambia el puesto y hereda otros permisos."""
        if rol_nuevo not in permisos.ROLES:
            raise ValueError(f"rol desconocido: {rol_nuevo}")
        self.usuarios.registro[nombre]["rol"] = rol_nuevo
        if nombre in self.sesiones:
            self.sesiones[nombre] = rol_nuevo

    # ------------------------------------------------------ registro ---
    def _anotar(self, quien, accion, archivo, permitido, motivo) -> dict:
        evento = {"quien": quien, "accion": accion, "archivo": archivo,
                  "permitido": permitido, "motivo": motivo}
        self.bitacora.append(evento)
        return evento

    def denegados(self) -> list:
        """Lo que alguien intentó y no pudo. Esto es lo que se revisa."""
        return [e for e in self.bitacora if not e["permitido"]]
