"""Módulo 5 · Semana 11 — Cifrado: la caja fuerte del hotel.

El archivo de tarifas con los precios de convenio no puede viajar en claro:
si alguien lo copia del servidor o lo intercepta en el correo, lo lee entero.
Cifrarlo es volverlo ilegible para quien no tenga la clave.

Tres cosas distintas que se suelen confundir:

  CIFRAR     vuelve el contenido ilegible. Protege la CONFIDENCIALIDAD.
             Simétrico = la misma clave cifra y descifra; hay que hacérsela
             llegar al otro de alguna forma segura, y ese es su problema.
             Asimétrico = se cifra con la clave pública del destinatario y
             solo su clave privada abre; resuelve el reparto de claves, pero
             es mucho más lento. Por eso GPG hace las dos: cifra el archivo
             con una clave simétrica de un solo uso, y cifra ESA clave con la
             pública del destinatario.
  FIRMAR     no esconde nada: demuestra quién lo escribió y que nadie lo tocó.
             Protege la INTEGRIDAD y la autenticidad.
  RESUMIR    el hash: una huella del contenido. Si cambia un byte, cambia la
             huella entera. Es lo que hace detectable la manipulación.

AVISO IMPORTANTE. Lo que hay aquí es un cifrador DIDÁCTICO, escrito con la
biblioteca estándar para que se vea el mecanismo paso a paso. Es un cifrado
de flujo: se deriva una clave de la contraseña, se genera con ella un chorro
de bytes pseudoaleatorio y se hace XOR con el texto. NO sirve para proteger
datos de verdad. En la práctica de la semana 11 lo real se hace con GPG, y en
un sistema en producción se usa AES con una biblioteca criptográfica. No
reimplementar criptografía es, de hecho, una de las reglas del oficio.
"""
import hashlib
import hmac
import secrets

ITERACIONES = 100_000
TAMANO_SAL = 16


def derivar_clave(contrasena: str, sal: bytes, iteraciones: int = ITERACIONES) -> bytes:
    """De una contraseña que una persona recuerda a una clave de 32 bytes."""
    return hashlib.pbkdf2_hmac("sha256", contrasena.encode(), sal, iteraciones, 32)


def _chorro(clave: bytes, cuantos: int) -> bytes:
    """Bytes pseudoaleatorios a partir de la clave: el chorro del cifrado."""
    salida, bloque = bytearray(), 0
    while len(salida) < cuantos:
        # CADA BLOQUE ES DISTINTO porque entra el número de bloque en el hash
        salida += hashlib.sha256(clave + bloque.to_bytes(8, "big")).digest()
        bloque += 1
    return bytes(salida[:cuantos])


def cifrar(texto: str, contrasena: str) -> dict:
    """Devuelve el sobre cerrado: sal, texto cifrado y sello de integridad."""
    sal = secrets.token_bytes(TAMANO_SAL)
    clave = derivar_clave(contrasena, sal)
    datos = texto.encode()
    # XOR CONTRA EL CHORRO: byte a byte, esa es toda la operación
    cifrado = bytes(a ^ b for a, b in zip(datos, _chorro(clave, len(datos))))
    return {"sal": sal, "cifrado": cifrado, "sello": sellar(cifrado, clave)}


def descifrar(sobre: dict, contrasena: str) -> str:
    """Abre el sobre. Falla si la clave no es la correcta o si lo tocaron."""
    clave = derivar_clave(contrasena, sobre["sal"])
    if not hmac.compare_digest(sellar(sobre["cifrado"], clave), sobre["sello"]):
        # O LA CLAVE ESTÁ MAL O EL ARCHIVO FUE ALTERADO: no se puede confiar
        raise ValueError("clave incorrecta o archivo alterado")
    cifrado = sobre["cifrado"]
    # EL MISMO XOR deshace el cifrado: por eso es simétrico
    return bytes(a ^ b for a, b in zip(cifrado, _chorro(clave, len(cifrado)))).decode()


def sellar(datos: bytes, clave: bytes) -> bytes:
    """El sello de integridad: una huella que solo se puede calcular con la clave."""
    return hmac.new(clave, datos, hashlib.sha256).digest()


def resumen(texto: str) -> str:
    """La huella del contenido. Cambia un byte y cambia entera."""
    return hashlib.sha256(texto.encode()).hexdigest()


def demostrar(texto: str = "Tarifa de convenio Corporación Andina: S/ 180 la noche",
              contrasena: str = "clave-del-gerente") -> dict:
    """Las cuatro pruebas de la práctica, en orden."""
    sobre = cifrar(texto, contrasena)
    pruebas = {}

    # 1. con la clave correcta, vuelve el texto original
    pruebas["clave correcta"] = descifrar(sobre, contrasena) == texto

    # 2. con la clave equivocada, no abre
    try:
        descifrar(sobre, "clave-equivocada")
        pruebas["clave incorrecta"] = "abrio (mal)"
    except ValueError as error:
        pruebas["clave incorrecta"] = f"rechazado: {error}"

    # 3. si alguien cambia un byte del archivo cifrado, se nota
    alterado = dict(sobre)
    alterado["cifrado"] = bytes([sobre["cifrado"][0] ^ 1]) + sobre["cifrado"][1:]
    try:
        descifrar(alterado, contrasena)
        pruebas["archivo alterado"] = "abrio (mal)"
    except ValueError as error:
        pruebas["archivo alterado"] = f"detectado: {error}"

    # 4. la huella del contenido cambia entera con un solo carácter
    pruebas["huella original"] = resumen(texto)[:32]
    pruebas["huella con un cambio"] = resumen(texto.replace("180", "181"))[:32]

    return {"original": texto,
            "cifrado": sobre["cifrado"].hex()[:48] + "...",
            "pruebas": pruebas}
