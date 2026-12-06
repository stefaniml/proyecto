"""Pruebas del Módulo 6 · Sistemas distribuidos (semana 13).

Para qué sirven: la práctica dirigida de la semana 13 pide distinguir los
errores de una RPC, llenar la tabla de timeouts, comprobar la regla R+W>N y
sumar las ventas con MapReduce. Los valores esperados están calculados a mano
y escritos aquí; la prueba exige que el simulador los reproduzca.

  1. Una RPC se ve como una llamada local, y falla de tres maneras distintas.
  2. Con timeout corto se declara caída una sede que estaba viva.
  3. R + W > N es exactamente la frontera de las lecturas viejas.
  4. MapReduce da el mismo total sin importar el orden de las sedes.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from modulo6_distribuidos import latidos, mapreduce, orquestacion, quorum, sedes
from modulo6_distribuidos.rpc import CentralDeReservas, ServidorCentral, llamar
from modulo6_distribuidos.sedes import CATALOGO


# ===================================================================== 1. RPC
@pytest.fixture
def central():
    servidor = ServidorCentral().encender()
    yield servidor
    servidor.apagar()


def test_una_rpc_devuelve_lo_mismo_que_la_llamada_local(central):
    local = CentralDeReservas().disponibilidad("doble")
    remota = llamar(central.direccion, "disponibilidad", "doble")
    assert remota["ok"] and remota["valor"] == local == CATALOGO["doble"]


def test_reservar_descuenta_en_la_central(central):
    r = llamar(central.direccion, "reservar", "doble", 3)
    assert r["valor"]["quedan"] == CATALOGO["doble"] - 3
    # El descuento quedó en la central, no en el cliente
    assert llamar(central.direccion, "disponibilidad", "doble")["valor"] \
        == CATALOGO["doble"] - 3


def test_pedir_mas_de_lo_que_hay_es_error_de_aplicacion(central):
    r = llamar(central.direccion, "reservar", "suite", 99)
    assert r["tipo"] == "error de aplicacion"


def test_un_metodo_que_no_existe_es_error_de_protocolo(central):
    r = llamar(central.direccion, "cancelar", "doble")
    assert r["tipo"] == "error de protocolo"


def test_con_la_central_apagada_es_fallo_de_red():
    servidor = ServidorCentral().encender()
    direccion = servidor.direccion
    servidor.apagar()
    r = llamar(direccion, "disponibilidad", "doble")
    # Nadie contesta: no se sabe si el pedido llego o no
    assert r["tipo"] == "fallo de red" and not r["ok"]


# ================================================================= 2. latidos
def test_callao_se_declara_caido_mas_tarde_cuanto_mayor_el_timeout():
    momentos = [f["callao_caido_en"] for f in latidos.tabla((4, 6, 8))]
    assert momentos == [24, 26, 28]        # calla en t=20, mas el timeout


def test_un_timeout_corto_produce_falsa_alarma():
    # Surco solo tuvo un bache de red de 5 s y siguió vivo
    assert latidos.falsa_alarma("Surco", 4) == 14


@pytest.mark.parametrize("timeout", (6, 8))
def test_un_timeout_holgado_no_se_equivoca(timeout):
    assert latidos.falsa_alarma("Surco", timeout) is None


def test_la_central_nunca_se_declara_caida_a_si_misma():
    assert latidos.declarar_caida(latidos.LLEGADAS["Miraflores"], 4) is None


def test_detectar_antes_cuesta_equivocarse_mas():
    # El intercambio del modulo, en una linea: el timeout que detecta mas
    # rapido es el unico que da una falsa alarma.
    rapido, holgado = latidos.tabla((4, 8))
    assert rapido["callao_caido_en"] < holgado["callao_caido_en"]
    assert rapido["surco_falsa_alarma"] is not None
    assert holgado["surco_falsa_alarma"] is None


# ================================================================== 3. quórum
@pytest.mark.parametrize("w,r,garantiza", [
    (1, 1, False), (2, 2, False), (3, 3, True), (4, 2, True), (3, 2, False),
])
def test_la_regla_coincide_con_no_tener_lecturas_viejas(w, r, garantiza):
    d = quorum.evaluar(w, r)
    assert d["regla"] is garantiza
    # La regla no es una recomendación: es exactamente la frontera
    assert (d["lecturas_viejas"] == 0) is garantiza


def test_w_y_r_bajos_dan_muchas_lecturas_viejas():
    assert quorum.evaluar(1, 1)["porcentaje_viejas"] == 80.0


def test_cuantas_caidas_aguanta_cada_configuracion():
    d = quorum.evaluar(3, 3)
    assert d["tolera_caidas_escritura"] == quorum.N - 3
    assert d["tolera_caidas_lectura"] == quorum.N - 3


def test_escribir_en_todos_hace_la_lectura_trivial():
    # Con W=N basta leer de uno: siempre esta actualizado
    assert quorum.evaluar(quorum.N, 1)["lecturas_viejas"] == 0


# =============================================================== 4. MapReduce
def test_el_total_es_la_suma_de_lo_que_vendio_cada_sede():
    d = mapreduce.ejecutar()
    assert d["total_cadena"] == sum(d["noches_por_sede"].values())


def test_los_totales_por_tipo_son_los_contados_a_mano():
    assert mapreduce.ejecutar()["totales"] == {"simple": 12, "doble": 8, "suite": 3}


def test_el_orden_de_las_sedes_no_cambia_el_resultado():
    from modulo6_distribuidos.sedes import VENTAS
    al_reves = dict(reversed(list(VENTAS.items())))
    assert mapreduce.ejecutar(al_reves)["totales"] == mapreduce.ejecutar()["totales"]


def test_cada_sede_mapea_solo_lo_suyo():
    from modulo6_distribuidos.sedes import VENTAS
    d = mapreduce.ejecutar()
    for sede, ventas in VENTAS.items():
        assert d["pares_por_sede"][sede] == len(ventas)


def test_si_una_sede_no_vendio_nada_el_resto_sigue_sumando():
    d = mapreduce.ejecutar({"Callao": [], "Surco": [("doble", 2)]})
    assert d["totales"] == {"doble": 2}


# ====================== ORQUESTACIÓN: EL DEPLOYMENT ========================
def test_el_manifiesto_declara_una_replica_por_sede():
    assert orquestacion.pods_en_pie() == len(sedes.SEDES) == 3


def test_el_yaml_se_vuelve_a_leer_igual_que_el_manifiesto():
    valido = orquestacion.es_yaml_valido()
    if valido is None:
        pytest.skip("PyYAML no esta instalado")
    assert valido is True


def test_el_yaml_declara_kind_deployment():
    texto = orquestacion.yaml_texto()
    assert texto.startswith("apiVersion: apps/v1")
    assert "kind: Deployment" in texto


@pytest.mark.parametrize("n", [1, 6, 10])
def test_la_orden_de_escalado_lleva_el_nombre_y_el_numero(n):
    orden = orquestacion.escalar_a(n)
    assert orden == f"kubectl scale deployment reservas --replicas={n}"


def test_las_cuatro_preguntas_de_la_practica_tienen_respuesta():
    r = orquestacion.respuestas()
    assert len(r) == 4
    assert all(pregunta and respuesta for pregunta, respuesta in r)


def test_los_limites_son_por_contenedor_y_estan_en_el_yaml():
    for valor in orquestacion.LIMITES.values():
        assert valor in orquestacion.yaml_texto()
