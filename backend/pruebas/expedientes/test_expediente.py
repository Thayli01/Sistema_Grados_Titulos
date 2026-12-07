"""Pruebas de la entidad Expediente: las reglas del reglamento en acción.

Fechas (2026, verificadas): lunes 1 de junio, lunes 8 de junio. Sin feriados.
Cada prueba lleva en su nombre la regla que comprueba.
"""
from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from compartido.dominio.calendario_habil import CalendarioHabil
from compartido.dominio.errores import ReglaDeNegocioError
from modulos.expedientes.dominio.errores import TransicionInvalidaError
from modulos.expedientes.dominio.estado_expediente import EstadoExpediente as E
from modulos.expedientes.dominio.expediente import MAX_RONDAS_DE_OBSERVACIONES, Expediente
from modulos.expedientes.dominio.tipo_expediente import TipoExpediente as T

HOY = date(2026, 6, 1)
CAL = CalendarioHabil()


def nuevo(tipo: T) -> Expediente:
    return Expediente.crear("exp-1", tipo, solicitante_id="egresado-1", usuario_id="egresado-1", fecha=HOY)


def recorrer(exp: Expediente, *estados: E, fecha: date = HOY) -> None:
    for estado in estados:
        exp.avanzar_a(estado, usuario_id="u", fecha=fecha)


def tesis_hasta_sustentacion_programada() -> Expediente:
    exp = nuevo(T.TITULO_TESIS)
    recorrer(exp, E.JURADO_NOMINADO, E.PROYECTO_EN_REVISION, E.PROYECTO_APROBADO, E.TESIS_EN_EJECUCION,
             E.TESIS_PRESENTADA, E.TESIS_EN_REVISION, E.TESIS_APROBADA, E.SUSTENTACION_PROGRAMADA)
    return exp


def tsp_hasta_sustentacion_programada() -> Expediente:
    exp = nuevo(T.TITULO_TSP)
    recorrer(exp, E.JURADO_NOMINADO, E.TRABAJO_EN_REVISION, E.TRABAJO_APROBADO, E.SUSTENTACION_PROGRAMADA)
    return exp


# ------------------------------------------------------------------ creación
@pytest.mark.parametrize("tipo,inicial", [
    (T.BACHILLER, E.PRESENTADO),
    (T.TITULO_TESIS, E.PROYECTO_PRESENTADO),
    (T.TITULO_TSP, E.TRABAJO_PRESENTADO),
])
def test_cada_tipo_nace_en_el_estado_inicial_de_su_flujo(tipo, inicial):
    assert nuevo(tipo).estado is inicial


def test_al_crear_queda_un_evento_de_creacion_en_el_historial():
    exp = nuevo(T.BACHILLER)
    assert len(exp.historial) == 1
    assert exp.historial[0].estado_anterior is None
    assert exp.historial[0].usuario_id == "egresado-1"


def test_no_se_puede_construir_un_expediente_sin_historial():
    with pytest.raises(ValueError):
        Expediente("x", T.BACHILLER, "s", [])


# -------------------------------------------------------------- transiciones
def test_el_bachiller_recorre_su_flujo_completo_hasta_elevar():
    exp = nuevo(T.BACHILLER)
    recorrer(exp, E.EN_ESCUELA, E.EN_COMISION, E.DICTAMINADO, E.EN_CONSEJO_FACULTAD, E.RESUELTO,
             E.ELEVADO_A_CERTIFICACION)
    assert exp.es_final()
    assert len(exp.historial) == 7


def test_no_se_puede_saltar_etapas():
    exp = nuevo(T.BACHILLER)
    with pytest.raises(TransicionInvalidaError) as error:
        exp.avanzar_a(E.RESUELTO, "u", HOY)
    assert error.value.desde is E.PRESENTADO
    assert E.EN_ESCUELA in error.value.permitidas


def test_un_estado_de_otro_flujo_se_rechaza():
    exp = nuevo(T.BACHILLER)
    with pytest.raises(TransicionInvalidaError):
        exp.avanzar_a(E.PROYECTO_PRESENTADO, "u", HOY)


def test_una_transicion_rechazada_no_deja_rastro_en_el_historial():
    exp = nuevo(T.BACHILLER)
    with pytest.raises(TransicionInvalidaError):
        exp.avanzar_a(E.RESUELTO, "u", HOY)
    assert len(exp.historial) == 1 and exp.estado is E.PRESENTADO


def test_desde_un_estado_final_no_hay_salida():
    exp = nuevo(T.BACHILLER)
    recorrer(exp, E.EN_ESCUELA, E.EN_COMISION, E.DICTAMINADO, E.EN_CONSEJO_FACULTAD, E.RESUELTO,
             E.ELEVADO_A_CERTIFICACION)
    assert exp.transiciones_permitidas() == frozenset()
    assert not exp.requiere_decision_de_la_facultad()  # es final, no es un vacío


def test_el_error_es_una_regla_de_negocio():
    # La capa de presentación atrapa ReglaDeNegocioError y responde 422.
    assert issubclass(TransicionInvalidaError, ReglaDeNegocioError)


def test_bachiller_con_requisitos_incompletos_vuelve_a_la_escuela():
    # SUPUESTO documentado: el Art. 11 no regula el dictamen desfavorable.
    exp = nuevo(T.BACHILLER)
    recorrer(exp, E.EN_ESCUELA, E.EN_COMISION, E.OBSERVADO, E.EN_ESCUELA)
    assert exp.estado is E.EN_ESCUELA


# ----------------------------------------------------- historial y fechas
def test_el_historial_no_se_puede_modificar_desde_afuera():
    exp = nuevo(T.BACHILLER)
    assert isinstance(exp.historial, tuple)
    with pytest.raises(AttributeError):
        exp.historial.append("intruso")  # type: ignore[attr-defined]


def test_un_evento_ya_registrado_no_se_puede_alterar():
    exp = nuevo(T.BACHILLER)
    with pytest.raises(FrozenInstanceError):
        exp.historial[0].usuario_id = "otro"  # type: ignore[misc]


def test_el_estado_actual_sale_del_ultimo_evento():
    exp = nuevo(T.BACHILLER)
    exp.avanzar_a(E.EN_ESCUELA, "secretaria", date(2026, 6, 2), motivo="Llegó de Mesa de Partes")
    assert exp.estado is exp.historial[-1].estado_nuevo is E.EN_ESCUELA
    assert exp.historial[-1].usuario_id == "secretaria"
    assert exp.historial[-1].motivo == "Llegó de Mesa de Partes"
    assert exp.fecha_estado_desde == date(2026, 6, 2)


def test_la_fecha_de_un_cambio_no_puede_ser_anterior_al_ultimo():
    exp = nuevo(T.BACHILLER)
    with pytest.raises(ReglaDeNegocioError):
        exp.avanzar_a(E.EN_ESCUELA, "u", date(2026, 5, 31))
    assert exp.estado is E.PRESENTADO


# ---------------------------------- máximo 2 rondas de observaciones (Arts. 18, 26, 55)
def test_el_jurado_puede_observar_el_proyecto_dos_veces_y_a_la_tercera_solo_aprobar():
    assert MAX_RONDAS_DE_OBSERVACIONES == 2
    exp = nuevo(T.TITULO_TESIS)
    recorrer(exp, E.JURADO_NOMINADO, E.PROYECTO_EN_REVISION)
    assert E.PROYECTO_OBSERVADO in exp.transiciones_permitidas()
    recorrer(exp, E.PROYECTO_OBSERVADO, E.PROYECTO_EN_REVISION)       # 1.ª ronda
    assert E.PROYECTO_OBSERVADO in exp.transiciones_permitidas()
    recorrer(exp, E.PROYECTO_OBSERVADO, E.PROYECTO_EN_REVISION)       # 2.ª ronda
    assert exp.transiciones_permitidas() == frozenset({E.PROYECTO_APROBADO})


def test_la_tercera_observacion_se_rechaza():
    exp = nuevo(T.TITULO_TESIS)
    recorrer(exp, E.JURADO_NOMINADO, E.PROYECTO_EN_REVISION, E.PROYECTO_OBSERVADO, E.PROYECTO_EN_REVISION,
             E.PROYECTO_OBSERVADO, E.PROYECTO_EN_REVISION)
    with pytest.raises(TransicionInvalidaError):
        exp.avanzar_a(E.PROYECTO_OBSERVADO, "u", HOY)


def test_las_rondas_de_la_tesis_son_independientes_de_las_del_proyecto():
    # Cada etapa de revisión tiene sus propias 2 rondas.
    exp = nuevo(T.TITULO_TESIS)
    recorrer(exp, E.JURADO_NOMINADO, E.PROYECTO_EN_REVISION, E.PROYECTO_OBSERVADO, E.PROYECTO_EN_REVISION,
             E.PROYECTO_OBSERVADO, E.PROYECTO_EN_REVISION, E.PROYECTO_APROBADO, E.TESIS_EN_EJECUCION,
             E.TESIS_PRESENTADA, E.TESIS_EN_REVISION)
    assert E.TESIS_OBSERVADA in exp.transiciones_permitidas()


def test_el_tsp_tambien_tiene_maximo_dos_rondas():
    exp = nuevo(T.TITULO_TSP)
    recorrer(exp, E.JURADO_NOMINADO, E.TRABAJO_EN_REVISION, E.TRABAJO_OBSERVADO, E.TRABAJO_EN_REVISION,
             E.TRABAJO_OBSERVADO, E.TRABAJO_EN_REVISION)
    assert exp.transiciones_permitidas() == frozenset({E.TRABAJO_APROBADO})


# ------------------------------------------------ desaprobación de tesis (Art. 45)
def test_primera_desaprobacion_de_tesis_permite_solo_nueva_fecha_para_la_misma_tesis():
    exp = tesis_hasta_sustentacion_programada()
    exp.avanzar_a(E.DESAPROBADA, "u", HOY)
    assert exp.transiciones_permitidas() == frozenset({E.SUSTENTACION_PROGRAMADA})


def test_segunda_desaprobacion_de_tesis_obliga_a_un_nuevo_proyecto():
    exp = tesis_hasta_sustentacion_programada()
    recorrer(exp, E.DESAPROBADA, E.SUSTENTACION_PROGRAMADA, E.DESAPROBADA)
    assert exp.transiciones_permitidas() == frozenset({E.PROYECTO_PRESENTADO})


def test_tras_el_reinicio_el_ciclo_vuelve_a_empezar_con_sus_rondas_y_desaprobaciones():
    exp = tesis_hasta_sustentacion_programada()
    recorrer(exp, E.DESAPROBADA, E.SUSTENTACION_PROGRAMADA, E.DESAPROBADA, E.PROYECTO_PRESENTADO,
             E.JURADO_NOMINADO, E.PROYECTO_EN_REVISION)
    # El proyecto nuevo vuelve a tener sus 2 rondas de observaciones...
    assert E.PROYECTO_OBSERVADO in exp.transiciones_permitidas()
    # ... y, al desaprobar otra vez, la primera vez vuelve a ser "nueva fecha".
    recorrer(exp, E.PROYECTO_APROBADO, E.TESIS_EN_EJECUCION, E.TESIS_PRESENTADA, E.TESIS_EN_REVISION,
             E.TESIS_APROBADA, E.SUSTENTACION_PROGRAMADA, E.DESAPROBADA)
    assert exp.transiciones_permitidas() == frozenset({E.SUSTENTACION_PROGRAMADA})


def test_el_reinicio_no_borra_el_historial():
    exp = tesis_hasta_sustentacion_programada()
    recorrer(exp, E.DESAPROBADA, E.SUSTENTACION_PROGRAMADA, E.DESAPROBADA, E.PROYECTO_PRESENTADO)
    assert any(ev.estado_nuevo is E.DESAPROBADA for ev in exp.historial)  # la trazabilidad se conserva


# ------------------------------------- vacío del reglamento: TSP desaprobado
def test_un_tsp_desaprobado_queda_sin_salida_y_requiere_decision_de_la_facultad():
    exp = tsp_hasta_sustentacion_programada()
    exp.avanzar_a(E.DESAPROBADA, "u", HOY)
    assert exp.transiciones_permitidas() == frozenset()
    assert exp.requiere_decision_de_la_facultad()
    assert not exp.es_final()


def test_un_expediente_en_curso_no_requiere_decision_de_la_facultad():
    assert not nuevo(T.TITULO_TSP).requiere_decision_de_la_facultad()


# ----------------------------------------------------------- trámite de título
def test_tras_sustentar_se_puede_pasar_al_tramite_de_titulo_o_a_subsanar():
    exp = tesis_hasta_sustentacion_programada()
    assert exp.transiciones_permitidas() == frozenset(
        {E.TRAMITE_DE_TITULO, E.SUSTENTADA_CON_OBSERVACIONES, E.DESAPROBADA}
    )


def test_el_tramite_de_titulo_puede_quedar_sin_efecto_a_los_6_meses():
    exp = tesis_hasta_sustentacion_programada()
    recorrer(exp, E.TRAMITE_DE_TITULO, E.SIN_EFECTO)
    assert exp.es_final()


# ---------------------------------------------------------------------- plazos
def test_un_expediente_nuevo_de_bachiller_tiene_su_primer_plazo_corriendo():
    exp = nuevo(T.BACHILLER)
    assert exp.plazos_corriendo(CAL) == []  # PRESENTADO aún no tiene plazo del reglamento
    exp.avanzar_a(E.EN_ESCUELA, "u", HOY)
    [plazo] = exp.plazos_corriendo(CAL)
    assert plazo.plazo.articulo == "Art. 11"
    assert plazo.desde == HOY
    assert plazo.vence_el == date(2026, 6, 8)  # 5 días hábiles desde el lunes 1 de junio


def test_el_plazo_corre_desde_que_el_expediente_llego_al_estado_y_no_desde_su_creacion():
    exp = nuevo(T.BACHILLER)
    exp.avanzar_a(E.EN_ESCUELA, "u", date(2026, 6, 1))
    exp.avanzar_a(E.EN_COMISION, "u", date(2026, 6, 3))
    [plazo] = exp.plazos_corriendo(CAL)
    assert plazo.desde == date(2026, 6, 3)
    assert plazo.vence_el == date(2026, 6, 10)  # miércoles 3 + 5 hábiles


def test_un_plazo_vencido_se_detecta():
    exp = nuevo(T.BACHILLER)
    exp.avanzar_a(E.EN_ESCUELA, "u", HOY)
    [plazo] = exp.plazos_corriendo(CAL)
    assert not plazo.esta_vencido(date(2026, 6, 8))
    assert plazo.esta_vencido(date(2026, 6, 9))


def test_los_plazos_de_titulo_corren_desde_la_fecha_de_sustentacion():
    exp = tesis_hasta_sustentacion_programada()
    exp.avanzar_a(E.TRAMITE_DE_TITULO, "u", HOY)
    plazos = {p.plazo.unidad.value: p for p in exp.plazos_corriendo(CAL)}
    assert plazos["DIAS_HABILES"].vence_el == date(2026, 7, 13)  # 30 hábiles desde el 1 de junio
    assert plazos["MESES"].vence_el == date(2026, 12, 1)        # 6 meses


def test_si_hubo_observaciones_los_6_meses_no_se_cuentan_desde_la_subsanacion():
    # Arts. 46 y 71: el plazo se cuenta desde la sustentación, aunque se tarde en subsanar.
    exp = tesis_hasta_sustentacion_programada()                     # sustentación el 1 de junio
    exp.avanzar_a(E.SUSTENTADA_CON_OBSERVACIONES, "u", date(2026, 6, 1))
    exp.avanzar_a(E.TRAMITE_DE_TITULO, "u", date(2026, 6, 15))      # subsanó 2 semanas después
    [dias, meses] = sorted(exp.plazos_corriendo(CAL), key=lambda p: p.plazo.unidad.value)
    assert dias.desde == meses.desde == date(2026, 6, 1)
    assert meses.vence_el == date(2026, 12, 1)


def test_el_estado_sin_plazo_no_devuelve_plazos():
    exp = nuevo(T.TITULO_TESIS)
    recorrer(exp, E.JURADO_NOMINADO, E.PROYECTO_EN_REVISION, E.PROYECTO_APROBADO, E.TESIS_EN_EJECUCION)
    assert exp.plazos_corriendo(CAL) == []  # la ejecución depende del cronograma de cada tesis


def test_los_feriados_alargan_los_plazos_del_expediente():
    con_feriado = CalendarioHabil(feriados=[date(2026, 6, 3)])
    exp = nuevo(T.BACHILLER)
    exp.avanzar_a(E.EN_ESCUELA, "u", HOY)
    [plazo] = exp.plazos_corriendo(con_feriado)
    assert plazo.vence_el == date(2026, 6, 9)  # un día más que sin feriado
