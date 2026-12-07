"""Pruebas de la calificación de sustentación.

Cada test lleva el código del escenario de specs/003-sustentacion.md (E-xx)
y la regla (RN-Sxx) que comprueba.
"""
import pytest

from compartido.dominio.errores import ReglaDeNegocioError
from modulos.sustentacion.dominio.calificacion import (
    ResultadoSustentacion,
    calcular_nota_final,
    resultado_de,
)

R = ResultadoSustentacion


# --- RN-S07: promedio y redondeo (Arts. 42 / 67) ---------------------------

def test_e01_promedio_con_fraccion_alta_sube():
    assert calcular_nota_final([14, 15, 15]) == 15  # 14,67


def test_e02_promedio_con_fraccion_baja_baja():
    assert calcular_nota_final([13, 12, 12]) == 12  # 12,33


def test_e03_fraccion_exacta_de_medio_sube():
    assert calcular_nota_final([12, 13]) == 13  # 12,5 -> 13 (no 12)


@pytest.mark.parametrize("notas, esperado", [
    ([0, 0, 0], 0),
    ([20, 20, 20], 20),
    ([10, 11, 11], 11),   # 10,67
    ([16, 16, 17], 16),   # 16,33
    ([1, 2], 2),          # 1,5 -> 2
    ([2, 3], 3),          # 2,5 -> 3 (el redondeo de Python daría 2)
])
def test_nota_final_casos_de_borde(notas, esperado):
    assert calcular_nota_final(notas) == esperado


# --- RN-S08: resultado según la nota (Arts. 43 / 68) -----------------------

@pytest.mark.parametrize("nota, esperado", [
    (0, R.DESAPROBADO), (10, R.DESAPROBADO),
    (11, R.APROBADO), (16, R.APROBADO),
    (17, R.APROBADO_CON_MENCION_HONROSA), (19, R.APROBADO_CON_MENCION_HONROSA),
    (20, R.APROBADO_CON_EXCELENCIA),
])
def test_resultado_segun_nota_final(nota, esperado):
    assert resultado_de(nota) == esperado


def test_e04_el_redondeo_puede_cambiar_el_resultado():
    nota = calcular_nota_final([10, 11, 11])  # 10,67
    assert nota == 11
    assert resultado_de(nota) == R.APROBADO


def test_e05_mencion_honrosa():
    nota = calcular_nota_final([17, 17, 16])
    assert nota == 17
    assert resultado_de(nota) == R.APROBADO_CON_MENCION_HONROSA


def test_e06_excelencia():
    nota = calcular_nota_final([19, 20, 20])
    assert nota == 20
    assert resultado_de(nota) == R.APROBADO_CON_EXCELENCIA


def test_e07_desaprobado():
    nota = calcular_nota_final([8, 9, 10])
    assert nota == 9
    assert resultado_de(nota) == R.DESAPROBADO


# --- RN-S06: escala vigesimal entera (Arts. 41 / 66) -----------------------

@pytest.mark.parametrize("nota_invalida", [-1, 21, 100])
def test_e08_nota_fuera_de_escala_se_rechaza(nota_invalida):
    with pytest.raises(ReglaDeNegocioError):
        calcular_nota_final([14, 15, nota_invalida])


def test_nota_no_entera_se_rechaza():  # S1: solo enteros
    with pytest.raises(ReglaDeNegocioError):
        calcular_nota_final([14, 15, 14.5])


def test_sin_notas_se_rechaza():
    with pytest.raises(ReglaDeNegocioError):
        calcular_nota_final([])


def test_resultado_de_nota_fuera_de_escala_se_rechaza():
    with pytest.raises(ReglaDeNegocioError):
        resultado_de(21)
