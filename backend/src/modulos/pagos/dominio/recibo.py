"""Entidad Recibo: ciclo de vida de un pago presentado como requisito (spec 004).

Estados:  DECLARADO -> VERIFICADO -> USADO
          DECLARADO -> RECHAZADO (con motivo)

Por qué existe:
    Concentra las reglas antifraude: monto del TUPA, un solo uso, concepto y
    titular correctos, y que un recibo sin verificar no habilite ningún trámite.

Qué NO hace:
    No sabe si el pago existe en caja: eso lo decide quien llama a verificar()
    (una persona o un adaptador), y esta entidad solo registra el resultado.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from enum import Enum

from compartido.dominio.errores import ReglaDeNegocioError
from modulos.pagos.dominio.concepto_pago import ConceptoPago
from modulos.pagos.dominio.errores import MotivoPago, PagoInvalidoError
from modulos.pagos.dominio.tarifario import Tarifario


class EstadoRecibo(Enum):
    DECLARADO = "declarado"
    VERIFICADO = "verificado"
    RECHAZADO = "rechazado"
    USADO = "usado"


def _texto_obligatorio(valor: str, nombre: str) -> str:
    limpio = (valor or "").strip()
    if not limpio:
        raise ReglaDeNegocioError(f"El campo '{nombre}' es obligatorio.")
    return limpio


class Recibo:
    def __init__(self, numero, concepto, monto, fecha_pago, titular_id, comprobante) -> None:
        # Constructor "privado" por convención: se usa declarar(), que valida.
        self._numero = numero
        self._concepto = concepto
        self._monto = monto
        self._fecha_pago = fecha_pago
        self._titular_id = titular_id
        self._comprobante = comprobante
        self._estado = EstadoRecibo.DECLARADO
        self._motivo_de_rechazo: str | None = None
        self._verificado_por: str | None = None
        self._expediente_id: str | None = None

    @classmethod
    def declarar(
        cls,
        numero: str,
        concepto: ConceptoPago,
        monto: Decimal,
        fecha_pago: date,
        titular_id: str,
        comprobante: str,
        tarifario: Tarifario,
    ) -> Recibo:
        # Normalización: "  rc-000123 " y "RC-000123" son el mismo recibo.
        numero = _texto_obligatorio(numero, "número").upper()
        titular_id = _texto_obligatorio(titular_id, "titular")
        comprobante = _texto_obligatorio(comprobante, "comprobante")
        if monto <= 0:
            raise ReglaDeNegocioError("El monto debe ser mayor que cero.")
        esperado = tarifario.monto_de(concepto)
        if monto != esperado:
            raise PagoInvalidoError(
                MotivoPago.MONTO_INCORRECTO,
                f"El monto {monto} no coincide con el TUPA ({esperado}).",
            )
        return cls(numero, concepto, monto, fecha_pago, titular_id, comprobante)

    # --- consulta (solo lectura) -----------------------------------------
    numero = property(lambda self: self._numero)
    concepto = property(lambda self: self._concepto)
    monto = property(lambda self: self._monto)
    fecha_pago = property(lambda self: self._fecha_pago)
    titular_id = property(lambda self: self._titular_id)
    comprobante = property(lambda self: self._comprobante)
    estado = property(lambda self: self._estado)
    motivo_de_rechazo = property(lambda self: self._motivo_de_rechazo)
    verificado_por = property(lambda self: self._verificado_por)
    expediente_id = property(lambda self: self._expediente_id)

    # --- comportamiento ---------------------------------------------------
    def verificar(self, usuario_id: str) -> None:
        self._exigir_declarado("verificar")
        self._estado = EstadoRecibo.VERIFICADO
        self._verificado_por = usuario_id

    def rechazar(self, usuario_id: str, motivo: str) -> None:
        self._exigir_declarado("rechazar")
        self._motivo_de_rechazo = _texto_obligatorio(motivo, "motivo")
        self._verificado_por = usuario_id
        self._estado = EstadoRecibo.RECHAZADO

    def usar(self, expediente_id: str, concepto_requerido: ConceptoPago, solicitante_id: str) -> None:
        # El orden importa: primero lo más grave (ya usado), luego el estado,
        # y recién después concepto y titular. Un intento fallido no cambia nada.
        if self._estado == EstadoRecibo.USADO:
            raise PagoInvalidoError(MotivoPago.YA_USADO, "El recibo ya fue usado en otro trámite.")
        if self._estado != EstadoRecibo.VERIFICADO:
            raise PagoInvalidoError(MotivoPago.NO_VERIFICADO, "El recibo aún no está verificado.")
        if self._concepto != concepto_requerido:
            raise PagoInvalidoError(
                MotivoPago.CONCEPTO_INCORRECTO,
                f"El recibo es por '{self._concepto.value}', no por '{concepto_requerido.value}'.",
            )
        if self._titular_id != solicitante_id:
            raise PagoInvalidoError(MotivoPago.TITULAR_DISTINTO, "El recibo es de otra persona.")
        self._estado = EstadoRecibo.USADO
        self._expediente_id = expediente_id

    def _exigir_declarado(self, accion: str) -> None:
        if self._estado != EstadoRecibo.DECLARADO:
            raise ReglaDeNegocioError(
                f"No se puede {accion} un recibo en estado {self._estado.value}."
            )
