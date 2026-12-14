"""Módulo 5 · Semana 11 — Autenticación: cómo guarda el hotel las contraseñas.

El sistema del hotel tiene que reconocer a quien se sienta en el mostrador.
Lo que NO puede hacer es guardar las contraseñas tal cual: si alguien se lleva
el archivo, se lleva las claves de todos.

Lo que se guarda es un HASH: una huella de la contraseña. Al entrar se vuelve
a calcular la huella y se comparan las dos. La contraseña nunca queda escrita.

Pero un hash a secas no basta:

  SHA-256 a secas   la misma contraseña da SIEMPRE la misma huella. Dos
                    recepcionistas con la clave 'hotel123' se delatan: tienen
                    la misma línea en el archivo. Y existen tablas con las
                    huellas de millones de contraseñas comunes ya calculadas.

  CON SAL           a cada usuario se le añade un puñado de bytes al azar (la
                    sal) antes de calcular la huella. La misma contraseña da
                    huellas distintas para cada uno, y las tablas no sirven.

  PBKDF2            además repite el cálculo cientos de miles de veces. Al
                    recepcionista, entrar le cuesta un parpadeo; a quien
                    quiera probar millones de claves, le cuesta carísimo.

La sal no es secreta: se guarda junto a la huella. Su trabajo no es esconder
nada, es que dos usuarios iguales no se vean iguales.
"""
import hashlib
import hmac
import secrets

ITERACIONES = 200_000      # cuántas veces se repite el cálculo en PBKDF2
TAMANO_SAL = 16            # bytes de sal por usuario
INTENTOS_MAXIMOS = 3       # fallos seguidos antes de bloquear la cuenta


def huella_simple(clave: str) -> str:
    """SHA-256 a secas. Así NO se debe guardar una contraseña."""
    # SIN SAL: la misma clave da siempre lo mismo, para todos los usuarios
    return hashlib.sha256(clave.encode()).hexdigest()


def nueva_sal() -> bytes:
    """Bytes al azar, distintos para cada usuario."""
    return secrets.token_bytes(TAMANO_SAL)


def huella(clave: str, sal: bytes, iteraciones: int = ITERACIONES) -> bytes:
    """PBKDF2: la huella que sí se guarda."""
    # CLAVE + SAL, repetido muchas veces: lento a propósito
    return hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, iteraciones)


class Usuarios:
    """El archivo de usuarios del hotel: nombre, rol, sal y huella."""

    def __init__(self, iteraciones: int = ITERACIONES):
        self.iteraciones = iteraciones
        self.registro = {}       # nombre -> {rol, sal, huella}
        self.bloqueados = {}     # nombre -> intentos fallidos seguidos

    def registrar(self, nombre: str, clave: str, rol: str) -> None:
        sal = nueva_sal()
        self.registro[nombre] = {"rol": rol, "sal": sal,
                                 "huella": huella(clave, sal, self.iteraciones)}
        self.bloqueados[nombre] = 0

    def verificar(self, nombre: str, clave: str) -> bool:
        """¿Es quien dice ser? Devuelve False también si no existe."""
        cuenta = self.registro.get(nombre)
        if cuenta is None:
            return False
        calculada = huella(clave, cuenta["sal"], self.iteraciones)
        # COMPARACIÓN EN TIEMPO CONSTANTE: no delata en qué byte falló
        return hmac.compare_digest(calculada, cuenta["huella"])

    def entrar(self, nombre: str, clave: str) -> dict:
        """Un intento de inicio de sesión, con bloqueo por fallos seguidos."""
        if self.bloqueados.get(nombre, 0) >= INTENTOS_MAXIMOS:
            return {"entro": False, "motivo": "cuenta bloqueada", "rol": None}
        if self.verificar(nombre, clave):
            self.bloqueados[nombre] = 0                  # se reinicia el contador
            return {"entro": True, "motivo": "correcto",
                    "rol": self.registro[nombre]["rol"]}
        if nombre in self.registro:
            self.bloqueados[nombre] += 1
        # MISMO MENSAJE para usuario inexistente y clave mala: no se regala
        # la información de qué nombres existen
        return {"entro": False, "motivo": "usuario o clave incorrectos", "rol": None}

    def filas(self) -> list:
        """El archivo de usuarios tal como quedaría en disco."""
        return [{"usuario": n, "rol": c["rol"],
                 "sal": c["sal"].hex()[:16] + "...",
                 "huella": c["huella"].hex()[:16] + "..."}
                for n, c in self.registro.items()]


def demostrar_sal(clave: str = "hotel123") -> dict:
    """La misma clave, con y sin sal, para ver la diferencia."""
    sal_a, sal_b = nueva_sal(), nueva_sal()
    return {
        "clave": clave,
        "sha256_1": huella_simple(clave),
        "sha256_2": huella_simple(clave),          # idéntica: ahí está el problema
        "pbkdf2_sal_a": huella(clave, sal_a, 1000).hex(),
        "pbkdf2_sal_b": huella(clave, sal_b, 1000).hex(),
    }
