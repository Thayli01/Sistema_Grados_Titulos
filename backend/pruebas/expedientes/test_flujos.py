"""Pruebas de la ESTRUCTURA de los flujos (tablas de estados).

No prueban un caso concreto: prueban que las tablas están bien formadas, para que
un error de tipeo al editarlas (un estado mal escrito, una salida olvidada) salte aquí.
"""
import pytest

from modulos.expedientes.dominio.estado_expediente import EstadoExpediente as E
from modulos.expedientes.dominio.flujos import FLUJOS
from modulos.expedientes.dominio.tipo_expediente import TipoExpediente as T


def alcanzables(flujo):
    """Estados a los que se puede llegar desde el inicial (recorrido en anchura)."""
    vistos, pendientes = {flujo.inicial}, [flujo.inicial]
    while pendientes:
        for destino in flujo.destinos_desde(pendientes.pop()):
            if destino not in vistos:
                vistos.add(destino)
                pendientes.append(destino)
    return vistos


@pytest.mark.parametrize("tipo", list(T))
def test_todo_estado_usado_como_destino_tiene_su_propia_fila(tipo):
    flujo = FLUJOS[tipo]
    destinos = {d for ds in flujo.transiciones.values() for d in ds}
    assert destinos <= set(flujo.transiciones), "hay un destino sin fila en la tabla"


@pytest.mark.parametrize("tipo", list(T))
def test_el_estado_inicial_existe_en_la_tabla(tipo):
    assert FLUJOS[tipo].inicial in FLUJOS[tipo].transiciones


@pytest.mark.parametrize("tipo", list(T))
def test_todos_los_estados_del_flujo_son_alcanzables_desde_el_inicial(tipo):
    flujo = FLUJOS[tipo]
    assert alcanzables(flujo) == flujo.estados(), "hay estados huérfanos que nunca se pueden alcanzar"


@pytest.mark.parametrize("tipo", list(T))
def test_los_estados_finales_no_tienen_salida(tipo):
    flujo = FLUJOS[tipo]
    for final in flujo.finales:
        assert flujo.destinos_desde(final) == frozenset()


@pytest.mark.parametrize("tipo", list(T))
def test_desde_el_inicio_se_puede_llegar_a_un_estado_final(tipo):
    flujo = FLUJOS[tipo]
    assert alcanzables(flujo) & flujo.finales


def test_el_unico_estado_sin_salida_que_no_es_final_es_tsp_desaprobada():
    # Es el vacío del reglamento: el Art. 45 no regula el TSP desaprobado.
    # Si alguien agrega otro callejón sin salida por error, esta prueba falla.
    callejones = []
    for tipo, flujo in FLUJOS.items():
        for estado in flujo.estados():
            if estado not in flujo.finales and not flujo.destinos_desde(estado):
                callejones.append((tipo, estado))
    assert callejones == [(T.TITULO_TSP, E.DESAPROBADA)]


def test_todos_los_estados_del_catalogo_se_usan_en_algun_flujo():
    usados = set().union(*(flujo.estados() for flujo in FLUJOS.values()))
    assert usados == set(E), "hay estados definidos que ningún flujo usa"


def test_el_bachiller_no_usa_estados_de_titulo():
    estados_de_titulo = {E.TRAMITE_DE_TITULO, E.SUSTENTACION_PROGRAMADA, E.TESIS_APROBADA, E.SIN_EFECTO}
    assert not (FLUJOS[T.BACHILLER].estados() & estados_de_titulo)
