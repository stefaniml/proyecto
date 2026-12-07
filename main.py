#!/usr/bin/env python3
"""SO-Sim · Hotel Las Estrellas — menú principal del simulador.

    python main.py          (Windows)
    python3 main.py         (Linux / WSL)

Muestra un menú numerado; cada opción ejecuta un módulo y al terminar vuelve
al menú. Las opciones en C (fork, exec, wait) solo aparecen en Linux, donde
se compilan solas con gcc o clang la primera vez.

Para añadir un módulo: escribir su función y agregar una línea en OPCIONES
(o en la lista de su submenú, como MODULO1).
"""
import os
import textwrap
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

HAY_C = os.name == "posix"          # Linux / WSL: fork() y exec() existen
CARPETA_C = RAIZ / "modulo1_procesos" / "procesos_c"


# ================================================================ utilidades ===
def preguntar(texto, defecto):
    """Pide un valor; con Enter se queda el valor por defecto."""
    respuesta = input(f"  {texto} [{defecto}]: ").strip()
    return respuesta or defecto


def compilar(*programas):
    """Compila los .c que falten o hayan cambiado. Devuelve False si no se pudo."""
    compilador = shutil.which("gcc") or shutil.which("clang")
    if not compilador:
        print("  No se encontró gcc ni clang. Instálalo con:  sudo apt install build-essential")
        return False
    for nombre in programas:
        fuente, binario = CARPETA_C / f"{nombre}.c", CARPETA_C / nombre
        if binario.exists() and binario.stat().st_mtime >= fuente.stat().st_mtime:
            continue                                # ya está compilado y al día
        print(f"  Compilando {fuente.name} con {Path(compilador).name}...")
        r = subprocess.run([compilador, "-Wall", "-Wextra", "-O2", str(fuente), "-o", str(binario)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr)
            return False
    return True


# ================================================================== Módulo 1 ===
def m1_hilos():
    from modulo1_procesos.hilos import hilos
    hilos.ejecutar()


def m1_planificacion():
    from modulo1_procesos.planificacion import planificador
    quantum = preguntar("Quantum de Round Robin (minutos)", "4")
    if not quantum.isdigit() or int(quantum) < 1:
        print("  El quantum debe ser un entero positivo, se usa 4.")
        quantum = "4"
    print()
    planificador.ejecutar("jornada_corta", int(quantum))


def m1_fork_exec():
    """Programa en C: el SO crea procesos reales con fork(), exec() y wait()."""
    if not compilar("hijo_atender", "padre_mostrador"):
        return
    sys.stdout.flush()
    subprocess.run([str(CARPETA_C / "padre_mostrador")], cwd=RAIZ)   # usa la jornada corta


# ================================================================== Módulo 2 ===
def m2_sincronizacion():
    """Tres situaciones de la semana 5: carrera, productor-consumidor e interbloqueo."""
    from modulo2_sincronizacion.interbloqueo import PasilloDeLlaves
    from modulo2_sincronizacion.limpieza import BufferLimpieza
    from modulo2_sincronizacion.registro import RegistroHotel

    # --- 1. condición de carrera y exclusión mutua ---------------------------
    print("  [1] Condición de carrera · 5 recepcionistas reservan la 302 a la vez")
    for usar_mutex in (False, True):
        r = RegistroHotel(usar_mutex).simular(5)
        print(f"      {'Con mutex' if usar_mutex else 'Sin mutex'}   "
              f"{r['escrituras']} escritura(s)  ->  {r['sobreventas']} sobreventa(s)")

    # --- 2. productor-consumidor con semáforos -------------------------------
    a = BufferLimpieza(capacidad=3).simular(total=10)
    print(f"\n  [2] Productor-consumidor · armario de {a['capacidad']} sitios, "
          f"{a['producidos']} sábanas")
    print(f"      Producidas {a['producidos']} · recogidas {a['consumidos']} · "
          f"{'ninguna perdida' if a['sin_perdidas'] else 'HUBO PÉRDIDAS'}")
    print(f"      Ocupación máxima {a['ocupacion_maxima']} de {a['capacidad']}")
    print(f"      Esperas: lavandería {a['esperas_lavanderia']} (lleno) · "
          f"recepción {a['esperas_recepcion']} (vacío)")

    # --- 3. interbloqueo y cómo se previene ----------------------------------
    print("\n  [3] Interbloqueo · 5 huéspedes en círculo, cada uno necesita 2 llaves")
    for con_orden, como in ((False, "Todos: izquierda y luego derecha"),
                            (True, "El último empieza por la derecha")):
        d = PasilloDeLlaves(huespedes=5).simular(con_orden)
        print(f"      {como:<34}entraron {d['entraron']} de {d['huespedes']}  ->  "
              f"{d['bloqueados']} bloqueado(s)")


# ================================================================== Módulo 3 ===
def m3_memoria():
    from modulo3_memoria.contigua.asignador import GestorContiguo
    from modulo3_memoria.paginacion.mmu import MMU
    from modulo3_memoria.paginacion.reemplazo import AlgoritmosReemplazo

    pasillo = GestorContiguo(capacidad_total=12)
    for grupo, tamano in [("G1", 4), ("G2", 3), ("G3", 6)]:
        ok = pasillo.asignar(grupo, tamano)
        print(f"  Asignación contigua: {grupo} pide {tamano} habitaciones -> "
              f"{'asignado' if ok else 'rechazado'}")
    print("  Pasillo: " + " ".join(h or "--" for h in pasillo.memoria))

    mmu = MMU(tamano_pagina=4096)
    print(f"\n  MMU: dirección virtual 5000 con tabla {{0: 2, 1: 5}} -> física "
          f"{mmu.traducir(5000, {0: 2, 1: 5})}")

    # La cadena de referencias de la semana 7, tal como se ve en clase.
    secuencia = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
    marcos = 3
    print(f"\n  Reemplazo de páginas con {marcos} marcos, secuencia {secuencia}:")
    for nombre in ("fifo", "lru", "optimo"):
        fallos = getattr(AlgoritmosReemplazo, nombre)(secuencia, marcos)
        print(f"    {nombre.upper():<7} {fallos} fallos de página")

    # --- la anomalia de Belady: mas marcos y mas fallos ---------------------
    belady = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    print("\n  La anomalia de Belady, con la cadena clasica "
          f"{belady}:")
    print(f"      {'Marcos':<9}{'FIFO':>7}{'LRU':>7}{'Optimo':>8}")
    for m in range(1, 6):
        f = [getattr(AlgoritmosReemplazo, n)(belady, m)
             for n in ("fifo", "lru", "optimo")]
        aviso = "  <- mas marcos y mas fallos" if m == 4 else ""
        print(f"      {m:<9}{f[0]:>7}{f[1]:>7}{f[2]:>8}{aviso}")
    print("      FIFO empeora al pasar de 3 a 4 marcos; LRU y Optimo no,")
    print("      porque son algoritmos de pila.")



# ================================================================== Módulo 4 ===
def m4_es_archivos():
    from modulo4_es_archivos.archivos import asignacion, permisos
    from modulo4_es_archivos.es import buffer, dispositivos
    from modulo4_es_archivos.es.spooling import Impresora

    def seccion(n, titulo):
        print(f"\n  [{n}] {titulo}")

    # --- 1. el verificador de tarjetas: sondeo, interrupciones y DMA ---------
    seccion(1, "El POS del banco: tres maneras de esperar un aparato lento")
    print(f"      {'Metodo':<20}{'CPU (us)':>12}{'% del total':>13}{'Avisos':>9}")
    for n in (4096, 65536):
        print(f"      -- transferencia de {n} bytes "
              f"(el aparato tarda {dispositivos.transferencia_us(n):,.0f} us) --")
        for metodo, d in dispositivos.comparar(n).items():
            print(f"      {dispositivos.NOMBRE[metodo]:<20}{d['cpu_us']:>12,.0f}"
                  f"{d['porcentaje']:>12.2f}%{d['avisos']:>9,}")
    print("\n      El aparato tarda lo mismo en los tres casos. Lo que cambia es")
    print("      cuanto mostrador se gasta en atenderlo.")

    # --- 2. la impresora de boletas: sin bufer y con doble bufer -------------
    seccion(2, "La impresora de boletas: imprimir y revisar a la vez")
    print(f"      {'Escenario':<30}{'Sin bufer':>11}{'Doble bufer':>13}{'Ahorro':>9}")
    for lectura, proceso in ((12, 5), (5, 12)):
        d = buffer.comparar(8, lectura, proceso)
        etiqueta = f"imprimir {lectura} ms, revisar {proceso} ms"
        print(f"      {etiqueta:<30}{d['sin_buffer_ms']:>9} ms{d['doble_buffer_ms']:>11} ms"
              f"{d['ahorro_ms']:>7} ms")
        print(f"        marca el ritmo: {d['cuello_de_botella']}")
    print("\n      El bufer no hace mas rapida a la impresora: evita que el")
    print("      mostrador se quede parado esperandola.")

    # --- 3. spooling: tres recepcionistas y una sola impresora ---------------
    seccion(3, "Spooling: tres boletas a la vez en una sola impresora")
    for con_cola, como in ((False, "Sin cola: los tres escriben directo"),
                           (True, "Con cola: dejan el trabajo en la bandeja")):
        impresora = Impresora(con_cola)
        d = impresora.simular(3)
        print(f"      {como:<42}{d['boletas_intactas']} de {d['recepcionistas']} "
              f"boletas enteras  ->  {d['cortes']} corte(s)")
        if not con_cola:
            print("        asi sale el papel:")
            for linea in impresora.ticket():
                print(f"          {linea}")

    # --- 4. permisos del hotel ----------------------------------------------
    seccion(4, "Quien puede tocar que: matriz de acceso y modo de Linux")
    print(f"      {'Archivo':<16}{'Modo':>6}   "
          + "".join(f"{rol:<18}" for rol in permisos.ROLES))
    print(f"      {'':<16}{'':>6}   " + "".join(f"{'leer/escribir':<18}"
                                                for _ in permisos.ROLES))
    for fila in permisos.tabla():
        print(f"      {fila['archivo']:<16}{fila['modo']:>6}   "
              + "".join(f"{fila[rol]:<18}" for rol in permisos.ROLES))
    print("\n      Por columna es la ACL; por fila, las capacidades del rol.")
    print(f"      Llavero de recepcion: {permisos.capacidades('recepcionista')}")

    # --- 5. el archivador del sotano ----------------------------------------
    seccion(5, "El archivador: contigua, enlazada e indexada")
    print("      Gavetas que hay que abrir para llegar a la parte k:")
    print(f"      {'Metodo':<12}" + "".join(f"{'k=' + str(k):>7}" for k in (1, 3, 5)))
    for metodo in asignacion.METODOS:
        print(f"      {metodo:<12}"
              + "".join(f"{asignacion.lecturas(metodo, k):>7}" for k in (1, 3, 5)))

    print("\n      Archivador: " + " ".join(g or "--" for g in asignacion.ARCHIVADOR))
    print(f"      {asignacion.libres()} gavetas libres, pero el mayor tramo seguido es "
          f"{asignacion.mayor_hueco()}")
    print(f"      Un expediente de 6 gavetas seguidas: "
          f"{'entra' if asignacion.entra_contiguo(6) else 'NO entra'}"
          f"  ->  fragmentacion externa {asignacion.fragmentacion_externa(6)} gavetas")

    print("\n      Fragmentacion interna (gavetas de 4096 bytes):")
    for tamano in (10_240, 4_097, 4_096):
        bloques, sobra = asignacion.bloques_y_fragmentacion(tamano)
        print(f"        {tamano:>6,} bytes -> {bloques} gaveta(s), "
              f"se desperdician {sobra:,} bytes")

    print(f"\n      Cadena FAT desde la gaveta 4: "
          f"{' -> '.join(str(g) for g in asignacion.cadena(asignacion.FAT, 4))} -> FIN")
    print(f"      Una gaveta indice lista {asignacion.punteros_por_bloque():,} gavetas "
          f"-> expediente maximo de {asignacion.tamano_maximo_indexado():,} bytes")


# ================================================================== Módulo 5 ===
def m5_seguridad():
    from modulo5_seguridad import cifrado, firewall, fuerza_bruta, virtualizacion
    from modulo5_seguridad.acceso import MODELO_DEL_HOTEL, SistemaDelHotel

    def seccion(n, titulo):
        print(f"\n  [{n}] {titulo}")

    # --- 1. como se guardan las contrasenas ---------------------------------
    seccion(1, "Las contrasenas del personal: hash y sal")
    sistema = SistemaDelHotel(iteraciones=20_000)
    sistema.dar_de_alta("ana", "Clave-Ana-2026", "recepcionista")
    sistema.dar_de_alta("luis", "Clave-Ana-2026", "practicante")   # misma clave
    sistema.dar_de_alta("don celso", "Clave-Celso-2026", "gerente")

    print("      Ana y Luis eligieron LA MISMA clave. Asi queda el archivo:")
    print(f"      {'Usuario':<12}{'Rol':<16}{'Sal':<22}{'Huella':<22}")
    for fila in sistema.usuarios.filas():
        print(f"      {fila['usuario']:<12}{fila['rol']:<16}{fila['sal']:<22}"
              f"{fila['huella']:<22}")
    print("\n      La contrasena no esta escrita en ninguna parte, y como cada uno")
    print("      tiene su sal, dos claves iguales no se ven iguales.")

    print("\n      Intentos de inicio de sesion:")
    for clave in ("mala", "mala", "mala", "Clave-Ana-2026"):
        r = sistema.entrar("ana", clave)
        print(f"        clave '{clave}'  ->  {r['motivo']}")
    sistema.usuarios.bloqueados["ana"] = 0          # se desbloquea para seguir

    # --- 2. cuanto aguanta una contrasena -----------------------------------
    seccion(2, "Fuerza bruta: cuanto aguanta cada contrasena")
    print(f"      {'Contrasena':<24}{'Combinaciones':>28}   Tiempo (peor caso)")
    for fila in fuerza_bruta.tabla():
        print(f"      {fila['descripcion']:<24}{fila['combinaciones']:>28,}   "
              f"{fila['tiempo']}")
    d = fuerza_bruta.pesa_mas_la_longitud()
    print(f"\n      Partiendo de 8 minusculas: anadir 4 caracteres multiplica el")
    print(f"      trabajo por {d['alargar_a_12']:,}; pasar a 95 simbolos, solo por "
          f"{d['ampliar_a_95']:,}.")
    print("      Pesa mas la longitud que la variedad.")

    # --- 3. autenticar no es autorizar --------------------------------------
    seccion(3, f"Control de acceso ({MODELO_DEL_HOTEL}): entrar no es poder")
    sistema.entrar("ana", "Clave-Ana-2026")
    sistema.entrar("don celso", "Clave-Celso-2026")
    print(f"      {'Quien':<12}{'Intenta':<32}{'Resultado'}")
    intentos = [("ana", "leer", "reservas.csv"), ("ana", "escribir", "reservas.csv"),
                ("ana", "escribir", "tarifas.csv"), ("ana", "leer", "caja.log"),
                ("don celso", "leer", "caja.log")]
    for quien, accion, archivo in intentos:
        r = sistema.operar(quien, accion, archivo)
        marca = "permitido" if r["permitido"] else f"DENEGADO - {r['motivo']}"
        print(f"      {quien:<12}{accion + ' ' + archivo:<32}{marca}")

    print(f"\n      Llavero de Ana: {sistema.permisos_de('ana')}")
    sistema.cambiar_de_puesto("ana", "gerente")
    print("      La ascienden a gerente. No se toca ningun archivo, solo su rol:")
    print(f"      Llavero de Ana: {sistema.permisos_de('ana')}")
    print(f"      Anotados en la bitacora: {len(sistema.denegados())} intentos "
          f"denegados (los 3 logins fallidos, el bloqueo y los 2 de la tabla)")

    # --- 4. cifrado del archivo de tarifas ----------------------------------
    seccion(4, "La caja fuerte: cifrar el archivo de tarifas")
    d = cifrado.demostrar()
    print(f"      Original: {d['original']}")
    print(f"      Cifrado : {d['cifrado']}")
    for prueba, resultado in d["pruebas"].items():
        print(f"        {prueba:<24}{resultado}")
    print("\n      (Cifrador didactico con la biblioteca estandar: sirve para ver")
    print("      el mecanismo, no para proteger datos reales. Eso es GPG o AES.)")

    # --- 5. firewall ---------------------------------------------------------
    seccion(5, "El firewall del servidor del hotel")
    print(f"      Reglas: " + "  ".join(f"{p}/{n}->{d}" for p, n, d in firewall.REGLAS))
    print(f"      Politica por defecto: {firewall.POLITICA_POR_DEFECTO}\n")
    print(f"      {'Paquete':<12}{'Servicio':<16}{'Decision':<10}Por que")
    for fila in firewall.probar():
        print(f"      {fila['paquete']:<12}{fila['servicio']:<16}"
              f"{fila['decision']:<10}{fila['motivo']}")
    print("\n      Si se pone una regla permisiva arriba, la de abajo deja de valer:")
    permisiva = [("tcp", 3306, "ACCEPT")] + firewall.REGLAS
    print(f"        tcp/3306 con la lista normal   -> "
          f"{firewall.evaluar('tcp', 3306)['decision']}")
    print(f"        tcp/3306 con ACCEPT arriba     -> "
          f"{firewall.evaluar('tcp', 3306, permisiva)['decision']}")

    # --- 6. virtualizacion ---------------------------------------------------
    seccion(6, "Virtualizacion: maquina virtual o contenedor (semana 12)")
    print(f"      {'Aspecto':<22}{'Maquina virtual':<38}{'Contenedor'}")
    for fila in virtualizacion.tabla():
        print(f"      {fila['aspecto']:<22}{fila['maquina_virtual']:<38}"
              f"{fila['contenedor']}")
    print("\n      Para el hotel:")
    for servicio, (donde, por_que) in virtualizacion.RECOMENDACION.items():
        print(f"        {servicio:<20}{donde:<18}{por_que}")


# ================================================================== Módulo 6 ===
def m6_distribuidos():
    from modulo6_distribuidos import latidos, mapreduce, orquestacion, quorum
    from modulo6_distribuidos.rpc import demostrar
    from modulo6_distribuidos.sedes import CENTRAL, SEDES

    def seccion(n, titulo):
        print(f"\n  [{n}] {titulo}")

    print(f"  La cadena tiene tres sedes: {', '.join(SEDES)}.")
    print(f"  {CENTRAL} es la central: guarda el catalogo y responde a las otras.")

    # --- 1. RPC --------------------------------------------------------------
    seccion(1, "RPC: Callao le pregunta a la central")
    print(f"      {'Llamada':<36}{'Como termino':<22}Respuesta")
    for paso in demostrar():
        print(f"      {paso['paso']:<36}{paso['tipo']:<22}{str(paso['valor'])[:40]}")
    print("\n      Las tres primeras se parecen, pero no son lo mismo: en las dos")
    print("      de error la central CONTESTO, y en la ultima no contesto nadie.")
    print("      Ahi esta el problema: no se sabe si el pedido llego o no, asi")
    print("      que reintentar podria duplicar la reserva.")

    # --- 2. latidos ----------------------------------------------------------
    seccion(2, "Latidos: cuando dar por caida a una sede")
    print("      Callao deja de latir en t=20 (se apago de verdad).")
    print("      Surco tiene un bache de red de 5 s y sigue vivo.\n")
    print(f"      {'Timeout':<10}{'Callao caido en':<20}{'Surco'}")
    for fila in latidos.tabla():
        alarma = (f"FALSA ALARMA en t={fila['surco_falsa_alarma']}"
                  if fila["surco_falsa_alarma"] is not None else "sin falsas alarmas")
        print(f"      {str(fila['timeout']) + ' s':<10}"
              f"{'t=' + str(fila['callao_caido_en']):<20}{alarma}")
    print("\n      No hay valor correcto: detectar antes cuesta equivocarse mas.")

    # --- 3. quorum -----------------------------------------------------------
    seccion(3, f"Quorum: la tarifa copiada en N={quorum.N} servidores")
    print(f"      {'W':<4}{'R':<5}{'R+W>N':<9}{'Lecturas viejas':<22}"
          f"{'Caidas que tolera':<22}")
    for fila in quorum.tabla():
        viejas = (f"{fila['lecturas_viejas']}/{fila['total']}"
                  f" ({fila['porcentaje_viejas']:.0f}%)")
        caidas = (f"{fila['tolera_caidas_escritura']} escribiendo, "
                  f"{fila['tolera_caidas_lectura']} leyendo")
        marca = "SI" if fila["regla"] else "no"
        print(f"      {fila['W']:<4}{fila['R']:<5}{marca:<9}{viejas:<22}{caidas:<22}")
    r = quorum.recomendacion()
    print("\n      En cuanto R+W>N se cumple, las lecturas viejas caen a cero.")
    print(f"      Para el hotel: {r['eleccion']}.")
    print("      3 + 3 > 5, asi que ninguna sede ve el precio viejo, y aguanta")
    print("      2 servidores caidos tanto al escribir como al leer.")

    # --- 4. MapReduce --------------------------------------------------------
    seccion(4, "MapReduce: el cierre de caja de las tres sedes")
    d = mapreduce.ejecutar()
    print("      MAP - cada sede procesa lo suyo, sin mandar nada:")
    for sede, noches in d["noches_por_sede"].items():
        print(f"        {sede:<14}{d['pares_por_sede'][sede]} ventas, {noches} noches")
    print("\n      SHUFFLE - los pares se agrupan por tipo de habitacion:")
    for tipo, valores in d["grupos"].items():
        print(f"        {tipo:<14}{valores}")
    print("\n      REDUCE - una cifra por tipo:")
    for tipo, total in d["totales"].items():
        print(f"        {tipo:<14}{total} noches")
    print(f"\n      Total de la cadena: {d['total_cadena']} noches")
    print("      Por la red solo viajaron los pares ya resumidos, no las ventas.")

    # --- 5. orquestacion: el despliegue del servicio de reservas ------------
    seccion(5, "Orquestacion: tres copias del servicio de reservas")
    print("      reservas.yaml (analisis; no se despliega, no hay cluster):")
    for linea in orquestacion.yaml_texto().splitlines():
        print(f"        {linea}")
    valido = orquestacion.es_yaml_valido()
    print(f"\n      YAML valido: {'si' if valido else 'no comprobado (falta PyYAML)'}")
    print("\n      Analisis del manifiesto:")
    for pregunta, respuesta in orquestacion.respuestas():
        print(f"        {pregunta}:")
        for trozo in textwrap.wrap(respuesta, 86):
            print(f"          {trozo}")


# ================================================================= gráficos ===
def graficos():
    from analisis import graficos as g
    g.ejecutar()


# ================================================================== pruebas ===
def pruebas():
    try:
        import pytest
    except ImportError:
        print("  Falta pytest. Instálalo con:  pip install -r requirements.txt")
        return
    pytest.main([str(RAIZ / "tests"), "-v", "-p", "no:cacheprovider"])


# ===================================================================== menú ===
# Cada opción es (texto, acción, ¿necesita C/Linux?). La acción es una función,
# o una lista de opciones: en ese caso se abre como submenú.
MODULO1 = [
    ("Procesos en C: fork, exec y wait (Linux/WSL)", m1_fork_exec, True),
    ("Hilos: el mismo trámite con y sin hilos", m1_hilos, False),
    ("Planificación: FCFS, SJF, Round Robin, Prioridad", m1_planificacion, False),
]

OPCIONES = [
    ("Módulo 1 · Procesos, hilos y planificación", MODULO1, False),
    ("Módulo 2 · Sincronización: mutex, productor-consumidor, interbloqueo", m2_sincronizacion, False),
    ("Módulo 3 · Memoria: asignación contigua, MMU y reemplazo", m3_memoria, False),
    ("Módulo 4 · E/S y archivos: DMA, búfer, spooling y permisos", m4_es_archivos, False),
    ("Módulo 5 · Seguridad: contraseñas, control de acceso, cifrado y firewall", m5_seguridad, False),
    ("Módulo 6 · Distribuidos: RPC, latidos, quórum y MapReduce", m6_distribuidos, False),
    ("Gráficos de todos los módulos", graficos, False),
    ("Pruebas automáticas (pytest)", pruebas, False),
]


def menu(titulo, opciones, salida):
    """Muestra las opciones, ejecuta la elegida y repite hasta que se elige 0."""
    disponibles = [op for op in opciones if HAY_C or not op[2]]
    ocultas = len(disponibles) < len(opciones)
    while True:
        print(f"\n{'=' * 70}\n  {titulo}\n{'=' * 70}")
        for numero, (texto, _, _) in enumerate(disponibles, start=1):
            print(f"  {numero}. {texto}")
        print(f"  0. {salida}")
        if ocultas:
            print("\n  (Las opciones en C solo aparecen en Linux o WSL)")

        eleccion = input("\nElige una opción: ").strip()
        if eleccion == "0":
            return
        if not eleccion.isdigit() or not 1 <= int(eleccion) <= len(disponibles):
            print(f"  '{eleccion}' no es una opción válida. Escribe un número del 0 al {len(disponibles)}.")
            continue

        texto, accion, _ = disponibles[int(eleccion) - 1]
        if isinstance(accion, list):                # submenú: al salir vuelve aquí
            menu(texto, accion, "Volver al menú principal")
            continue

        print(f"\n{'#' * 70}\n#  {texto}\n{'#' * 70}\n")
        try:
            accion()
        except KeyboardInterrupt:
            print("\n  Interrumpido.")
        except Exception as error:              # un módulo que falla no cierra el menú
            print(f"\n  Error: {type(error).__name__}: {error}")
        input("\nPulsa Enter para volver al menú...")


if __name__ == "__main__":
    try:
        menu("SO-Sim · Hotel Las Estrellas", OPCIONES, "Salir")
        print("Hasta luego.")
    except (KeyboardInterrupt, EOFError):
        print("\nHasta luego.")
