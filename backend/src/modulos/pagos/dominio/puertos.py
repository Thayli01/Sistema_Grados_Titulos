"""Puertos del módulo pagos: los contratos que el mundo exterior debe cumplir (viven en el dominio).

Por qué existe:
    El dominio y los casos de uso necesitan hablar con la caja, con una pasarela
    y con una base de datos, pero NO deben saber cuáles son. Aquí se declara
    "qué se necesita"; en infraestructura/ se escribe "cómo se hace" (adaptadores).

Protocol: un adaptador cumple el puerto si tiene esos métodos; no necesita
heredar de nada. Cambiar de adaptador no toca el caso de uso.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol

from modulos.pagos.dominio.orden_de_pago import OrdenDePago
from modulos.pagos.dominio.recibo import Recibo


class ServicioDePagosNoDisponible(Exception):
    """El verificador o la pasarela no respondió (caída, red, tiempo agotado)."""


@dataclass(frozen=True)
class DatosPagoExterno:
    """Lo que la caja (u otro sistema) dice haber registrado de un pago."""
    numero: str
    monto: Decimal
    titular_id: str
    fecha_pago: date


@dataclass(frozen=True)
class ConfirmacionDePago:
    """Aviso de la pasarela: la orden se pagó o falló."""
    orden_id: str
    pagado: bool
    numero_operacion: str
    fecha_pago: date


class VerificadorPagos(Protocol):
    def consultar(self, numero: str) -> DatosPagoExterno | None:
        """Devuelve el pago registrado, o None si no existe.
        Lanza ServicioDePagosNoDisponible si no pudo consultar."""


class PasarelaDePago(Protocol):
    def iniciar_pago(self, orden: OrdenDePago) -> str:
        """Registra la orden en la pasarela y devuelve dónde debe pagar el usuario."""


class RepositorioRecibos(Protocol):
    def guardar(self, recibo: Recibo) -> None: ...
    def obtener(self, numero: str) -> Recibo | None: ...


class RepositorioOrdenes(Protocol):
    def guardar(self, orden: OrdenDePago) -> None: ...
    def obtener(self, id: str) -> OrdenDePago | None: ...
