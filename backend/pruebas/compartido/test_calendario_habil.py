"""Pruebas del calendario de días hábiles.

Cada prueba se llama como una regla del reglamento o del diseño, para que al
leer la lista de pruebas se lea también la lista de reglas.

Fechas usadas (marzo de 2026), verificadas:
    lunes 2, miércoles 4, viernes 6, sábado 7, lunes 9.
Los feriados de estas pruebas son inventados: solo sirven para comprobar la lógica.
"""
from datetime import date

import pytest

from compartido.dominio.calendario_habil import CalendarioHabil, sumar_meses

LUNES = date(2026, 3, 2)
MIERCOLES = date(2026, 3, 4)
VIERNES = date(2026, 3, 6)
SABADO = date(2026, 3, 7)
DOMINGO = date(2026, 3, 8)
LUNES_SIGUIENTE = date(2026, 3, 9)


@pytest.fixture
def calendario() -> CalendarioHabil:
    return CalendarioHabil()


@pytest.fixture
def calendario_con_feriado() -> CalendarioHabil:
    return CalendarioHabil(feriados=[MIERCOLES])


# ---------- es_habil ----------

def test_lunes_a_viernes_son_habiles(calendario):
    assert calendario.es_habil(LUNES)
    assert calendario.es_habil(VIERNES)


def test_sabado_y_domingo_no_son_habiles(calendario):
    assert not calendario.es_habil(SABADO)
    assert not calendario.es_habil(DOMINGO)


def test_un_feriado_entre_semana_no_es_habil(calendario_con_feriado):
    assert not calendario_con_feriado.es_habil(MIERCOLES)


# ---------- sumar_dias_habiles ----------

def test_cinco_dias_habiles_desde_un_lunes_vencen_el_lunes_siguiente(calendario):
    # Convención: el día de recepción no cuenta.
    assert calendario.sumar_dias_habiles(LUNES, 5) == LUNES_SIGUIENTE


def test_el_fin_de_semana_no_cuenta(calendario):
    # Viernes + 1 día hábil = lunes (sábado y domingo se saltan).
    assert calendario.sumar_dias_habiles(VIERNES, 1) == LUNES_SIGUIENTE


def test_desde_un_dia_no_habil_el_primer_habil_es_el_siguiente(calendario):
    # Recibido un sábado: el día 1 es el lunes.
    assert calendario.sumar_dias_habiles(SABADO, 1) == LUNES_SIGUIENTE


def test_un_feriado_se_salta_y_alarga_el_plazo(calendario, calendario_con_feriado):
    # Lunes + 3 hábiles: sin feriado vence el jueves 5; con feriado el miércoles 4 no cuenta.
    assert calendario.sumar_dias_habiles(LUNES, 3) == date(2026, 3, 5)
    assert calendario_con_feriado.sumar_dias_habiles(LUNES, 3) == VIERNES


def test_cero_dias_devuelve_la_misma_fecha(calendario):
    assert calendario.sumar_dias_habiles(SABADO, 0) == SABADO


def test_no_se_pueden_sumar_dias_negativos(calendario):
    with pytest.raises(ValueError):
        calendario.sumar_dias_habiles(LUNES, -1)


@pytest.mark.parametrize("dias", [1, 5, 7, 15, 30])
def test_los_plazos_del_reglamento_siempre_vencen_en_dia_habil(calendario_con_feriado, dias):
    # 5, 7, 15 y 30 son los plazos en días hábiles del reglamento.
    vence = calendario_con_feriado.sumar_dias_habiles(LUNES, dias)
    assert calendario_con_feriado.es_habil(vence)


# ---------- dias_habiles_entre ----------

def test_entre_un_lunes_y_el_lunes_siguiente_hay_cinco_dias_habiles(calendario):
    assert calendario.dias_habiles_entre(LUNES, LUNES_SIGUIENTE) == 5


def test_entre_la_misma_fecha_hay_cero(calendario):
    assert calendario.dias_habiles_entre(LUNES, LUNES) == 0


def test_si_el_plazo_ya_paso_el_resultado_es_negativo(calendario):
    assert calendario.dias_habiles_entre(LUNES_SIGUIENTE, LUNES) == -5


@pytest.mark.parametrize("dias", [0, 1, 4, 5, 15, 30])
def test_sumar_y_contar_son_operaciones_inversas(calendario_con_feriado, dias):
    # Propiedad: contar los días hasta la fecha de vencimiento devuelve el plazo original.
    vence = calendario_con_feriado.sumar_dias_habiles(LUNES, dias)
    assert calendario_con_feriado.dias_habiles_entre(LUNES, vence) == dias


# ---------- sumar_meses ----------

def test_tres_meses_pasando_de_un_anio_a_otro():
    assert sumar_meses(date(2026, 10, 15), 3) == date(2027, 1, 15)


def test_seis_meses_desde_31_de_agosto_cae_el_28_de_febrero():
    assert sumar_meses(date(2026, 8, 31), 6) == date(2027, 2, 28)


def test_seis_meses_hacia_un_febrero_bisiesto_cae_el_29():
    assert sumar_meses(date(2023, 8, 31), 6) == date(2024, 2, 29)


def test_cero_meses_devuelve_la_misma_fecha():
    assert sumar_meses(date(2026, 5, 20), 0) == date(2026, 5, 20)


def test_no_se_pueden_sumar_meses_negativos():
    with pytest.raises(ValueError):
        sumar_meses(date(2026, 5, 20), -1)
