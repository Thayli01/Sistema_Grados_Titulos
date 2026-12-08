"""Adaptador simulado de VerificadorPagos: una "caja" de mentira para demo y pruebas.

`disponible = False` imita una caída del servicio.
"""
from typing import Iterable

from modulos.pagos.dominio.puertos import DatosPagoExterno, ServicioDePagosNoDisponible


class VerificadorSimulado:
    def __init__(self, pagos: Iterable[DatosPagoExterno] = ()) -> None:
        self._pagos = {p.numero.strip().upper(): p for p in pagos}
        self.disponible = True

    def consultar(self, numero: str) -> DatosPagoExterno | None:
        if not self.disponible:
            raise ServicioDePagosNoDisponible("El servicio de pagos simulado está caído.")
        return self._pagos.get((numero or "").strip().upper())
