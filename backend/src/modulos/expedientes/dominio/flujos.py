"""Flujos de estados de cada tipo de expediente.

Idea central (patrón State, ver patrones-de-diseño.md):
    En vez de llenar el código de `if estado == ...`, cada flujo es una TABLA:
    "desde este estado solo se puede ir a estos otros". Si el reglamento cambia
    una etapa, se cambia una línea de la tabla y las pruebas dicen qué se rompe.

Los diagramas equivalentes están en diseño-interno-de-modulos.md, sección 8.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from modulos.expedientes.dominio.estado_expediente import EstadoExpediente as E
from modulos.expedientes.dominio.tipo_expediente import TipoExpediente


def _a(*estados: E) -> frozenset[E]:
    """Conjunto inmutable de estados destino."""
    return frozenset(estados)


@dataclass(frozen=True)
class Flujo:
    inicial: E
    transiciones: Mapping[E, frozenset[E]]
    finales: frozenset[E]

    def destinos_desde(self, estado: E) -> frozenset[E]:
        return self.transiciones[estado]

    def estados(self) -> frozenset[E]:
        """Todos los estados que participan en este flujo."""
        return frozenset(self.transiciones) | frozenset(
            destino for destinos in self.transiciones.values() for destino in destinos
        )


# ----------------------------------------------------------------- Bachiller
# Arts. 10 al 12. Termina cuando la Facultad eleva el expediente a la Unidad de
# Certificación; lo que ocurre después es de la administración central.
_BACHILLER = Flujo(
    inicial=E.PRESENTADO,
    transiciones={
        E.PRESENTADO: _a(E.EN_ESCUELA),
        E.EN_ESCUELA: _a(E.EN_COMISION),
        E.EN_COMISION: _a(E.DICTAMINADO, E.OBSERVADO),
        E.OBSERVADO: _a(E.EN_ESCUELA),
        E.DICTAMINADO: _a(E.EN_CONSEJO_FACULTAD),
        E.EN_CONSEJO_FACULTAD: _a(E.RESUELTO),
        E.RESUELTO: _a(E.ELEVADO_A_CERTIFICACION),
        E.ELEVADO_A_CERTIFICACION: _a(),
    },
    finales=_a(E.ELEVADO_A_CERTIFICACION),
)

# ------------------------------------------------------------ Título: tesis
# Arts. 15 al 48 y 73 al 75.
# Dos reglas dinámicas (máximo 2 rondas de observaciones y qué pasa tras desaprobar)
# no caben en una tabla fija y las aplica Expediente.transiciones_permitidas().
_TITULO_TESIS = Flujo(
    inicial=E.PROYECTO_PRESENTADO,
    transiciones={
        E.PROYECTO_PRESENTADO: _a(E.JURADO_NOMINADO),
        E.JURADO_NOMINADO: _a(E.PROYECTO_EN_REVISION),
        E.PROYECTO_EN_REVISION: _a(E.PROYECTO_OBSERVADO, E.PROYECTO_APROBADO),
        E.PROYECTO_OBSERVADO: _a(E.PROYECTO_EN_REVISION),
        E.PROYECTO_APROBADO: _a(E.TESIS_EN_EJECUCION),
        E.TESIS_EN_EJECUCION: _a(E.TESIS_PRESENTADA),
        E.TESIS_PRESENTADA: _a(E.TESIS_EN_REVISION),
        E.TESIS_EN_REVISION: _a(E.TESIS_OBSERVADA, E.TESIS_APROBADA),
        E.TESIS_OBSERVADA: _a(E.TESIS_EN_REVISION),
        E.TESIS_APROBADA: _a(E.SUSTENTACION_PROGRAMADA),
        E.SUSTENTACION_PROGRAMADA: _a(E.TRAMITE_DE_TITULO, E.SUSTENTADA_CON_OBSERVACIONES, E.DESAPROBADA),
        E.SUSTENTADA_CON_OBSERVACIONES: _a(E.TRAMITE_DE_TITULO),
        # Art. 45: tras desaprobar, nueva fecha para la misma tesis; si desaprueba otra vez,
        # nuevo proyecto y nueva tesis. Cuál de las dos sale lo decide la entidad.
        E.DESAPROBADA: _a(E.SUSTENTACION_PROGRAMADA, E.PROYECTO_PRESENTADO),
        E.TRAMITE_DE_TITULO: _a(E.EN_COMISION, E.SIN_EFECTO),
        E.EN_COMISION: _a(E.EN_CONSEJO_FACULTAD),
        E.EN_CONSEJO_FACULTAD: _a(E.ELEVADO_A_CERTIFICACION),
        E.ELEVADO_A_CERTIFICACION: _a(),
        E.SIN_EFECTO: _a(),
    },
    finales=_a(E.ELEVADO_A_CERTIFICACION, E.SIN_EFECTO),
)

# ----------------------------------------------- Título: suficiencia profesional
# Arts. 49 al 72 y 73 al 75. No tiene proyecto previo.
_TITULO_TSP = Flujo(
    inicial=E.TRABAJO_PRESENTADO,
    transiciones={
        E.TRABAJO_PRESENTADO: _a(E.JURADO_NOMINADO),
        E.JURADO_NOMINADO: _a(E.TRABAJO_EN_REVISION),
        E.TRABAJO_EN_REVISION: _a(E.TRABAJO_OBSERVADO, E.TRABAJO_APROBADO),
        E.TRABAJO_OBSERVADO: _a(E.TRABAJO_EN_REVISION),
        E.TRABAJO_APROBADO: _a(E.SUSTENTACION_PROGRAMADA),
        E.SUSTENTACION_PROGRAMADA: _a(E.TRAMITE_DE_TITULO, E.SUSTENTADA_CON_OBSERVACIONES, E.DESAPROBADA),
        E.SUSTENTADA_CON_OBSERVACIONES: _a(E.TRAMITE_DE_TITULO),
        # VACÍO DEL REGLAMENTO: no dice qué pasa si se desaprueba la sustentación de un TSP
        # (el Art. 45 solo regula la tesis). No se inventa una salida: queda sin transiciones
        # y el expediente señala que "requiere decisión de la facultad".
        E.DESAPROBADA: _a(),
        E.TRAMITE_DE_TITULO: _a(E.EN_COMISION, E.SIN_EFECTO),
        E.EN_COMISION: _a(E.EN_CONSEJO_FACULTAD),
        E.EN_CONSEJO_FACULTAD: _a(E.ELEVADO_A_CERTIFICACION),
        E.ELEVADO_A_CERTIFICACION: _a(),
        E.SIN_EFECTO: _a(),
    },
    finales=_a(E.ELEVADO_A_CERTIFICACION, E.SIN_EFECTO),
)

FLUJOS: dict[TipoExpediente, Flujo] = {
    TipoExpediente.BACHILLER: _BACHILLER,
    TipoExpediente.TITULO_TESIS: _TITULO_TESIS,
    TipoExpediente.TITULO_TSP: _TITULO_TSP,
}
