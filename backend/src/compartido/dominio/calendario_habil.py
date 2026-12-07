"""Calendario de días hábiles (ADR-008).

Por qué existe:
    El reglamento mide casi todos los plazos en DÍAS HÁBILES (5, 7, 15 o 30).
    Calcularlos bien es una regla de negocio, así que vive en el dominio y no
    depende de ningún framework ni de la base de datos.

Convención adoptada (el reglamento no la precisa):
    El día de la recepción NO cuenta. El primer día hábil siguiente es el día 1.
    Ejemplo: recibido un lunes, "5 días hábiles" vence el lunes siguiente.

Qué NO hace:
    No conoce los feriados de la UNSCH: los recibe desde afuera. El administrador
    los cargará más adelante (infraestructura). Aquí solo se aplican.
"""
from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import Iterable

# weekday(): lunes = 0 ... viernes = 4, sábado = 5, domingo = 6
_PRIMER_DIA_NO_LABORAL = 5


class CalendarioHabil:
    """Calcula fechas y distancias contando solo días hábiles."""

    def __init__(self, feriados: Iterable[date] = ()) -> None:
        # frozenset: inmutable y con búsqueda rápida. El calendario no cambia
        # una vez creado; si hay feriados nuevos, se crea otro calendario.
        self._feriados = frozenset(feriados)

    def es_habil(self, dia: date) -> bool:
        """Un día es hábil si es de lunes a viernes y no es feriado."""
        return dia.weekday() < _PRIMER_DIA_NO_LABORAL and dia not in self._feriados

    def sumar_dias_habiles(self, desde: date, dias: int) -> date:
        """Fecha en que vence un plazo de `dias` días hábiles contados desde `desde`.

        Con dias == 0 devuelve `desde` sin moverla.
        """
        if dias < 0:
            raise ValueError("Los días hábiles a sumar no pueden ser negativos.")
        actual = desde
        restantes = dias
        while restantes > 0:
            actual += timedelta(days=1)
            if self.es_habil(actual):
                restantes -= 1
        return actual

    def dias_habiles_entre(self, inicio: date, fin: date) -> int:
        """Días hábiles que hay después de `inicio` hasta `fin` (incluido `fin`).

        Es la operación inversa de sumar_dias_habiles. Si `fin` es anterior a
        `inicio` devuelve un número negativo; sirve para saber cuánto se pasó
        un plazo vencido.
        """
        if fin >= inicio:
            return self._contar(inicio, fin)
        return -self._contar(fin, inicio)

    def _contar(self, anterior: date, posterior: date) -> int:
        total = 0
        dia = anterior
        while dia < posterior:
            dia += timedelta(days=1)
            if self.es_habil(dia):
                total += 1
        return total


def sumar_meses(desde: date, meses: int) -> date:
    """Suma meses de calendario (no días hábiles).

    El reglamento usa meses en dos plazos: 3 meses para una nueva sustentación
    (Art. 45) y 6 meses para que el trámite quede sin efecto (Art. 46).
    Si el día no existe en el mes destino, se usa el último día de ese mes:
    31 de agosto + 6 meses = 28 de febrero (o 29 si el año es bisiesto).
    """
    if meses < 0:
        raise ValueError("Los meses a sumar no pueden ser negativos.")
    total = desde.year * 12 + (desde.month - 1) + meses
    anio, mes_base_cero = divmod(total, 12)
    mes = mes_base_cero + 1
    ultimo_dia = calendar.monthrange(anio, mes)[1]
    return date(anio, mes, min(desde.day, ultimo_dia))
