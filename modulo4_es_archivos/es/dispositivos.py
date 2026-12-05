"""Módulo 4 · Semana 9 — Entrada/salida: sondeo, interrupciones y DMA.

El mostrador necesita datos de aparatos mucho más lentos que él: el verificador
de tarjetas del banco, la impresora de boletas, el lector de documentos. Hay
tres maneras de esperarlos y cuestan muy distinto:

  SONDEO (votación)  el recepcionista se queda mirando el aparato hasta que
                     acaba. No puede atender a nadie más mientras tanto.
  INTERRUPCIONES     el aparato avisa cada vez que tiene un dato listo. El
                     recepcionista va, lo copia y vuelve a lo suyo.
  DMA                el aparato escribe solo y avisa UNA sola vez, al final.

Lo que se mide no es cuánto tarda el aparato —eso no cambia, es el mismo
aparato— sino cuánto tiempo de mostrador se gasta en atenderlo.

Los tiempos son los de la práctica dirigida de la semana 9: valores supuestos
con fines didácticos, no de un hardware concreto.
"""

BYTE_DISPOSITIVO = 10.0       # us que tarda el aparato en entregar un byte
COPIAR_BYTE = 0.5             # us que le cuesta al mostrador copiar un byte
ATENDER_INTERRUPCION = 5.0    # us que cuesta atender un aviso
PREPARAR_DMA = 20.0           # us que cuesta programar la transferencia

METODOS = ("sondeo", "interrupciones", "dma")

NOMBRE = {
    "sondeo": "Sondeo (votación)",
    "interrupciones": "Interrupciones",
    "dma": "DMA",
}

EN_EL_HOTEL = {
    "sondeo": "se queda mirando el POS hasta que suelta el voucher",
    "interrupciones": "el POS pita con cada dato y el recepcionista va",
    "dma": "el POS lo hace solo y avisa una vez, al final",
}


def cpu_us(metodo, n):
    """Microsegundos de mostrador gastados en transferir n bytes."""
    if metodo == "sondeo":
        # SE QUEDA MIRANDO: paga todo el tiempo del aparato
        return n * BYTE_DISPOSITIVO
    if metodo == "interrupciones":
        # UN AVISO POR BYTE: atenderlo y copiarlo
        return n * (ATENDER_INTERRUPCION + COPIAR_BYTE)
    if metodo == "dma":
        # SOLO PREPARA Y RECIBE UN AVISO AL FINAL, sea cual sea el tamaño
        return PREPARAR_DMA + ATENDER_INTERRUPCION
    raise ValueError(f"método de E/S desconocido: {metodo}")


def transferencia_us(n):
    """Lo que tarda el aparato. No depende del método: es el mismo aparato."""
    return n * BYTE_DISPOSITIVO


def porcentaje_cpu(metodo, n):
    """Qué parte de la transferencia se le va al mostrador en atenderla."""
    return 100.0 * cpu_us(metodo, n) / transferencia_us(n)


def avisos(metodo, n):
    """Cuántas interrupciones genera la transferencia."""
    return {"sondeo": 0, "interrupciones": n, "dma": 1}[metodo]


def comparar(n):
    """Los tres métodos sobre la misma transferencia de n bytes."""
    return {m: {"cpu_us": cpu_us(m, n),
                "porcentaje": porcentaje_cpu(m, n),
                "avisos": avisos(m, n)} for m in METODOS}
