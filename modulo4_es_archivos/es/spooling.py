"""Módulo 4 · Semana 9 — Spooling: la única impresora del mostrador.

Tres recepcionistas terminan un check-in a la vez y los tres mandan su boleta
a la única impresora del hotel. Una boleta son varias líneas.

  SIN COLA   los tres escriben directo sobre el papel. Como la impresora va
             línea por línea, las líneas de las tres boletas salen mezcladas
             y ninguna sirve.
  CON COLA   cada recepcionista deja su boleta en la bandeja y se va a seguir
             atendiendo. La impresora toma UNA boleta, la imprime entera, y
             recién entonces agarra la siguiente.

Ojo con la diferencia respecto al Módulo 2: ahí el problema era que dos manos
tocaran el mismo dato y se arreglaba con un mutex. Aquí el dato no se corrompe
—cada línea se escribe bien—, lo que pasa es que la impresora NO SE PUEDE
COMPARTIR: solo sirve si hace un trabajo completo de principio a fin. Por eso
la solución no es un candado por línea, es una COLA POR TRABAJO. Eso es el
spool.

Lo que medimos: cuántas boletas salieron enteras y cuántos cortes hubo.
"""
import queue
import threading
import time

LINEAS = ("--- HOTEL LAS ESTRELLAS ---", "Huésped: {quien}",
          "Habitación {hab} · 1 noche", "Total: S/ {total}.00")


class Impresora:
    def __init__(self, con_cola: bool):
        self.con_cola = con_cola
        self.papel = []                      # lo que sale impreso, línea a línea
        self.bandeja = queue.Queue()         # el spool: trabajos esperando turno

    def _imprimir(self, boleta, lineas):
        """Saca una boleta línea por línea. La impresora es lenta."""
        for linea in lineas:
            self.papel.append((boleta, linea))
            time.sleep(0.01)                 # LO QUE TARDA cada línea

    def _recepcionista(self, boleta, lineas, barrera):
        barrera.wait()                       # que los tres terminen a la vez
        if self.con_cola:
            # DEJA EL TRABAJO EN LA BANDEJA y se va a seguir atendiendo
            self.bandeja.put((boleta, lineas))
        else:
            # SE PELEA POR EL PAPEL con los otros dos
            self._imprimir(boleta, lineas)

    def simular(self, recepcionistas: int = 3) -> dict:
        self.papel.clear()
        trabajos = [(i, [l.format(quien=f"huésped {i + 1}", hab=300 + i, total=180 + i * 20)
                         for l in LINEAS]) for i in range(recepcionistas)]

        barrera = threading.Barrier(recepcionistas)
        hilos = [threading.Thread(target=self._recepcionista, args=(b, l, barrera))
                 for b, l in trabajos]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join()

        if self.con_cola:
            # LA IMPRESORA ATIENDE DE UNO EN UNO, en el orden de la bandeja
            while not self.bandeja.empty():
                boleta, lineas = self.bandeja.get()
                self._imprimir(boleta, lineas)

        return {
            "recepcionistas": recepcionistas,
            "lineas_impresas": len(self.papel),
            "boletas_intactas": self._intactas(recepcionistas),
            "cortes": self._cortes(),
            "con_cola": self.con_cola,
        }

    # --------------------------------------------------------- revisión ---
    def _intactas(self, total):
        """Una boleta está intacta si sus líneas salieron seguidas."""
        salidas = [b for b, _ in self.papel]
        intactas = 0
        for boleta in range(total):
            posiciones = [i for i, b in enumerate(salidas) if b == boleta]
            if posiciones and posiciones[-1] - posiciones[0] == len(posiciones) - 1:
                intactas += 1
        return intactas

    def _cortes(self):
        """Veces que el papel pasó de una boleta a otra. Con cola son n-1."""
        salidas = [b for b, _ in self.papel]
        return sum(1 for a, b in zip(salidas, salidas[1:]) if a != b)

    def ticket(self, ancho=46):
        """El papel tal como sale, para mostrarlo en pantalla."""
        return [f"[boleta {b}] {linea}"[:ancho] for b, linea in self.papel]
