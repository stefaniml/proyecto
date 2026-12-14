# Simulador de Sistemas Operativos

Caso aplicado: **Hotel Las Estrellas** · SW407 Sistemas Operativos · UNI

El mostrador de recepción es la CPU y cada solicitud de un huésped es un
proceso. Sobre esa analogía se construyen los seis módulos del curso.

## Instalación

```
pip install -r requirements.txt        (matplotlib y pytest)
```

Python 3.11 o más nuevo. La parte en C (`fork`, `exec`, `wait`) necesita Linux
o WSL con `gcc` o `clang`; en Windows no aparece en el menú y no hace falta
ningún compilador.

## Cómo ejecutar

Todo se hace desde el menú:

```
python main.py          Windows
python3 main.py         Linux / WSL
```

```
1. Módulo 1 · Procesos, hilos y planificación   → abre un submenú:
      1. Procesos en C: fork, exec y wait (Linux/WSL)
      2. Hilos: el mismo trámite con y sin hilos
      3. Planificación: FCFS, SJF, Round Robin, Prioridad
      0. Volver al menú principal
2. Módulo 2 · Sincronización: mutex, productor-consumidor, interbloqueo
3. Módulo 3 · Memoria: asignación contigua, MMU y reemplazo
4. Módulo 4 · E/S y archivos: DMA, interrupciones, búfer, spooling y permisos
5. Módulo 5 · Seguridad: contraseñas, control de acceso, cifrado y firewall
6. Módulo 6 · Distribuidos: RPC, latidos, quórum, MapReduce y orquestación
7. Gráficos de todos los módulos
8. Pruebas automáticas (pytest)
0. Salir
```

Se escribe el número de una opción; al terminar, Enter vuelve al menú. En
Windows el submenú del Módulo 1 no muestra la opción en C, así que hilos y
planificación pasan a ser la 1 y la 2.

- **Procesos en C:** se compilan solos con `gcc` o `clang` la primera vez (o si
  cambia el código) y usan la jornada corta.
- **Planificación:** usa la jornada corta y solo pide el quantum de Round Robin
  (con Enter, 4).

Las salidas (bitácoras, métricas, figuras) quedan en `resultados/` con el
prefijo de su módulo (`m1_…`). Los gráficos se dibujan con los datos de la
última ejecución de cada parte.

## Módulo 4 — Entrada/salida y sistema de archivos

**E/S (Semana 9).** El POS del banco es un aparato mucho más lento que el
mostrador. Lo que cambia entre los tres métodos no es lo que tarda el aparato,
sino cuánto mostrador se gasta en atenderlo. Para 4 096 bytes:

| Método | CPU | % de la transferencia | Avisos |
|---|---|---|---|
| Sondeo (votación) | 40 960 µs | 100 % | 0 |
| Interrupciones | 22 528 µs | 55 % | 4 096 |
| DMA | 25 µs | 0,06 % | 1 |

El DMA cuesta lo mismo con 4 KB que con 64 KB: solo se prepara una vez y avisa
al final.

**Interrupciones contra votación.** El banco avisa cada 0,5 s durante 3 s:
llegan los 6 avisos previstos de las dos maneras, pero con espera activa el
mostrador hace unos 30 millones de consultas y no atiende a nadie, mientras
que con `SIGALRM` registra ~2 700 huéspedes sin una sola consulta. Esta parte
usa señales: requiere Linux o WSL y el menú la adapta en Windows.

**Búfer y spooling.** Con 8 boletas, imprimir 12 ms y revisar 5 ms: 136 ms sin
búfer y 101 ms con doble búfer. El búfer no acelera la impresora, evita que el
mostrador se quede parado. Con tres recepcionistas imprimiendo a la vez y sin
cola, las líneas de las tres boletas salen mezcladas y ninguna sirve; con la
cola del spool salen las tres enteras.

**Archivos (Semana 10).** Tres roles y tres archivos del hotel. La matriz de
acceso se lee por columna (ACL) o por fila (capacidades), y al traducirla a
Linux da `tarifas.csv` 640, `reservas.csv` 660 y `caja.log` 400.

En el archivador del sótano, las gavetas que hay que abrir para llegar a la
parte *k* de un expediente: contigua 1, enlazada *k*, indexada siempre 2. Con
8 gavetas libres pero el mayor tramo seguido de 5, un expediente de 6 gavetas
contiguas no entra: eso es fragmentación externa.

## Módulo 5 — Seguridad y control de acceso

**Contraseñas (Semana 11).** No se guarda la contraseña, se guarda una huella
PBKDF2 con una sal distinta por usuario. Dos recepcionistas con la misma clave
quedan con huellas distintas, y tres fallos seguidos bloquean la cuenta.

**Fuerza bruta.** A 10⁹ intentos por segundo, 8 minúsculas caen en 3,5 minutos
y 12 minúsculas aguantan 3 años. Partiendo de 8 minúsculas, añadir cuatro
caracteres multiplica el trabajo por 456 976; ampliar a 95 símbolos, solo por
31 768. Pesa más la longitud que la variedad.

**Autenticación contra autorización.** Son dos preguntas seguidas: quién eres
—la contraseña— y qué puedes hacer —la matriz de acceso, que es la misma del
Módulo 4, no una nueva—. El hotel usa RBAC: los permisos cuelgan del puesto,
así que ascender a alguien es cambiar su rol, sin tocar ningún archivo. Todo
intento denegado queda en la bitácora.

**Cifrado.** Cifrar esconde el contenido, firmar demuestra que nadie lo tocó y
el hash lo hace detectable. El cifrador es **didáctico**, escrito con la
biblioteca estándar para ver el mecanismo: no sirve para datos reales, eso es
GPG o AES.

**Firewall.** Lista ordenada de reglas: gana la primera que coincide y lo que
no coincide con ninguna cae en la política por defecto. Con `DROP` por defecto
solo pasa lo listado; una regla permisiva arriba deja sin efecto a la
restrictiva de abajo.

**Virtualización (Semana 12).** Comparación conceptual máquina virtual contra
contenedor y qué conviene para cada servicio del hotel.

## Módulo 6 — Sistemas distribuidos

La cadena tiene tres sedes —Miraflores, Callao y Surco— y cada una su
servidor. Lo que cambia respecto de todo lo anterior es que entre ellas hay
una red, y la red se cae, se demora y pierde mensajes.

**RPC.** Una llamada remota se escribe igual que una local, y ahí está la
trampa: puede fallar de tres maneras que no son lo mismo. Si la central
responde que no quedan suites, es un **error de aplicación** y el sistema
funciona bien. Si responde que el método no existe, es un **error de
protocolo**. Si no responde nada, es un **fallo de red**, y entonces no se
sabe si el pedido llegó o no: reintentar podría duplicar la reserva.

**Latidos.** La central no puede distinguir «Callao se apagó» de «la red está
lenta»: en las dos no llega nada. Por eso la caída no se detecta, se supone.
Con timeout de 4 s se declara caída a Surco, que solo tuvo un bache de red de
5 s; con 6 y 8 s no hay falsa alarma, pero se tarda más en ver la caída real
de Callao. No hay valor correcto, hay un intercambio.

**Quórum.** La tarifa está copiada en N = 5 servidores. Si los W que reciben
el cambio y los R que se consultan suman más que N, es imposible que no se
pisen en al menos uno, y ese trae el dato nuevo. La simulación recorre todas
las combinaciones y confirma que `R + W > N` es exactamente la frontera: en
cuanto se cumple, las lecturas viejas caen a cero.

**MapReduce.** Cada sede procesa sus propias ventas donde están y solo manda
los pares ya resumidos. Mover el cálculo cuesta menos que mover los datos.

**Orquestación.** El servicio de reservas se declara en un Deployment con
tres réplicas, una por sede. Un manifiesto no describe pasos, describe el
estado deseado: si un pod muere o cae el nodo donde corría, el orquestador
levanta otro hasta volver a tres, y `kubectl scale deployment reservas
--replicas=6` cambia ese número sin tocar el archivo. Es análisis, no
despliegue: el entorno del curso no tiene clúster, así que el programa solo
comprueba que el YAML es válido y responde las cuatro preguntas de la
práctica.

## Pruebas

Opción **8** del menú, o desde la terminal:

```
python -m pytest tests -v
```

| Archivo | Qué comprueba |
|---|---|
| `tests/test_modulo1.py` | Planificación: los promedios de la jornada corta coinciden con los calculados a mano; SJF tiene la menor espera y Round Robin la menor respuesta; no se pierde ninguna solicitud; las métricas se reconstruyen desde la bitácora. Hilos: con hilos las tareas van a la vez. Procesos: un hijo por solicitud, cada uno con su PID y atendidos en paralelo (solo en Linux/WSL; en Windows aparece como *skipped*). |
| `tests/test_modulo2.py` | Sin mutex la misma habitación se entrega más de una vez; con mutex, exactamente una. El armario no pierde ni duplica sábanas y nunca pasa de su capacidad. Sin orden hay interbloqueo; con asignación asimétrica, 20 rondas seguidas sin bloqueo. |
| `tests/test_modulo6.py` | RPC: una llamada remota devuelve lo mismo que la local y falla de tres maneras distintas (aplicación, protocolo, red). Latidos: con timeout 4 s se declara caída una sede que seguía viva; con 6 y 8, no. Quórum: R+W>N coincide exactamente con tener cero lecturas viejas. MapReduce: el total no depende del orden de las sedes. Orquestación: el YAML se relee igual que el manifiesto y la orden de escalado lleva el nombre y el número. |
| `tests/test_modulo5.py` | Sin sal dos usuarios con la misma clave se delatan; con sal, no, y la contraseña no queda guardada. Tres fallos seguidos bloquean la cuenta. Autenticar no es autorizar: se entra y aun así no se puede. RBAC: cambiar de puesto cambia los permisos. Cifrado: la clave equivocada y el archivo alterado se detectan. Firewall: gana la primera regla que coincide y lo no listado cae en la política. |
| `tests/test_modulo4.py` | E/S: sondeo, interrupciones y DMA cuestan los microsegundos de la práctica, y el DMA no depende del tamaño. Interrupciones: 6 avisos con 0 consultas frente a ~30 millones con votación, y solo la primera deja trabajar al mostrador. Doble búfer: 136 ms sin búfer y 101 ms con él, y el cuello de botella cambia de lado. Spooling: sin cola ninguna boleta sale entera, con cola salen las tres. Permisos: la matriz del hotel da los modos 640, 660 y 400. Archivador: lecturas por método, fragmentación interna y externa, y la cadena FAT. |
| `tests/test_modulo3.py` | Anomalía de Belady: con la cadena clásica FIFO pasa de 9 fallos con 3 marcos a 10 con 4, y LRU y Óptimo nunca empeoran al añadir marcos. La MMU traduce tres direcciones calculadas a mano; una página fuera de la tabla es un fallo de página. Fragmentación externa: sobra sitio pero el grupo no entra. FIFO, LRU y Óptimo dan los fallos contados a mano, y Óptimo ≤ LRU ≤ FIFO. |

## Estructura

```
main.py                     menú principal; cada opción es una línea en OPCIONES
core/                       lo compartido por todos los módulos
  modelos.py                FichaHuesped (PCB) · EventoBitacora · EstadoProceso
  cargador.py               lee un escenario JSON
  bitacora.py · reloj.py    registro de eventos y tiempo lógico
  metricas.py               espera, respuesta y retorno promedio
escenarios/                 entradas: jornada_corta.json · jornada_dia.json · tareas.json
analisis/graficos.py        gráficos de TODOS los módulos, con un mismo estilo
modulo1_procesos/           Módulo 1 — procesos, hilos y planificación
  procesos_c/               fork, exec y wait en C (Linux/WSL)
    padre_mostrador.c       el padre: fork() y wait()
    hijo_atender.c          el programa que cada hijo carga con exec()
  hilos/hilos.py            threading: crear, arrancar (start) y esperar (join)
  planificacion/            FCFS, SJF, Round Robin y Prioridad
    planificador.py         motor común: cola de listos, quantum, métricas
    fcfs.py · sjf.py · round_robin.py · prioridad.py
modulo2_sincronizacion/     Módulo 2 — registro, limpieza, interbloqueo
modulo3_memoria/            Módulo 3 — contigua/ y paginacion/
modulo6_distribuidos/       Módulo 6 — las tres sedes de la cadena
  sedes.py                  catálogo y ventas de Miraflores, Callao y Surco
  orquestacion.py           el Deployment del servicio de reservas (análisis)
  rpc.py                    servidor XML-RPC de la central y sus clientes
  latidos.py                detección de caídas por timeout
  quorum.py                 réplicas, W, R y la regla R+W>N
  mapreduce.py              map, shuffle y reduce del cierre de caja
modulo5_seguridad/          Módulo 5 — seguridad y control de acceso
  autenticacion.py          hash, sal, PBKDF2 y bloqueo por intentos
  fuerza_bruta.py           cuánto aguanta una contraseña
  acceso.py                 sesión, autorización (RBAC) y bitácora
  cifrado.py                cifrar, descifrar, sellar y resumir (didáctico)
  firewall.py               reglas ordenadas y política por defecto
  virtualizacion.py         máquina virtual contra contenedor (semana 12)
modulo4_es_archivos/        Módulo 4 — es/ y archivos/
  es/dispositivos.py        sondeo, interrupciones y DMA: coste de CPU
  es/interrupciones.py      SIGALRM contra espera activa (solo Linux)
  es/buffer.py              sin búfer contra doble búfer
  es/spooling.py            cola de impresión con hilos
  archivos/permisos.py      matriz de acceso, ACL, capacidades y modo octal
  archivos/asignacion.py    contigua, enlazada, indexada, FAT y fragmentación
tests/                      pruebas con pytest
resultados/                 salidas generadas (no se versionan)
```

## Módulo 1 — Procesos, hilos y planificación

**Planificación (Semana 4).** Las cuatro políticas corren sobre la misma
jornada. Resultados con la jornada corta (5 solicitudes, quantum 4), verificados
a mano en las pruebas:

| Algoritmo           | Espera | Respuesta | Retorno |
|---------------------|--------|-----------|---------|
| FCFS                | 8.20   | 8.20      | 13.20   |
| SJF                 | 5.80   | 5.80      | 10.80   |
| Round Robin (q = 4) | 10.60  | 4.80      | 15.60   |
| Prioridad           | 10.40  | 10.40     | 15.40   |

Cada política deja su bitácora, y las pruebas comprueban que inicio y fin de
cada solicitud se pueden **reconstruir solo desde la bitácora**.

**Hilos (Semana 3).** Cronometra el mismo trámite sin hilos y con un hilo por
tarea. Las tareas de cada trámite están en `escenarios/tareas.json`.

**fork / exec / wait (Semana 3, C).** El mostrador lee la misma jornada JSON,
crea un proceso por solicitud con `fork()`, cada hijo carga `./hijo_atender` con
`exec()` y el padre los recoge con `wait()`. Al final compara la jornada en
paralelo con lo que habría durado uno tras otro (~0.9 s frente a ~2.5 s con la
jornada corta).
