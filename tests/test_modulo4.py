"""Pruebas del Módulo 4 · E/S y sistema de archivos (semanas 9 y 10).

Para qué sirven: las prácticas dirigidas de las semanas 9 y 10 traen valores
de control ya calculados ("votación 40 960 us; interrupciones 22 528 us; DMA
25 us", "136 ms sin búfer y 101 ms con doble búfer", "lecturas para el bloque
5 -> contigua 1, enlazada 5, indexada 2"). Esos números están escritos aquí
como valores esperados, y la prueba exige que el simulador los reproduzca.

  1. Los tres métodos de E/S cuestan lo que dice la práctica, y el DMA no
     depende del tamaño de la transferencia.
  2. El doble búfer da los 101 ms, y el cuello de botella cambia de lado.
  3. Sin cola de impresión ninguna boleta sale entera; con cola, todas.
  4. Los permisos del hotel dan los modos 640, 660 y 400.
  5. Las lecturas por método y las dos fragmentaciones salen como en la hoja.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from modulo4_es_archivos.archivos import asignacion, permisos
from modulo4_es_archivos.es import buffer, dispositivos, interrupciones
from modulo4_es_archivos.es.spooling import Impresora

# --- valores de control de la práctica de la semana 9 --------------------
CPU_4096 = {"sondeo": 40_960.0, "interrupciones": 22_528.0, "dma": 25.0}
AVISOS_4096 = {"sondeo": 0, "interrupciones": 4096, "dma": 1}

# --- valores de control de la práctica de la semana 10 -------------------
LECTURAS_BLOQUE_5 = {"contigua": 1, "enlazada": 5, "indexada": 2}
MODOS = {"tarifas.csv": 640, "reservas.csv": 660, "caja.log": 400}


# ============================================== 1. sondeo, interrupciones y DMA
@pytest.mark.parametrize("metodo,esperado", CPU_4096.items())
def test_los_tres_metodos_cuestan_lo_calculado_a_mano(metodo, esperado):
    assert dispositivos.cpu_us(metodo, 4096) == esperado


@pytest.mark.parametrize("metodo,esperado", AVISOS_4096.items())
def test_cuantas_interrupciones_genera_cada_metodo(metodo, esperado):
    assert dispositivos.avisos(metodo, 4096) == esperado


def test_el_sondeo_se_come_todo_el_tiempo_del_aparato():
    # Mirar el POS cuesta exactamente lo que tarda el POS: 100 %
    assert dispositivos.porcentaje_cpu("sondeo", 4096) == 100.0


def test_el_dma_no_depende_del_tamano():
    # 4 KB o 64 KB: el mostrador paga lo mismo, preparar y un aviso final
    assert dispositivos.cpu_us("dma", 4096) == dispositivos.cpu_us("dma", 65_536)
    assert round(dispositivos.porcentaje_cpu("dma", 4096), 2) == 0.06


def test_el_metodo_no_cambia_lo_que_tarda_el_aparato():
    assert dispositivos.transferencia_us(4096) == 40_960.0


# ============================================================= 2. doble búfer
def test_sin_buffer_se_suman_los_dos_tiempos():
    assert buffer.sin_buffer(8, 12, 5) == 136


def test_el_doble_buffer_solapa_y_ahorra():
    assert buffer.doble_buffer(8, 12, 5) == 101


def test_el_cuello_de_botella_es_siempre_el_mas_lento():
    assert buffer.cuello_de_botella(12, 5) == "la impresora"
    assert buffer.cuello_de_botella(5, 12) == "el mostrador"


def test_el_buffer_no_hace_mas_rapido_al_aparato():
    # Invertir lectura y proceso da el mismo total: el búfer no acelera nada,
    # solo deja de perder el tiempo del que estaba parado.
    assert buffer.doble_buffer(8, 5, 12) == buffer.doble_buffer(8, 12, 5)


# ================================================================ 3. spooling
def test_sin_cola_las_boletas_salen_mezcladas():
    salida = Impresora(con_cola=False).simular(3)
    assert salida["boletas_intactas"] == 0
    assert salida["cortes"] > 2


def test_con_cola_cada_boleta_sale_entera():
    salida = Impresora(con_cola=True).simular(3)
    assert salida["boletas_intactas"] == 3
    # Con tres trabajos seguidos solo hay dos cambios de boleta en el papel
    assert salida["cortes"] == 2


def test_la_cola_no_pierde_ni_una_linea():
    for con_cola in (False, True):
        assert Impresora(con_cola).simular(3)["lineas_impresas"] == 12


# ================================================================ 4. permisos
@pytest.mark.parametrize("archivo,modo", MODOS.items())
def test_la_matriz_de_acceso_da_los_modos_de_linux(archivo, modo):
    assert permisos.modo_octal(archivo) == modo


def test_el_practicante_no_puede_abrir_nada():
    for archivo in permisos.MATRIZ:
        assert not permisos.puede("practicante", archivo, "leer")
        assert not permisos.puede("practicante", archivo, "escribir")


def test_recepcion_consulta_las_tarifas_pero_no_las_cambia():
    assert permisos.puede("recepcionista", "tarifas.csv", "leer")
    assert not permisos.puede("recepcionista", "tarifas.csv", "escribir")


def test_la_caja_no_la_edita_nadie():
    for rol in permisos.ROLES:
        assert not permisos.puede(rol, "caja.log", "escribir")


def test_la_acl_y_las_capacidades_dicen_lo_mismo():
    # Misma matriz leída por columna y por fila
    for archivo in permisos.MATRIZ:
        for rol in permisos.ROLES:
            assert permisos.acl(archivo)[rol] == permisos.capacidades(rol)[archivo]


# =============================================================== 5. asignación
@pytest.mark.parametrize("metodo,esperado", LECTURAS_BLOQUE_5.items())
def test_lecturas_para_llegar_al_bloque_5(metodo, esperado):
    assert asignacion.lecturas(metodo, 5) == esperado


def test_la_indexada_cuesta_lo_mismo_este_donde_este():
    assert asignacion.lecturas("indexada", 1) == asignacion.lecturas("indexada", 50)


def test_el_archivador_tiene_sitio_pero_no_seguido():
    assert asignacion.libres() == 8
    assert asignacion.mayor_hueco() == 5
    # Un expediente de 6 gavetas no entra aunque sobren 8 libres
    assert not asignacion.entra_contiguo(6)
    assert asignacion.fragmentacion_externa(6) == 8


def test_un_expediente_de_5_si_entra():
    assert asignacion.entra_contiguo(5)
    assert asignacion.fragmentacion_externa(5) == 0


@pytest.mark.parametrize("tamano,bloques,desperdicio", [
    (10_240, 3, 2_048),      # 3 gavetas de 4096, sobran 2048 en la última
    (4_097, 2, 4_095),       # un byte de más obliga a una gaveta entera
    (4_096, 1, 0),           # justo: no se desperdicia nada
])
def test_fragmentacion_interna(tamano, bloques, desperdicio):
    assert asignacion.bloques_y_fragmentacion(tamano) == (bloques, desperdicio)


def test_la_cadena_de_la_fat_llega_al_final():
    assert asignacion.cadena(asignacion.FAT, 4) == [4, 7, 2]
    assert asignacion.cadena(asignacion.FAT, 9) == [9]


def test_una_fat_rota_se_detecta():
    with pytest.raises(KeyError):
        asignacion.cadena({4: 7}, 4)            # la 7 no está en la tabla
    with pytest.raises(ValueError):
        asignacion.cadena({4: 7, 7: 4}, 4)      # ciclo


def test_capacidad_del_indice_y_de_la_fat():
    assert asignacion.punteros_por_bloque() == 1024
    assert asignacion.tamano_maximo_indexado() == 4 * 1024 * 1024
    assert asignacion.entradas_fat(8 * 1024**3) == (2_097_152, 8_388_608)


# ============ INTERRUPCIONES CONTRA VOTACIÓN (Parte C, semana 9) ===========
sin_senales = pytest.mark.skipif(not interrupciones.HAY_SENALES,
                                 reason="SIGALRM no existe en este sistema")


@pytest.mark.parametrize("periodo, duracion, esperados",
                         [(0.5, 3.0, 6), (0.25, 3.25, 13), (1.0, 3.0, 3)])
def test_predice_los_avisos_antes_de_ejecutar(periodo, duracion, esperados):
    assert interrupciones.avisos_esperados(periodo, duracion) == esperados


def test_la_votacion_no_atiende_a_nadie():
    # ESPERA ACTIVA: el mostrador se gasta la espera mirando la pantalla
    assert interrupciones.con_votacion(0.1, 0.5)["huespedes_atendidos"] == 0


def test_la_votacion_consulta_muchisimas_veces():
    d = interrupciones.con_votacion(0.1, 0.5)
    assert d["consultas"] > 1000
    assert d["n_avisos"] == 5


@sin_senales
def test_las_interrupciones_reciben_los_avisos_previstos():
    d = interrupciones.con_interrupciones(0.1, 0.5)
    assert d["n_avisos"] == interrupciones.avisos_esperados(0.1, 0.5)


@sin_senales
def test_las_interrupciones_dejan_trabajar_al_mostrador():
    # LA DIFERENCIA: aquí sí se registra gente mientras se espera el aviso
    assert interrupciones.con_interrupciones(0.1, 0.5)["huespedes_atendidos"] > 0


@sin_senales
def test_la_interrupcion_no_cuesta_ni_una_consulta():
    assert interrupciones.con_interrupciones(0.1, 0.5)["consultas"] == 0


@sin_senales
def test_los_avisos_llegan_en_orden_y_espaciados():
    avisos = interrupciones.con_interrupciones(0.1, 0.5)["avisos"]
    assert avisos == sorted(avisos)
    assert all(b - a > 0.05 for a, b in zip(avisos, avisos[1:]))


@sin_senales
def test_el_temporizador_queda_apagado_al_terminar():
    import signal
    interrupciones.con_interrupciones(0.1, 0.3)
    assert signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0)
