"""Casos de uso de pagos: orquestan el dominio usando los puertos.

Un caso de uso no contiene reglas del reglamento (eso es del dominio) ni sabe
de bases de datos o pasarelas (eso es de los adaptadores). Solo coordina.
"""
from __future__ import annotations

from enum import Enum
from uuid import uuid4

from compartido.dominio.errores import ReglaDeNegocioError
from modulos.pagos.dominio.puertos import (
    ConfirmacionDePago,
    PasarelaDePago,
    RepositorioOrdenes,
    RepositorioRecibos,
    ServicioDePagosNoDisponible,
    VerificadorPagos,
)
from modulos.pagos.dominio.concepto_pago import ConceptoPago
from modulos.pagos.dominio.orden_de_pago import EstadoOrden, OrdenDePago
from modulos.pagos.dominio.recibo import Recibo
from modulos.pagos.dominio.tarifario import Tarifario

USUARIO_PASARELA = "pasarela"


class ResultadoVerificacion(Enum):
    VERIFICADO = "verificado"
    NO_ENCONTRADO = "no figura en caja"
    DATOS_NO_COINCIDEN = "los datos no coinciden con caja"
    NO_DISPONIBLE = "servicio no disponible"


class VerificarRecibo:
    """Contrasta un recibo DECLARADO con la fuente de verdad (caja u otra)."""

    def __init__(self, recibos: RepositorioRecibos, verificador: VerificadorPagos) -> None:
        self._recibos = recibos
        self._verificador = verificador

    def ejecutar(self, numero: str, usuario_id: str) -> ResultadoVerificacion:
        numero = (numero or "").strip().upper()
        recibo = self._recibos.obtener(numero)
        if recibo is None:
            raise ReglaDeNegocioError(f"No existe el recibo {numero}.")

        try:
            en_caja = self._verificador.consultar(numero)
        except ServicioDePagosNoDisponible:
            return ResultadoVerificacion.NO_DISPONIBLE  # el recibo no se toca

        if en_caja is None:
            return ResultadoVerificacion.NO_ENCONTRADO
        if en_caja.monto != recibo.monto or en_caja.titular_id != recibo.titular_id:
            return ResultadoVerificacion.DATOS_NO_COINCIDEN

        recibo.verificar(usuario_id)
        self._recibos.guardar(recibo)
        return ResultadoVerificacion.VERIFICADO


class IniciarPagoEnLinea:
    """Crea una orden con el monto del TUPA y se la entrega a la pasarela."""

    def __init__(self, pasarela: PasarelaDePago, ordenes: RepositorioOrdenes, tarifario: Tarifario) -> None:
        self._pasarela = pasarela
        self._ordenes = ordenes
        self._tarifario = tarifario

    def ejecutar(self, concepto: ConceptoPago, titular_id: str) -> OrdenDePago:
        monto = self._tarifario.monto_de(concepto)  # falla si el TUPA no lo tiene
        orden = OrdenDePago.crear(str(uuid4()), concepto, monto, titular_id)
        # Se guarda ANTES de avisar a la pasarela: si la confirmación llega muy
        # rápido, la orden ya existe.
        self._ordenes.guardar(orden)
        self._pasarela.iniciar_pago(orden)
        return orden


class ProcesarConfirmacion:
    """Procesa el aviso de la pasarela. Es idempotente: repetirlo no duplica nada."""

    def __init__(self, ordenes: RepositorioOrdenes, recibos: RepositorioRecibos, tarifario: Tarifario) -> None:
        self._ordenes = ordenes
        self._recibos = recibos
        self._tarifario = tarifario

    def ejecutar(self, confirmacion: ConfirmacionDePago) -> Recibo | None:
        orden = self._ordenes.obtener(confirmacion.orden_id)
        if orden is None:
            raise ReglaDeNegocioError(f"No existe la orden {confirmacion.orden_id}.")

        if orden.estado == EstadoOrden.PAGADA:  # aviso repetido
            return self._recibos.obtener(orden.recibo_numero)
        if orden.estado == EstadoOrden.FALLIDA:
            if confirmacion.pagado:
                raise ReglaDeNegocioError("La orden ya fue marcada como fallida.")
            return None

        if not confirmacion.pagado:
            orden.marcar_fallida()
            self._ordenes.guardar(orden)
            return None

        recibo = Recibo.declarar(
            numero=confirmacion.numero_operacion,
            concepto=orden.concepto,
            monto=orden.monto,
            fecha_pago=confirmacion.fecha_pago,
            titular_id=orden.titular_id,
            comprobante=f"pasarela:{confirmacion.numero_operacion}",
            tarifario=self._tarifario,
        )
        recibo.verificar(USUARIO_PASARELA)  # la pasarela ya confirmó: nace verificado
        self._recibos.guardar(recibo)
        orden.marcar_pagada(recibo.numero)
        self._ordenes.guardar(orden)
        return recibo
