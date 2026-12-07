"""Pruebas del Módulo 5 · Seguridad (semanas 11 y 12).

Para qué sirven: la práctica dirigida de la semana 11 pide comprobar cosas
concretas —que el SHA-256 de una clave sale igual las dos veces y con sal no;
que descifrar con la clave equivocada falla; que tcp/3306 se bloquea y tcp/23
cae en la política por defecto— y la tabla de fuerza bruta con 10^9 intentos
por segundo. Esos valores están escritos aquí como esperados.

  1. Sin sal dos usuarios con la misma clave se delatan; con sal, no.
  2. Tres fallos seguidos bloquean la cuenta.
  3. Autenticar y autorizar son dos cosas: se puede entrar y aun así no poder.
  4. La clave equivocada y el archivo alterado se detectan los dos.
  5. El firewall aplica la primera regla que coincide, y si no, la política.
  6. En fuerza bruta la longitud pesa más que la variedad del alfabeto.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from modulo5_seguridad import autenticacion, cifrado, firewall, fuerza_bruta
from modulo5_seguridad.acceso import SistemaDelHotel

RAPIDO = 1000          # iteraciones de PBKDF2 para que las pruebas no tarden
CLAVE_ANA = "Clave-Ana-2026"


@pytest.fixture
def sistema():
    s = SistemaDelHotel(iteraciones=RAPIDO)
    s.dar_de_alta("ana", CLAVE_ANA, "recepcionista")
    s.dar_de_alta("don celso", "Clave-Celso-2026", "gerente")
    return s


# ======================================================== 1. hash y sal
def test_sin_sal_la_misma_clave_da_siempre_la_misma_huella():
    # Ese es justamente el problema: dos usuarios iguales se delatan
    assert autenticacion.huella_simple("hotel123") == autenticacion.huella_simple("hotel123")


def test_con_sal_la_misma_clave_da_huellas_distintas():
    usuarios = autenticacion.Usuarios(iteraciones=RAPIDO)
    usuarios.registrar("ana", "hotel123", "recepcionista")
    usuarios.registrar("luis", "hotel123", "practicante")
    assert usuarios.registro["ana"]["sal"] != usuarios.registro["luis"]["sal"]
    assert usuarios.registro["ana"]["huella"] != usuarios.registro["luis"]["huella"]


def test_la_contrasena_no_queda_guardada_en_ninguna_parte():
    usuarios = autenticacion.Usuarios(iteraciones=RAPIDO)
    usuarios.registrar("ana", "hotel123", "recepcionista")
    guardado = repr(usuarios.registro["ana"])
    assert "hotel123" not in guardado


def test_la_sal_no_impide_reconocer_al_usuario():
    usuarios = autenticacion.Usuarios(iteraciones=RAPIDO)
    usuarios.registrar("ana", "hotel123", "recepcionista")
    assert usuarios.verificar("ana", "hotel123")
    assert not usuarios.verificar("ana", "hotel124")


# ================================================== 2. intentos fallidos
def test_tres_fallos_seguidos_bloquean_la_cuenta(sistema):
    for _ in range(autenticacion.INTENTOS_MAXIMOS):
        assert not sistema.entrar("ana", "mala")["entro"]
    # Ahora ni con la clave buena entra
    assert sistema.entrar("ana", CLAVE_ANA)["motivo"] == "cuenta bloqueada"


def test_un_acierto_reinicia_el_contador(sistema):
    sistema.entrar("ana", "mala")
    sistema.entrar("ana", CLAVE_ANA)
    sistema.salir("ana")
    assert sistema.usuarios.bloqueados["ana"] == 0


def test_no_se_delata_que_usuarios_existen(sistema):
    # El mismo mensaje para un usuario que no existe y para una clave mala
    assert (sistema.entrar("fantasma", "x")["motivo"]
            == sistema.entrar("ana", "x")["motivo"])


# ============================================ 3. autenticar vs. autorizar
def test_sin_sesion_no_se_mira_siquiera_la_matriz(sistema):
    assert sistema.operar("ana", "leer", "tarifas.csv")["motivo"] == "sin sesión"


def test_entrar_no_es_lo_mismo_que_poder(sistema):
    sistema.entrar("ana", CLAVE_ANA)
    # Es quien dice ser, y aun así no puede tocar las tarifas
    assert sistema.operar("ana", "leer", "tarifas.csv")["permitido"]
    assert not sistema.operar("ana", "escribir", "tarifas.csv")["permitido"]


def test_el_gerente_es_el_unico_que_lee_la_caja(sistema):
    sistema.entrar("don celso", "Clave-Celso-2026")
    sistema.entrar("ana", CLAVE_ANA)
    assert sistema.operar("don celso", "leer", "caja.log")["permitido"]
    assert not sistema.operar("ana", "leer", "caja.log")["permitido"]


def test_rbac_cambiar_de_puesto_cambia_los_permisos(sistema):
    sistema.entrar("ana", CLAVE_ANA)
    assert not sistema.operar("ana", "escribir", "tarifas.csv")["permitido"]
    sistema.cambiar_de_puesto("ana", "gerente")        # la ascienden
    assert sistema.operar("ana", "escribir", "tarifas.csv")["permitido"]


def test_todo_intento_denegado_queda_anotado(sistema):
    sistema.entrar("ana", CLAVE_ANA)
    sistema.operar("ana", "escribir", "tarifas.csv")
    sistema.operar("ana", "leer", "caja.log")
    assert len(sistema.denegados()) == 2


# ============================================================ 4. cifrado
def test_lo_cifrado_se_descifra_con_la_misma_clave():
    texto = "Tarifa de convenio: S/ 180"
    sobre = cifrado.cifrar(texto, "clave-del-gerente")
    assert cifrado.descifrar(sobre, "clave-del-gerente") == texto


def test_el_cifrado_no_deja_ver_el_texto():
    texto = "Tarifa de convenio: S/ 180"
    sobre = cifrado.cifrar(texto, "clave-del-gerente")
    assert texto.encode() not in sobre["cifrado"]


def test_con_la_clave_equivocada_no_abre():
    sobre = cifrado.cifrar("secreto", "clave-buena")
    with pytest.raises(ValueError):
        cifrado.descifrar(sobre, "clave-mala")


def test_si_alguien_toca_el_archivo_se_nota():
    sobre = cifrado.cifrar("Tarifa: S/ 180", "clave-del-gerente")
    sobre["cifrado"] = bytes([sobre["cifrado"][0] ^ 1]) + sobre["cifrado"][1:]
    with pytest.raises(ValueError):
        cifrado.descifrar(sobre, "clave-del-gerente")


def test_la_misma_clave_cifra_distinto_cada_vez():
    # La sal es nueva en cada sobre: dos cifrados del mismo texto no se parecen
    a = cifrado.cifrar("mismo texto", "misma clave")
    b = cifrado.cifrar("mismo texto", "misma clave")
    assert a["cifrado"] != b["cifrado"]


def test_cambiar_un_caracter_cambia_la_huella_entera():
    a = cifrado.resumen("S/ 180 la noche")
    b = cifrado.resumen("S/ 181 la noche")
    iguales = sum(1 for x, y in zip(a, b) if x == y)
    assert a != b and iguales < len(a) // 2


# =========================================================== 5. firewall
@pytest.mark.parametrize("puerto,esperado", [
    (22, "ACCEPT"),      # SSH, regla explicita
    (80, "ACCEPT"),      # web
    (443, "ACCEPT"),     # web cifrada
    (3306, "DROP"),      # base de datos, bloqueada a proposito
    (23, "DROP"),        # Telnet: no esta en la lista -> politica por defecto
])
def test_el_firewall_decide_lo_esperado(puerto, esperado):
    assert firewall.evaluar("tcp", puerto)["decision"] == esperado


def test_lo_que_no_esta_en_la_lista_cae_en_la_politica():
    assert firewall.evaluar("udp", 53)["regla"] is None
    assert firewall.comparar_politicas("tcp", 23) == {"DROP": "DROP", "ACCEPT": "ACCEPT"}


def test_el_orden_de_las_reglas_cambia_el_resultado():
    permisiva = [("tcp", 3306, "ACCEPT")] + firewall.REGLAS
    # La misma regla DROP de 3306 sigue ahi abajo, pero ya no se llega a ella
    assert firewall.evaluar("tcp", 3306, permisiva)["decision"] == "ACCEPT"
    assert firewall.evaluar("tcp", 3306)["decision"] == "DROP"


def test_abrir_el_panel_interno_es_anadir_una_regla():
    assert firewall.evaluar("tcp", 8080)["decision"] == "DROP"
    assert firewall.evaluar("tcp", 8080, firewall.con_panel_interno())["decision"] == "ACCEPT"


# ======================================================= 6. fuerza bruta
def test_las_combinaciones_son_alfabeto_elevado_a_la_longitud():
    assert fuerza_bruta.combinaciones(26, 8) == 26 ** 8
    assert fuerza_bruta.segundos_peor_caso(26, 8) == 26 ** 8 / 10 ** 9


def test_la_longitud_pesa_mas_que_la_variedad():
    d = fuerza_bruta.pesa_mas_la_longitud()
    # Alargar 4 caracteres rinde mucho mas que pasar a 95 simbolos
    assert d["alargar_a_12"] > d["ampliar_a_95"]


def test_cada_caracter_de_mas_multiplica_el_trabajo():
    for longitud in (8, 9, 10):
        assert (fuerza_bruta.combinaciones(26, longitud + 1)
                == fuerza_bruta.combinaciones(26, longitud) * 26)
