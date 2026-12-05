"""Módulo 4 · Semana 10 — El archivador del sótano: cómo se guarda un expediente.

El hotel guarda el expediente de cada huésped en el archivador del sótano, que
tiene gavetas numeradas. Un expediente largo no entra en una sola gaveta, así
que hay que repartirlo. Hay tres maneras, y lo que las distingue es cuántas
gavetas hay que abrir para llegar a la parte k del expediente:

  CONTIGUA    todo seguido, de la gaveta 7 a la 11. Para la parte k se va
              directo: UNA gaveta. Rapidísimo, pero hace falta un hueco
              seguido lo bastante grande, y con el tiempo dejan de existir.
  ENLAZADA    cada gaveta dice en cuál sigue. Para la parte k hay que abrir
              las k anteriores. Nunca falla por falta de hueco seguido, pero
              leer el final es lento.
  INDEXADA    una gaveta índice con la lista de dónde está cada parte. Para
              la parte k: abrir el índice y abrir la gaveta. Siempre DOS.

La FAT es la tabla de la asignación enlazada sacada afuera, a un solo sitio:
en vez de que cada gaveta diga cuál sigue, hay una tabla central que lo dice.

FRAGMENTACIÓN INTERNA: un expediente de 10 KB ocupa 3 gavetas de 4 KB; en la
última sobra sitio que no puede usar nadie más. Es espacio desperdiciado
DENTRO de la gaveta.

FRAGMENTACIÓN EXTERNA: hay 8 gavetas libres, pero repartidas; si un expediente
necesita 6 seguidas, no entra. Espacio libre que no sirve porque está disperso.

Los tamaños son los de la práctica dirigida de la semana 10.
"""

TAMANO_BLOQUE = 4096      # bytes que entran en una gaveta
TAMANO_PUNTERO = 4        # bytes que ocupa anotar un número de gaveta
METODOS = ("contigua", "enlazada", "indexada")

# El archivador: 16 gavetas. None = libre.
ARCHIVADOR = ["E1", "E1", None, "E2", None, None, "E3", "E3",
              "E3", None, None, None, None, None, "E4", "E4"]

# La FAT de ejemplo de la práctica: 4 -> 7 -> 2 -> fin.
FAT = {4: 7, 7: 2, 2: "FIN", 9: "FIN"}


def lecturas(metodo: str, k: int) -> int:
    """Gavetas que hay que abrir para llegar a la parte k del expediente."""
    if metodo == "contigua":
        # SE VA DIRECTO: inicio + k, una cuenta y listo
        return 1
    if metodo == "enlazada":
        # HAY QUE SEGUIR LA CADENA desde el principio
        return k
    if metodo == "indexada":
        # EL ÍNDICE Y LA GAVETA: siempre dos, no importa dónde esté
        return 2
    raise ValueError(f"método de asignación desconocido: {metodo}")


def bloques_y_fragmentacion(tamano_bytes: int, tamano_bloque: int = TAMANO_BLOQUE):
    """Gavetas que ocupa un expediente y bytes que se desperdician en la última."""
    bloques = -(-tamano_bytes // tamano_bloque)        # división hacia arriba
    # LO QUE SOBRA EN LA ÚLTIMA GAVETA no lo puede usar nadie más
    desperdicio = bloques * tamano_bloque - tamano_bytes
    return bloques, desperdicio


def huecos(archivador=None):
    """Tramos de gavetas libres seguidas: (dónde empieza, cuántas)."""
    archivador = ARCHIVADOR if archivador is None else archivador
    tramos, inicio = [], None
    for i, gaveta in enumerate(archivador):
        if gaveta is None and inicio is None:
            inicio = i
        elif gaveta is not None and inicio is not None:
            tramos.append((inicio, i - inicio))
            inicio = None
    if inicio is not None:
        tramos.append((inicio, len(archivador) - inicio))
    return tramos


def libres(archivador=None) -> int:
    """Gavetas libres en total, estén donde estén."""
    return sum(longitud for _, longitud in huecos(archivador))


def mayor_hueco(archivador=None) -> int:
    """El tramo seguido más grande. Es el expediente contiguo más grande que entra."""
    return max((longitud for _, longitud in huecos(archivador)), default=0)


def entra_contiguo(n: int, archivador=None) -> bool:
    """¿Entra un expediente de n gavetas seguidas?"""
    return mayor_hueco(archivador) >= n


def fragmentacion_externa(n: int, archivador=None) -> int:
    """Gavetas libres que NO sirven porque están dispersas."""
    total = libres(archivador)
    # HAY SITIO DE SOBRA pero no seguido: eso es fragmentación externa
    if total >= n and mayor_hueco(archivador) < n:
        return total
    return 0


def cadena(fat: dict, inicio: int) -> list:
    """Recorre la FAT desde una gaveta hasta el final."""
    recorrido, actual = [], inicio
    while actual != "FIN":
        if actual in recorrido:
            raise ValueError(f"la FAT tiene un ciclo en la gaveta {actual}")
        recorrido.append(actual)
        if actual not in fat:
            raise KeyError(f"la gaveta {actual} no está en la FAT")
        actual = fat[actual]
    return recorrido


def punteros_por_bloque(tamano_bloque: int = TAMANO_BLOQUE,
                        tamano_puntero: int = TAMANO_PUNTERO) -> int:
    """Cuántas gavetas puede listar una sola gaveta índice."""
    return tamano_bloque // tamano_puntero


def tamano_maximo_indexado(tamano_bloque: int = TAMANO_BLOQUE,
                           tamano_puntero: int = TAMANO_PUNTERO) -> int:
    """Expediente más grande con UN solo índice: punteros x tamaño de gaveta."""
    return punteros_por_bloque(tamano_bloque, tamano_puntero) * tamano_bloque


def entradas_fat(tamano_disco: int, tamano_bloque: int = TAMANO_BLOQUE):
    """Entradas de la FAT de un disco y lo que ocupa esa tabla."""
    entradas = tamano_disco // tamano_bloque
    return entradas, entradas * TAMANO_PUNTERO


def comparar(k: int) -> dict:
    """Los tres métodos para llegar a la misma parte del expediente."""
    return {m: lecturas(m, k) for m in METODOS}
