"""Adaptador simulado de PasarelaDePago, para la demo y las pruebas.

La universidad usa Izipay, pero no hay credenciales. Cuando existan, se escribe
un `PasarelaIzipay` que cumpla el mismo puerto y se elige por configuración.
"""
from modulos.pagos.dominio.orden_de_pago import OrdenDePago


class PasarelaSimulada:
    def __init__(self) -> None:
        self.ordenes_recibidas: dict[str, OrdenDePago] = {}

    def iniciar_pago(self, orden: OrdenDePago) -> str:
        self.ordenes_recibidas[orden.id] = orden
        return f"simulada://pagar/{orden.id}"
