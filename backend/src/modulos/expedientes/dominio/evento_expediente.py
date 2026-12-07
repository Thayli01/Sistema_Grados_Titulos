"""Evento del historial de un expediente (ADR-006: trazabilidad).

Cada cambio de estado deja un evento que NO se puede modificar (frozen=True).
El estado actual del expediente se deduce del último evento, así que el historial
y el estado nunca pueden contradecirse.

`fecha` es la fecha del acto (por ejemplo, el día que se recibió el dictamen) y es la
que sirve para contar plazos. La hora exacta del registro la agregará la infraestructura
cuando guarde el evento en la base de datos.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from modulos.expedientes.dominio.estado_expediente import EstadoExpediente


@dataclass(frozen=True)
class EventoExpediente:
    estado_anterior: EstadoExpediente | None  # None solo en el evento de creación
    estado_nuevo: EstadoExpediente
    usuario_id: str
    fecha: date
    motivo: str | None = None
