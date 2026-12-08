"""Pruebas del pago en línea con pasarela (spec 004, E-13 a E-15).

La pasarela es un PUERTO. En la demo se usa PasarelaSimulada; la universidad
usa Izipay, cuyo adaptador queda como evolución futura (sin credenciales hoy).
"""
from datetime import date
from decimal import Decimal

import pytest

from compartido.dominio.errores import ReglaDeNegocioError
from modulos.pagos.aplicacion.casos_de_uso import IniciarPagoEnLinea, ProcesarConfirmacion
from modulos.pagos.dominio.puertos import ConfirmacionDePago
from modulos.pagos.dominio.concepto_pago import ConceptoPago as C
from modulos.pagos.dominio.orden_de_pago import EstadoOrden as EO
from modulos.pagos.dominio.recibo import EstadoRecibo as E
from modulos.pagos.dominio.tarifario import Tarifario
from modulos.pagos.infraestructura.pasarela_simulada import PasarelaSimulada
from modulos.pagos.infraestructura.repositorios_en_memoria import (
    RepositorioOrdenesEnMemoria,
    RepositorioRecibosEnMemoria,
)

TARIFARIO = Tarifario({C.DERECHO_SUSTENTACION: Decimal("200.00")})
FECHA = date(2026, 6, 1)


class Escenario:
    """Arma el sistema con adaptadores simulados y deja iniciar/confirmar pagos."""

    def __init__(self):
        self.pasarela = PasarelaSimulada()
        self.ordenes = RepositorioOrdenesEnMemoria()
        self.recibos = RepositorioRecibosEnMemoria()
        self.iniciar = IniciarPagoEnLinea(self.pasarela, self.ordenes, TARIFARIO)
        self.procesar = ProcesarConfirmacion(self.ordenes, self.recibos, TARIFARIO)

    def orden(self):
        return self.iniciar.ejecutar(C.DERECHO_SUSTENTACION, titular_id="alumno-1")

    def confirmar(self, orden, pagado=True, operacion="OP-777"):
        return self.procesar.ejecutar(ConfirmacionDePago(orden.id, pagado, operacion, FECHA))


# --- iniciar un pago ---------------------------------------------------------

def test_iniciar_pago_crea_una_orden_pendiente_con_el_monto_del_tupa():
    e = Escenario()
    orden = e.orden()
    assert orden.estado == EO.PENDIENTE
    assert orden.monto == Decimal("200.00")
    assert orden.titular_id == "alumno-1"
    assert e.ordenes.obtener(orden.id) is not None


def test_iniciar_pago_avisa_a_la_pasarela():
    e = Escenario()
    orden = e.orden()
    assert orden.id in e.pasarela.ordenes_recibidas


def test_iniciar_pago_de_un_concepto_sin_tarifa_se_rechaza():
    e = Escenario()
    with pytest.raises(ReglaDeNegocioError):
        e.iniciar.ejecutar(C.DERECHO_TITULO, titular_id="alumno-1")


# --- E-13: pago confirmado ---------------------------------------------------

def test_e13_pago_confirmado_crea_un_recibo_ya_verificado():
    e = Escenario()
    orden = e.orden()
    recibo = e.confirmar(orden)
    assert recibo.estado == E.VERIFICADO
    assert recibo.numero == "OP-777"
    assert recibo.concepto == C.DERECHO_SUSTENTACION
    assert recibo.monto == Decimal("200.00")
    assert recibo.titular_id == "alumno-1"
    assert e.ordenes.obtener(orden.id).estado == EO.PAGADA


def test_el_recibo_creado_se_puede_usar_en_el_expediente():
    e = Escenario()
    recibo = e.confirmar(e.orden())
    recibo.usar("exp-1", C.DERECHO_SUSTENTACION, "alumno-1")
    assert recibo.estado == E.USADO


# --- E-14: confirmación repetida --------------------------------------------

def test_e14_la_misma_confirmacion_dos_veces_no_crea_otro_recibo():
    e = Escenario()
    orden = e.orden()
    primero = e.confirmar(orden)
    segundo = e.confirmar(orden)
    assert segundo.numero == primero.numero
    assert e.recibos.contar() == 1


def test_e14_la_repeticion_no_reactiva_un_recibo_ya_usado():
    e = Escenario()
    orden = e.orden()
    recibo = e.confirmar(orden)
    recibo.usar("exp-1", C.DERECHO_SUSTENTACION, "alumno-1")
    e.confirmar(orden)
    assert e.recibos.obtener("OP-777").estado == E.USADO


# --- E-15: pago fallido ------------------------------------------------------

def test_e15_pago_fallido_no_crea_recibo_y_marca_la_orden():
    e = Escenario()
    orden = e.orden()
    assert e.confirmar(orden, pagado=False) is None
    assert e.recibos.contar() == 0
    assert e.ordenes.obtener(orden.id).estado == EO.FALLIDA


def test_una_orden_fallida_no_se_convierte_en_pagada_despues():
    e = Escenario()
    orden = e.orden()
    e.confirmar(orden, pagado=False)
    with pytest.raises(ReglaDeNegocioError):
        e.confirmar(orden, pagado=True)
    assert e.recibos.contar() == 0


def test_confirmacion_de_una_orden_desconocida_se_rechaza():
    e = Escenario()
    desconocida = ConfirmacionDePago("orden-inexistente", True, "OP-1", FECHA)
    with pytest.raises(ReglaDeNegocioError):
        e.procesar.ejecutar(desconocida)
