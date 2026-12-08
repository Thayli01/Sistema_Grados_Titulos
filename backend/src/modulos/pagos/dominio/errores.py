"""Errores del módulo de pagos."""
from enum import Enum

from compartido.dominio.errores import ReglaDeNegocioError


class MotivoPago(Enum):
    """Razón por la que un recibo no sirve. Permite a la interfaz mostrar el mensaje correcto."""
    MONTO_INCORRECTO = "monto incorrecto"
    YA_USADO = "recibo ya usado"
    CONCEPTO_INCORRECTO = "concepto incorrecto"
    TITULAR_DISTINTO = "titular distinto"
    NO_VERIFICADO = "recibo no verificado"


class PagoInvalidoError(ReglaDeNegocioError):
    """Regla de negocio de pagos incumplida, con el motivo exacto."""

    def __init__(self, motivo: MotivoPago, mensaje: str) -> None:
        super().__init__(mensaje)
        self.motivo = motivo
