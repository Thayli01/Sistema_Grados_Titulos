"""Tarifario: los montos del TUPA por concepto.

Por qué existe:
    El reglamento dice "recibo de pago según TUPA" pero no fija montos. Los montos
    son datos que cambian y que carga el catálogo; el dominio solo los consulta.
"""
from decimal import Decimal
from typing import Mapping

from compartido.dominio.errores import ReglaDeNegocioError
from modulos.pagos.dominio.concepto_pago import ConceptoPago


class Tarifario:
    def __init__(self, montos: Mapping[ConceptoPago, Decimal]) -> None:
        self._montos = dict(montos)  # copia: nadie la altera desde afuera

    def monto_de(self, concepto: ConceptoPago) -> Decimal:
        if concepto not in self._montos:
            raise ReglaDeNegocioError(f"El tarifario no tiene monto para '{concepto.value}'.")
        return self._montos[concepto]
