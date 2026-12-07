"""Plazos del reglamento, atados al estado en que corren.

Idea central:
    Un plazo no es "un número suelto": es "mientras el expediente esté en ESTE estado,
    alguien tiene N días hábiles (o meses) para actuar". Cada plazo guarda su artículo
    para que cualquier número se pueda rastrear al reglamento.

La tabla está indexada por (tipo, estado) porque el mismo estado puede tener plazos
distintos según el flujo. Ejemplo: EN_CONSEJO_FACULTAD tiene 7 días hábiles en el
bachiller (Art. 12) y ninguno en el título (Art. 75).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum

from compartido.dominio.calendario_habil import CalendarioHabil, sumar_meses
from modulos.expedientes.dominio.estado_expediente import EstadoExpediente as E
from modulos.expedientes.dominio.tipo_expediente import TipoExpediente as T


class UnidadPlazo(Enum):
    DIAS_HABILES = "DIAS_HABILES"
    MESES = "MESES"


class OrigenPlazo(Enum):
    """Desde cuándo se cuenta el plazo."""
    ENTRADA_AL_ESTADO = "ENTRADA_AL_ESTADO"          # lo normal: desde que el expediente llegó al estado
    FECHA_DE_SUSTENTACION = "FECHA_DE_SUSTENTACION"  # Arts. 46 y 71: "a partir de la fecha de sustentación"


@dataclass(frozen=True)
class Plazo:
    cantidad: int
    unidad: UnidadPlazo
    articulo: str
    descripcion: str
    origen: OrigenPlazo = OrigenPlazo.ENTRADA_AL_ESTADO


def _dias(cantidad: int, articulo: str, descripcion: str, origen: OrigenPlazo = OrigenPlazo.ENTRADA_AL_ESTADO) -> Plazo:
    return Plazo(cantidad, UnidadPlazo.DIAS_HABILES, articulo, descripcion, origen)


def _meses(cantidad: int, articulo: str, descripcion: str, origen: OrigenPlazo = OrigenPlazo.ENTRADA_AL_ESTADO) -> Plazo:
    return Plazo(cantidad, UnidadPlazo.MESES, articulo, descripcion, origen)


_DESDE_SUSTENTACION = OrigenPlazo.FECHA_DE_SUSTENTACION

PLAZOS: dict[tuple[T, E], tuple[Plazo, ...]] = {
    # ---------------------------------------------------------------- Bachiller
    (T.BACHILLER, E.EN_ESCUELA): (_dias(5, "Art. 11", "La Escuela deriva el expediente a la Comisión Dictaminadora"),),
    (T.BACHILLER, E.EN_COMISION): (_dias(5, "Art. 11", "La Comisión emite el dictamen de requisitos"),),
    (T.BACHILLER, E.EN_CONSEJO_FACULTAD): (_dias(7, "Art. 12", "La Facultad emite el acto administrativo"),),

    # ------------------------------------------------------------ Título: tesis
    (T.TITULO_TESIS, E.PROYECTO_PRESENTADO): (_dias(7, "Art. 16", "Decano y Director nominan el jurado revisor"),),
    (T.TITULO_TESIS, E.PROYECTO_EN_REVISION): (_dias(15, "Art. 18", "El jurado dictamina el proyecto"),),
    (T.TITULO_TESIS, E.PROYECTO_OBSERVADO): (_dias(7, "Art. 19", "El tesista levanta las observaciones"),),
    (T.TITULO_TESIS, E.TESIS_PRESENTADA): (_dias(5, "Art. 25", "La Facultad entrega la tesis al jurado"),),
    (T.TITULO_TESIS, E.TESIS_EN_REVISION): (_dias(15, "Art. 26", "El jurado dictamina la tesis"),),
    # Art. 28 dice que la tesis "debe ser sustentada" en 30 días hábiles. Se interpreta como
    # "sustentación programada" dentro de ese plazo. INTERPRETACIÓN POR CONFIRMAR con la facultad.
    (T.TITULO_TESIS, E.TESIS_APROBADA): (_dias(30, "Art. 28", "Se programa la sustentación"),),

    # ------------------------------------------------- Título: suficiencia profesional
    (T.TITULO_TSP, E.JURADO_NOMINADO): (_dias(5, "Art. 54", "La Facultad entrega el trabajo al jurado"),),
    (T.TITULO_TSP, E.TRABAJO_EN_REVISION): (_dias(15, "Art. 55", "El jurado dictamina el trabajo"),),
    (T.TITULO_TSP, E.TRABAJO_APROBADO): (_dias(30, "Art. 58", "Se programa la sustentación"),),

    # ------------------------------------------- Comunes a los dos títulos (tesis y TSP)
    (T.TITULO_TESIS, E.SUSTENTADA_CON_OBSERVACIONES): (_dias(15, "Art. 44", "El titulando subsana las observaciones"),),
    (T.TITULO_TSP, E.SUSTENTADA_CON_OBSERVACIONES): (_dias(15, "Art. 69", "El titulando subsana las observaciones"),),
    (T.TITULO_TESIS, E.DESAPROBADA): (_meses(3, "Art. 45", "Solicitar nueva fecha de sustentación"),),
    (T.TITULO_TESIS, E.TRAMITE_DE_TITULO): (
        _dias(30, "Art. 46", "Iniciar el trámite del título", _DESDE_SUSTENTACION),
        _meses(6, "Art. 46", "Pasado este plazo queda sin efecto todo lo actuado", _DESDE_SUSTENTACION),
    ),
    (T.TITULO_TSP, E.TRAMITE_DE_TITULO): (
        _dias(30, "Art. 71", "Iniciar el trámite del título", _DESDE_SUSTENTACION),
        _meses(6, "Art. 71", "Pasado este plazo queda sin efecto todo lo actuado", _DESDE_SUSTENTACION),
    ),
    (T.TITULO_TESIS, E.EN_COMISION): (_dias(5, "Art. 74", "La Comisión dictamina el expediente de título"),),
    (T.TITULO_TSP, E.EN_COMISION): (_dias(5, "Art. 74", "La Comisión dictamina el expediente de título"),),
    # DESAPROBADA en TSP no tiene plazo: el reglamento no lo regula (vacío).
}


def plazos_de(tipo: T, estado: E) -> tuple[Plazo, ...]:
    """Plazos que corren mientras un expediente de ese tipo esté en ese estado."""
    return PLAZOS.get((tipo, estado), ())


def calcular_vencimiento(plazo: Plazo, desde: date, calendario: CalendarioHabil) -> date:
    if plazo.unidad is UnidadPlazo.DIAS_HABILES:
        return calendario.sumar_dias_habiles(desde, plazo.cantidad)
    return sumar_meses(desde, plazo.cantidad)


@dataclass(frozen=True)
class PlazoCorriendo:
    """Un plazo ya calculado para un expediente concreto."""
    plazo: Plazo
    desde: date
    vence_el: date

    def esta_vencido(self, hoy: date) -> bool:
        # El día del vencimiento todavía está dentro del plazo.
        return hoy > self.vence_el

    def dias_habiles_restantes(self, hoy: date, calendario: CalendarioHabil) -> int:
        """Negativo si ya venció (cuántos días hábiles se pasó)."""
        return calendario.dias_habiles_entre(hoy, self.vence_el)
