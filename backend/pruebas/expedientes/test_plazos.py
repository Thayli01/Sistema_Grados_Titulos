"""Pruebas de la tabla de plazos: cada número se verifica contra su artículo."""
from datetime import date

import pytest

from compartido.dominio.calendario_habil import CalendarioHabil
from modulos.expedientes.dominio.estado_expediente import EstadoExpediente as E
from modulos.expedientes.dominio.flujos import FLUJOS
from modulos.expedientes.dominio.plazos import (
    PLAZOS,
    OrigenPlazo,
    Plazo,
    PlazoCorriendo,
    UnidadPlazo,
    calcular_vencimiento,
    plazos_de,
)
from modulos.expedientes.dominio.tipo_expediente import TipoExpediente as T

DH, M = UnidadPlazo.DIAS_HABILES, UnidadPlazo.MESES

# (tipo, estado, cantidad, unidad, artículo): la lista de plazos tal como la dice el reglamento.
PLAZOS_DEL_REGLAMENTO = [
    (T.BACHILLER, E.EN_ESCUELA, 5, DH, "Art. 11"),
    (T.BACHILLER, E.EN_COMISION, 5, DH, "Art. 11"),
    (T.BACHILLER, E.EN_CONSEJO_FACULTAD, 7, DH, "Art. 12"),
    (T.TITULO_TESIS, E.PROYECTO_PRESENTADO, 7, DH, "Art. 16"),
    (T.TITULO_TESIS, E.PROYECTO_EN_REVISION, 15, DH, "Art. 18"),
    (T.TITULO_TESIS, E.PROYECTO_OBSERVADO, 7, DH, "Art. 19"),
    (T.TITULO_TESIS, E.TESIS_PRESENTADA, 5, DH, "Art. 25"),
    (T.TITULO_TESIS, E.TESIS_EN_REVISION, 15, DH, "Art. 26"),
    (T.TITULO_TESIS, E.TESIS_APROBADA, 30, DH, "Art. 28"),
    (T.TITULO_TESIS, E.SUSTENTADA_CON_OBSERVACIONES, 15, DH, "Art. 44"),
    (T.TITULO_TESIS, E.DESAPROBADA, 3, M, "Art. 45"),
    (T.TITULO_TESIS, E.TRAMITE_DE_TITULO, 30, DH, "Art. 46"),
    (T.TITULO_TESIS, E.TRAMITE_DE_TITULO, 6, M, "Art. 46"),
    (T.TITULO_TESIS, E.EN_COMISION, 5, DH, "Art. 74"),
    (T.TITULO_TSP, E.JURADO_NOMINADO, 5, DH, "Art. 54"),
    (T.TITULO_TSP, E.TRABAJO_EN_REVISION, 15, DH, "Art. 55"),
    (T.TITULO_TSP, E.TRABAJO_APROBADO, 30, DH, "Art. 58"),
    (T.TITULO_TSP, E.SUSTENTADA_CON_OBSERVACIONES, 15, DH, "Art. 69"),
    (T.TITULO_TSP, E.TRAMITE_DE_TITULO, 30, DH, "Art. 71"),
    (T.TITULO_TSP, E.TRAMITE_DE_TITULO, 6, M, "Art. 71"),
    (T.TITULO_TSP, E.EN_COMISION, 5, DH, "Art. 74"),
]


@pytest.mark.parametrize("tipo,estado,cantidad,unidad,articulo", PLAZOS_DEL_REGLAMENTO)
def test_el_plazo_existe_con_el_valor_y_el_articulo_del_reglamento(tipo, estado, cantidad, unidad, articulo):
    assert any(
        p.cantidad == cantidad and p.unidad is unidad and p.articulo == articulo
        for p in plazos_de(tipo, estado)
    )


def test_la_tabla_no_tiene_plazos_que_el_reglamento_no_dice():
    # Si alguien agrega un plazo a la tabla sin agregarlo aquí (con su artículo), esta prueba falla.
    en_tabla = sum(len(plazos) for plazos in PLAZOS.values())
    assert en_tabla == len(PLAZOS_DEL_REGLAMENTO)


@pytest.mark.parametrize("tipo,estado", list(PLAZOS))
def test_cada_plazo_esta_atado_a_un_estado_que_existe_en_el_flujo_de_su_tipo(tipo, estado):
    assert estado in FLUJOS[tipo].estados()


def test_el_total_regulado_del_bachiller_es_de_17_dias_habiles():
    # 5 + 5 + 7 = 17: es la cifra que se usa en la documentación del proceso.
    total = sum(p.cantidad for (tipo, _), plazos in PLAZOS.items() if tipo is T.BACHILLER for p in plazos)
    assert total == 17


def test_el_estado_sin_plazos_devuelve_vacio():
    assert plazos_de(T.TITULO_TSP, E.DESAPROBADA) == ()  # vacío del reglamento
    assert plazos_de(T.TITULO_TESIS, E.TESIS_EN_EJECUCION) == ()  # depende del cronograma de cada tesis


def test_los_plazos_de_tramite_de_titulo_se_cuentan_desde_la_sustentacion():
    for tipo in (T.TITULO_TESIS, T.TITULO_TSP):
        assert all(p.origen is OrigenPlazo.FECHA_DE_SUSTENTACION for p in plazos_de(tipo, E.TRAMITE_DE_TITULO))


# ---------------------------------------------------------------- vencimientos
CAL = CalendarioHabil()
LUNES = date(2026, 3, 2)


def test_vencimiento_en_dias_habiles():
    plazo = Plazo(5, DH, "Art. 11", "x")
    assert calcular_vencimiento(plazo, LUNES, CAL) == date(2026, 3, 9)


def test_vencimiento_en_meses():
    plazo = Plazo(6, M, "Art. 46", "x")
    assert calcular_vencimiento(plazo, date(2026, 8, 31), CAL) == date(2027, 2, 28)


def test_el_dia_del_vencimiento_todavia_esta_en_plazo():
    corriendo = PlazoCorriendo(Plazo(5, DH, "Art. 11", "x"), LUNES, date(2026, 3, 9))
    assert not corriendo.esta_vencido(date(2026, 3, 9))
    assert corriendo.esta_vencido(date(2026, 3, 10))


def test_dias_restantes_es_negativo_si_ya_vencio():
    corriendo = PlazoCorriendo(Plazo(5, DH, "Art. 11", "x"), LUNES, date(2026, 3, 9))
    assert corriendo.dias_habiles_restantes(date(2026, 3, 4), CAL) == 3
    assert corriendo.dias_habiles_restantes(date(2026, 3, 11), CAL) == -2
