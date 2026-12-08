"""Pruebas de la entidad Recibo (spec 004, escenarios E-01 a E-11).

El tarifario de las pruebas usa montos inventados: los montos reales del TUPA
son datos del catálogo y se cargan desde afuera, no están en el código.
"""
from datetime import date
from decimal import Decimal

import pytest

from compartido.dominio.errores import ReglaDeNegocioError
from modulos.pagos.dominio.concepto_pago import ConceptoPago as C
from modulos.pagos.dominio.errores import MotivoPago as M
from modulos.pagos.dominio.errores import PagoInvalidoError
from modulos.pagos.dominio.recibo import EstadoRecibo as E
from modulos.pagos.dominio.recibo import Recibo
from modulos.pagos.dominio.tarifario import Tarifario

TARIFARIO = Tarifario({
    C.DERECHO_GRADO_BACHILLER: Decimal("100.00"),
    C.DERECHO_SUSTENTACION: Decimal("200.00"),
})
FECHA = date(2026, 6, 1)


def declarar(**cambios) -> Recibo:
    datos = dict(
        numero="000123",
        concepto=C.DERECHO_SUSTENTACION,
        monto=Decimal("200.00"),
        fecha_pago=FECHA,
        titular_id="alumno-1",
        comprobante="archivo-001",
        tarifario=TARIFARIO,
    )
    datos.update(cambios)
    return Recibo.declarar(**datos)


def verificado() -> Recibo:
    r = declarar()
    r.verificar(usuario_id="secretaria-1")
    return r


# --- E-01 / E-02: declarar (RP-01) -----------------------------------------

def test_e01_declarar_un_recibo_valido_lo_deja_declarado():
    r = declarar()
    assert r.estado == E.DECLARADO
    assert r.numero == "000123"
    assert r.concepto == C.DERECHO_SUSTENTACION
    assert r.titular_id == "alumno-1"


@pytest.mark.parametrize("campo, valor", [
    ("numero", ""),
    ("numero", "   "),
    ("titular_id", ""),
    ("comprobante", ""),
    ("monto", Decimal("0")),
    ("monto", Decimal("-5")),
])
def test_e02_datos_incompletos_se_rechazan(campo, valor):
    with pytest.raises(ReglaDeNegocioError):
        declarar(**{campo: valor})


def test_el_numero_se_normaliza_sin_espacios_y_en_mayusculas():
    assert declarar(numero="  rc-000123 ").numero == "RC-000123"


# --- E-06: el monto debe ser el del TUPA (RP-02) ---------------------------

@pytest.mark.parametrize("monto", [Decimal("199.99"), Decimal("250.00")])
def test_e06_monto_distinto_al_tupa_se_rechaza(monto):
    with pytest.raises(PagoInvalidoError) as error:
        declarar(monto=monto)
    assert error.value.motivo == M.MONTO_INCORRECTO


def test_concepto_sin_monto_en_el_tarifario_se_rechaza():
    with pytest.raises(ReglaDeNegocioError):
        declarar(concepto=C.DERECHO_TITULO, monto=Decimal("50"))


# --- E-03 / E-04 / E-05: verificar y rechazar (RP-06, RP-07) ---------------

def test_e03_verificar_un_recibo_declarado():
    r = declarar()
    r.verificar(usuario_id="secretaria-1")
    assert r.estado == E.VERIFICADO


def test_e04_rechazar_con_motivo_deja_el_motivo_visible():
    r = declarar()
    r.rechazar(usuario_id="secretaria-1", motivo="No figura en caja")
    assert r.estado == E.RECHAZADO
    assert r.motivo_de_rechazo == "No figura en caja"


@pytest.mark.parametrize("motivo", ["", "   "])
def test_e05_rechazar_sin_motivo_se_rechaza(motivo):
    r = declarar()
    with pytest.raises(ReglaDeNegocioError):
        r.rechazar(usuario_id="secretaria-1", motivo=motivo)
    assert r.estado == E.DECLARADO


def test_un_recibo_verificado_no_se_puede_verificar_de_nuevo():
    r = verificado()
    with pytest.raises(ReglaDeNegocioError):
        r.verificar(usuario_id="secretaria-1")


def test_un_recibo_verificado_no_se_puede_rechazar():
    r = verificado()
    with pytest.raises(ReglaDeNegocioError):
        r.rechazar(usuario_id="secretaria-1", motivo="Error")


def test_un_recibo_rechazado_no_se_puede_verificar():
    r = declarar()
    r.rechazar(usuario_id="secretaria-1", motivo="No figura en caja")
    with pytest.raises(ReglaDeNegocioError):
        r.verificar(usuario_id="secretaria-1")


# --- E-10 / E-11: usar el recibo (RP-03 a RP-06) ---------------------------

def test_e11_uso_correcto_deja_el_recibo_usado_y_asociado_al_expediente():
    r = verificado()
    r.usar(expediente_id="exp-1", concepto_requerido=C.DERECHO_SUSTENTACION, solicitante_id="alumno-1")
    assert r.estado == E.USADO
    assert r.expediente_id == "exp-1"


def test_e10_un_recibo_declarado_no_sirve_para_avanzar():
    r = declarar()
    with pytest.raises(PagoInvalidoError) as error:
        r.usar(expediente_id="exp-1", concepto_requerido=C.DERECHO_SUSTENTACION, solicitante_id="alumno-1")
    assert error.value.motivo == M.NO_VERIFICADO
    assert r.estado == E.DECLARADO


def test_un_recibo_rechazado_no_sirve_para_avanzar():
    r = declarar()
    r.rechazar(usuario_id="secretaria-1", motivo="No figura en caja")
    with pytest.raises(PagoInvalidoError) as error:
        r.usar(expediente_id="exp-1", concepto_requerido=C.DERECHO_SUSTENTACION, solicitante_id="alumno-1")
    assert error.value.motivo == M.NO_VERIFICADO


def test_e07_un_recibo_ya_usado_no_se_puede_usar_en_otro_expediente():
    r = verificado()
    r.usar(expediente_id="exp-A", concepto_requerido=C.DERECHO_SUSTENTACION, solicitante_id="alumno-1")
    with pytest.raises(PagoInvalidoError) as error:
        r.usar(expediente_id="exp-B", concepto_requerido=C.DERECHO_SUSTENTACION, solicitante_id="alumno-1")
    assert error.value.motivo == M.YA_USADO
    assert r.expediente_id == "exp-A"


def test_e08_concepto_equivocado_se_rechaza():
    r = verificado()
    with pytest.raises(PagoInvalidoError) as error:
        r.usar(expediente_id="exp-1", concepto_requerido=C.DERECHO_GRADO_BACHILLER, solicitante_id="alumno-1")
    assert error.value.motivo == M.CONCEPTO_INCORRECTO
    assert r.estado == E.VERIFICADO  # un intento fallido no consume el recibo


def test_e09_titular_distinto_se_rechaza():
    r = verificado()
    with pytest.raises(PagoInvalidoError) as error:
        r.usar(expediente_id="exp-1", concepto_requerido=C.DERECHO_SUSTENTACION, solicitante_id="alumno-2")
    assert error.value.motivo == M.TITULAR_DISTINTO
    assert r.estado == E.VERIFICADO


def test_el_error_de_pago_es_una_regla_de_negocio():
    # Así la API futura lo convierte en HTTP 422 sin tratarlo aparte.
    assert issubclass(PagoInvalidoError, ReglaDeNegocioError)
