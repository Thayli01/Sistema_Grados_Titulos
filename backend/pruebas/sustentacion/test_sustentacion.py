"""Pruebas de la entidad Sustentacion (spec 003, escenarios E-09 a E-14).

Fechas de 2026, verificadas con CalendarioHabil, sin feriados:
  - Aprobación del trabajo: lunes 1 de junio.
  - 30 días hábiles después: lunes 13 de julio (el día 31 es el 14).
  - 7 días hábiles después del lunes 1 de junio: miércoles 10 de junio.
"""
from datetime import date

import pytest

from compartido.dominio.calendario_habil import CalendarioHabil
from compartido.dominio.errores import ReglaDeNegocioError
from modulos.sustentacion.dominio.calificacion import ResultadoSustentacion
from modulos.sustentacion.dominio.sustentacion import Sustentacion

CAL = CalendarioHabil()
APROBADO_EL = date(2026, 6, 1)
JURADO = ("asesor-1", "jurado-2", "jurado-3")


def conformar() -> Sustentacion:
    return Sustentacion.conformar(JURADO, aprobado_el=APROBADO_EL, calendario=CAL)


def programada() -> Sustentacion:
    s = conformar()
    s.entregar_ejemplares(date(2026, 6, 1))
    s.programar(date(2026, 6, 10))
    return s


# --- RN-S02: el jurado son exactamente 3 (Arts. 36 / 61) -------------------

def test_e14_jurado_de_tres_miembros_se_acepta():
    assert conformar().jurado == JURADO


@pytest.mark.parametrize("jurado", [
    ("a", "b"),                 # 2 miembros
    ("a", "b", "c", "d"),       # 4 miembros
    (),                         # vacío
    ("a", "a", "b"),            # un miembro repetido
])
def test_e14_jurado_de_tamano_incorrecto_se_rechaza(jurado):
    with pytest.raises(ReglaDeNegocioError):
        Sustentacion.conformar(jurado, aprobado_el=APROBADO_EL, calendario=CAL)


# --- RN-S01: máximo 30 días hábiles desde la aprobación (Arts. 28 / 58) ----

def test_e12_en_el_dia_habil_30_se_permite():
    s = conformar()
    s.entregar_ejemplares(date(2026, 6, 1))
    s.programar(date(2026, 7, 13))  # día hábil 30
    assert s.fecha == date(2026, 7, 13)


def test_e12_en_el_dia_habil_31_se_rechaza():
    s = conformar()
    s.entregar_ejemplares(date(2026, 6, 1))
    with pytest.raises(ReglaDeNegocioError):
        s.programar(date(2026, 7, 14))  # día hábil 31


def test_no_se_puede_programar_antes_de_la_aprobacion():
    s = conformar()
    s.entregar_ejemplares(date(2026, 6, 1))
    with pytest.raises(ReglaDeNegocioError):
        s.programar(date(2026, 5, 29))


# --- RN-S03: ejemplares con 7 días hábiles de anticipación (Arts. 38 / 63) -

def test_e13_con_7_dias_habiles_de_anticipacion_se_permite():
    s = conformar()
    s.entregar_ejemplares(date(2026, 6, 1))
    s.programar(date(2026, 6, 10))  # justo 7 días hábiles
    assert s.fecha == date(2026, 6, 10)


def test_e13_con_menos_de_7_dias_habiles_se_rechaza():
    s = conformar()
    s.entregar_ejemplares(date(2026, 6, 1))
    with pytest.raises(ReglaDeNegocioError):
        s.programar(date(2026, 6, 9))  # solo 6 días hábiles


def test_no_se_puede_programar_sin_haber_entregado_ejemplares():
    s = conformar()
    with pytest.raises(ReglaDeNegocioError):
        s.programar(date(2026, 6, 10))


# --- RN-S06: cada miembro califica una vez y debe ser del jurado -----------

def test_e11_quien_no_es_del_jurado_no_puede_calificar():
    s = programada()
    with pytest.raises(ReglaDeNegocioError):
        s.registrar_nota("decano-ajeno", 15)


def test_e10_un_miembro_no_puede_calificar_dos_veces():
    s = programada()
    s.registrar_nota("asesor-1", 15)
    with pytest.raises(ReglaDeNegocioError):
        s.registrar_nota("asesor-1", 18)


def test_no_se_puede_calificar_antes_de_programar():
    s = conformar()
    with pytest.raises(ReglaDeNegocioError):
        s.registrar_nota("asesor-1", 15)


def test_e08_nota_fuera_de_escala_se_rechaza_al_registrar():
    s = programada()
    with pytest.raises(ReglaDeNegocioError):
        s.registrar_nota("asesor-1", 21)


# --- RN-S07 / RN-S08: el resultado necesita las 3 notas --------------------

def test_e09_con_calificaciones_incompletas_no_hay_resultado():
    s = programada()
    s.registrar_nota("asesor-1", 15)
    s.registrar_nota("jurado-2", 15)
    with pytest.raises(ReglaDeNegocioError):
        s.resultado()


def test_resultado_con_las_tres_notas():
    s = programada()
    s.registrar_nota("asesor-1", 14)
    s.registrar_nota("jurado-2", 15)
    s.registrar_nota("jurado-3", 15)
    r = s.resultado()
    assert r.nota_final == 15
    assert r.resultado == ResultadoSustentacion.APROBADO


def test_resultado_con_mencion_honrosa():
    s = programada()
    for miembro, nota in zip(JURADO, (17, 17, 16)):
        s.registrar_nota(miembro, nota)
    assert s.resultado().resultado == ResultadoSustentacion.APROBADO_CON_MENCION_HONROSA


def test_las_notas_expuestas_no_permiten_modificar_la_sustentacion():
    s = programada()
    s.registrar_nota("asesor-1", 15)
    s.notas["asesor-1"] = 0  # intento de alterar desde afuera
    assert s.notas["asesor-1"] == 15
