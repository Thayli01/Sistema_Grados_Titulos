"""Entidad Expediente: el núcleo del sistema.

Qué garantiza esta clase (invariantes):
  1. El estado SOLO cambia con avanzar_a(), y solo hacia estados que el flujo permite.
  2. Cada cambio deja un evento inmutable en el historial (ADR-006).
  3. El estado actual se DEDUCE del historial: no existe un campo "estado" que pueda
     contradecirlo.
  4. Las fechas no retroceden: un cambio no puede ser anterior al anterior.

Reglas del reglamento que se aplican aquí además de la tabla de flujos:
  - Máximo 2 rondas de observaciones por etapa de revisión (Arts. 18, 26 y 55).
  - Tesis desaprobada: la primera vez, nueva fecha para la misma tesis; la segunda,
    nuevo proyecto y nueva tesis (Art. 45).

No importa FastAPI, SQLAlchemy ni nada de infraestructura: es Python puro.
"""
from __future__ import annotations

from datetime import date

from compartido.dominio.calendario_habil import CalendarioHabil
from compartido.dominio.errores import ReglaDeNegocioError
from modulos.expedientes.dominio.errores import TransicionInvalidaError
from modulos.expedientes.dominio.estado_expediente import EstadoExpediente as E
from modulos.expedientes.dominio.evento_expediente import EventoExpediente
from modulos.expedientes.dominio.flujos import FLUJOS
from modulos.expedientes.dominio.plazos import (
    OrigenPlazo,
    PlazoCorriendo,
    calcular_vencimiento,
    plazos_de,
)
from modulos.expedientes.dominio.tipo_expediente import TipoExpediente

# Arts. 18, 26 y 55: el jurado puede observar "máximo en 02 ocasiones".
MAX_RONDAS_DE_OBSERVACIONES = 2
_ESTADOS_DE_OBSERVACION = (E.PROYECTO_OBSERVADO, E.TESIS_OBSERVADA, E.TRABAJO_OBSERVADO)


class Expediente:
    def __init__(self, id: str, tipo: TipoExpediente, solicitante_id: str, historial: list[EventoExpediente]) -> None:
        if not historial:
            raise ValueError("Un expediente necesita al menos el evento de creación.")
        self._id = id
        self._tipo = tipo
        self._solicitante_id = solicitante_id
        self._historial = list(historial)

    # ------------------------------------------------------------------ creación
    @classmethod
    def crear(cls, id: str, tipo: TipoExpediente, solicitante_id: str, usuario_id: str, fecha: date) -> "Expediente":
        """Crea el expediente en el estado inicial de su flujo."""
        evento_inicial = EventoExpediente(
            estado_anterior=None,
            estado_nuevo=FLUJOS[tipo].inicial,
            usuario_id=usuario_id,
            fecha=fecha,
        )
        return cls(id, tipo, solicitante_id, [evento_inicial])

    # ------------------------------------------------------------------- lectura
    @property
    def id(self) -> str:
        return self._id

    @property
    def tipo(self) -> TipoExpediente:
        return self._tipo

    @property
    def solicitante_id(self) -> str:
        return self._solicitante_id

    @property
    def estado(self) -> E:
        return self._historial[-1].estado_nuevo

    @property
    def fecha_estado_desde(self) -> date:
        return self._historial[-1].fecha

    @property
    def historial(self) -> tuple[EventoExpediente, ...]:
        # Una tupla: quien la lea no puede modificar el historial desde afuera.
        return tuple(self._historial)

    def es_final(self) -> bool:
        return self.estado in FLUJOS[self._tipo].finales

    def requiere_decision_de_la_facultad(self) -> bool:
        """True cuando el expediente no es final y el flujo no le da salida.

        Hoy ocurre solo con un TSP desaprobado: el reglamento no regula ese caso.
        """
        return not self.es_final() and not self.transiciones_permitidas()

    # ---------------------------------------------------------------- transiciones
    def transiciones_permitidas(self) -> frozenset[E]:
        permitidas = set(FLUJOS[self._tipo].destinos_desde(self.estado))

        # Máximo 2 rondas de observaciones: la tercera vez el jurado solo puede aprobar.
        for observado in _ESTADOS_DE_OBSERVACION:
            if observado in permitidas and self._veces_en(observado) >= MAX_RONDAS_DE_OBSERVACIONES:
                permitidas.discard(observado)

        # Art. 45: primera desaprobación -> misma tesis; segunda -> nuevo proyecto y tesis.
        if self._tipo is TipoExpediente.TITULO_TESIS and self.estado is E.DESAPROBADA:
            if self._veces_en(E.DESAPROBADA) == 1:
                permitidas = {E.SUSTENTACION_PROGRAMADA}
            else:
                permitidas = {E.PROYECTO_PRESENTADO}

        return frozenset(permitidas)

    def avanzar_a(self, nuevo_estado: E, usuario_id: str, fecha: date, motivo: str | None = None) -> None:
        permitidas = self.transiciones_permitidas()
        if nuevo_estado not in permitidas:
            raise TransicionInvalidaError(self.estado, nuevo_estado, permitidas)
        if fecha < self.fecha_estado_desde:
            raise ReglaDeNegocioError(
                f"La fecha del cambio ({fecha}) no puede ser anterior al último cambio ({self.fecha_estado_desde})."
            )
        self._historial.append(
            EventoExpediente(
                estado_anterior=self.estado,
                estado_nuevo=nuevo_estado,
                usuario_id=usuario_id,
                fecha=fecha,
                motivo=motivo,
            )
        )

    # ---------------------------------------------------------------------- plazos
    def plazos_corriendo(self, calendario: CalendarioHabil) -> list[PlazoCorriendo]:
        """Plazos que están corriendo ahora, ya calculados con sus fechas de vencimiento."""
        corriendo = []
        for plazo in plazos_de(self._tipo, self.estado):
            if plazo.origen is OrigenPlazo.FECHA_DE_SUSTENTACION:
                desde = self._fecha_de_sustentacion()
            else:
                desde = self.fecha_estado_desde
            corriendo.append(PlazoCorriendo(plazo, desde, calcular_vencimiento(plazo, desde, calendario)))
        return corriendo

    # ------------------------------------------------------------ apoyo (privados)
    def _ciclo_actual(self) -> list[EventoExpediente]:
        """Eventos desde el último reinicio.

        Una tesis desaprobada dos veces reinicia desde el proyecto (Art. 45): lo ocurrido
        antes del reinicio ya no cuenta para las rondas de observaciones ni para las
        desaprobaciones.
        """
        inicial = FLUJOS[self._tipo].inicial
        for posicion in range(len(self._historial) - 1, -1, -1):
            if self._historial[posicion].estado_nuevo is inicial:
                return self._historial[posicion:]
        return list(self._historial)

    def _veces_en(self, estado: E) -> int:
        return sum(1 for evento in self._ciclo_actual() if evento.estado_nuevo is estado)

    def _fecha_de_sustentacion(self) -> date:
        """Fecha en que se registró el resultado de la sustentación.

        Los plazos de los Arts. 46 y 71 se cuentan desde esa fecha, aunque el titulando
        haya tardado en subsanar observaciones antes de llegar al trámite de título.
        """
        for evento in reversed(self._ciclo_actual()):
            if evento.estado_anterior is E.SUSTENTACION_PROGRAMADA:
                return evento.fecha
        return self.fecha_estado_desde
