"""Entidad OrdenDePago: un pago en línea iniciado, a la espera de confirmación.

Estados:  PENDIENTE -> PAGADA | FALLIDA
Una orden ya resuelta no cambia de estado: protege contra avisos repetidos.
"""
from __future__ import annotations

from decimal import Decimal
from enum import Enum

from compartido.dominio.errores import ReglaDeNegocioError
from modulos.pagos.dominio.concepto_pago import ConceptoPago


class EstadoOrden(Enum):
    PENDIENTE = "pendiente"
    PAGADA = "pagada"
    FALLIDA = "fallida"


class OrdenDePago:
    def __init__(self, id: str, concepto: ConceptoPago, monto: Decimal, titular_id: str) -> None:
        self._id = id
        self._concepto = concepto
        self._monto = monto
        self._titular_id = titular_id
        self._estado = EstadoOrden.PENDIENTE
        self._recibo_numero: str | None = None

    @classmethod
    def crear(cls, id: str, concepto: ConceptoPago, monto: Decimal, titular_id: str) -> OrdenDePago:
        if not (titular_id or "").strip():
            raise ReglaDeNegocioError("La orden de pago necesita un titular.")
        if monto <= 0:
            raise ReglaDeNegocioError("El monto de la orden debe ser mayor que cero.")
        return cls(id, concepto, monto, titular_id.strip())

    id = property(lambda self: self._id)
    concepto = property(lambda self: self._concepto)
    monto = property(lambda self: self._monto)
    titular_id = property(lambda self: self._titular_id)
    estado = property(lambda self: self._estado)
    recibo_numero = property(lambda self: self._recibo_numero)

    def marcar_pagada(self, recibo_numero: str) -> None:
        self._exigir_pendiente()
        self._estado = EstadoOrden.PAGADA
        self._recibo_numero = recibo_numero

    def marcar_fallida(self) -> None:
        self._exigir_pendiente()
        self._estado = EstadoOrden.FALLIDA

    def _exigir_pendiente(self) -> None:
        if self._estado != EstadoOrden.PENDIENTE:
            raise ReglaDeNegocioError(f"La orden ya está {self._estado.value}.")
