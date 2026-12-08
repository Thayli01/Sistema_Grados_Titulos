"""Pruebas de la verificación de recibos con un puerto (spec 004, E-03, E-12 y E-16).

Idea hexagonal: el caso de uso VerificarRecibo solo conoce el PUERTO
`VerificadorPagos` (un contrato). Los ADAPTADORES (simulado, caja, Izipay a futuro)
se enchufan desde afuera. Aquí se prueba con dos adaptadores distintos para
demostrar que el caso de uso no cambia.
"""
from datetime import date
from decimal import Decimal

import pytest

from compartido.dominio.errores import ReglaDeNegocioError
from modulos.pagos.aplicacion.casos_de_uso import ResultadoVerificacion as R
from modulos.pagos.aplicacion.casos_de_uso import VerificarRecibo
from modulos.pagos.dominio.puertos import DatosPagoExterno, ServicioDePagosNoDisponible
from modulos.pagos.dominio.concepto_pago import ConceptoPago as C
from modulos.pagos.dominio.recibo import EstadoRecibo as E
from modulos.pagos.dominio.recibo import Recibo
from modulos.pagos.dominio.tarifario import Tarifario
from modulos.pagos.infraestructura.repositorios_en_memoria import RepositorioRecibosEnMemoria
from modulos.pagos.infraestructura.verificador_simulado import VerificadorSimulado

TARIFARIO = Tarifario({C.DERECHO_SUSTENTACION: Decimal("200.00")})
FECHA = date(2026, 6, 1)
EN_CAJA = DatosPagoExterno(numero="000123", monto=Decimal("200.00"), titular_id="alumno-1", fecha_pago=FECHA)


class VerificadorDePrueba:
    """Otro adaptador, escrito aquí mismo: cumple el puerto sin heredar de nada."""

    def __init__(self, respuesta):
        self._respuesta = respuesta

    def consultar(self, numero):
        if isinstance(self._respuesta, Exception):
            raise self._respuesta
        return self._respuesta


def repositorio_con_recibo_declarado() -> RepositorioRecibosEnMemoria:
    repo = RepositorioRecibosEnMemoria()
    repo.guardar(Recibo.declarar(
        numero="000123", concepto=C.DERECHO_SUSTENTACION, monto=Decimal("200.00"),
        fecha_pago=FECHA, titular_id="alumno-1", comprobante="archivo-001", tarifario=TARIFARIO,
    ))
    return repo


def verificar(verificador, repo=None, numero="000123"):
    repo = repo or repositorio_con_recibo_declarado()
    resultado = VerificarRecibo(repo, verificador).ejecutar(numero, usuario_id="secretaria-1")
    return resultado, repo.obtener(numero)


# --- E-03: el recibo existe y coincide --------------------------------------

def test_e03_recibo_que_figura_en_caja_queda_verificado():
    resultado, recibo = verificar(VerificadorSimulado([EN_CAJA]))
    assert resultado == R.VERIFICADO
    assert recibo.estado == E.VERIFICADO
    assert recibo.verificado_por == "secretaria-1"


def test_el_numero_se_busca_normalizado():
    repo = repositorio_con_recibo_declarado()
    resultado = VerificarRecibo(repo, VerificadorSimulado([EN_CAJA])).ejecutar("  000123 ", "secretaria-1")
    assert resultado == R.VERIFICADO


# --- RP-08: no coincide o no existe -----------------------------------------

def test_recibo_que_no_figura_en_caja_no_se_verifica():
    resultado, recibo = verificar(VerificadorSimulado([]))
    assert resultado == R.NO_ENCONTRADO
    assert recibo.estado == E.DECLARADO


@pytest.mark.parametrize("distinto", [
    DatosPagoExterno("000123", Decimal("150.00"), "alumno-1", FECHA),   # otro monto
    DatosPagoExterno("000123", Decimal("200.00"), "alumno-2", FECHA),   # otro titular
])
def test_datos_que_no_coinciden_con_caja_no_verifican(distinto):
    resultado, recibo = verificar(VerificadorSimulado([distinto]))
    assert resultado == R.DATOS_NO_COINCIDEN
    assert recibo.estado == E.DECLARADO


def test_verificar_un_recibo_que_no_esta_registrado_se_rechaza():
    repo = RepositorioRecibosEnMemoria()
    with pytest.raises(ReglaDeNegocioError):
        VerificarRecibo(repo, VerificadorSimulado([EN_CAJA])).ejecutar("999", "secretaria-1")


# --- E-12: el verificador no responde (RP-09) -------------------------------

def test_e12_verificador_caido_da_no_disponible_y_no_cambia_el_recibo():
    verificador = VerificadorSimulado([EN_CAJA])
    verificador.disponible = False
    resultado, recibo = verificar(verificador)
    assert resultado == R.NO_DISPONIBLE
    assert recibo.estado == E.DECLARADO


def test_e12_al_volver_el_servicio_se_puede_verificar():
    verificador = VerificadorSimulado([EN_CAJA])
    repo = repositorio_con_recibo_declarado()
    verificador.disponible = False
    caso = VerificarRecibo(repo, verificador)
    assert caso.ejecutar("000123", "secretaria-1") == R.NO_DISPONIBLE
    verificador.disponible = True
    assert caso.ejecutar("000123", "secretaria-1") == R.VERIFICADO


# --- E-16: el caso de uso no depende del adaptador --------------------------

@pytest.mark.parametrize("verificador, esperado", [
    (VerificadorSimulado([EN_CAJA]), R.VERIFICADO),
    (VerificadorDePrueba(EN_CAJA), R.VERIFICADO),
    (VerificadorSimulado([]), R.NO_ENCONTRADO),
    (VerificadorDePrueba(None), R.NO_ENCONTRADO),
    (VerificadorDePrueba(ServicioDePagosNoDisponible("caída")), R.NO_DISPONIBLE),
])
def test_e16_cualquier_adaptador_que_cumpla_el_puerto_da_el_mismo_comportamiento(verificador, esperado):
    resultado, _ = verificar(verificador)
    assert resultado == esperado
