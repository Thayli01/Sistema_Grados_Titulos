"""Repositorios en memoria: adaptadores para pruebas y para la demo.

Más adelante habrá otros que guarden en PostgreSQL; cumplirán los mismos
puertos y nada más tendrá que cambiar.
"""
from modulos.pagos.dominio.orden_de_pago import OrdenDePago
from modulos.pagos.dominio.recibo import Recibo


class RepositorioRecibosEnMemoria:
    def __init__(self) -> None:
        self._recibos: dict[str, Recibo] = {}

    def guardar(self, recibo: Recibo) -> None:
        self._recibos[recibo.numero] = recibo

    def obtener(self, numero: str) -> Recibo | None:
        return self._recibos.get((numero or "").strip().upper())

    def contar(self) -> int:
        return len(self._recibos)


class RepositorioOrdenesEnMemoria:
    def __init__(self) -> None:
        self._ordenes: dict[str, OrdenDePago] = {}

    def guardar(self, orden: OrdenDePago) -> None:
        self._ordenes[orden.id] = orden

    def obtener(self, id: str) -> OrdenDePago | None:
        return self._ordenes.get(id)
