"""Entidad Sustentacion: jurado, programación y calificación (spec 003).

Por qué existe:
    Agrupa las reglas de un acto de sustentación (tesis o TSP) para que no se
    puedan violar desde afuera: jurado de 3, plazos de 30 y 7 días hábiles,
    una nota por miembro y resultado solo con las 3 notas.

Qué NO hace:
    No conoce la base de datos, ni pagos, ni el expediente. Recibe lo que
    necesita (jurado, fecha de aprobación, calendario) y aplica reglas.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Iterable

from compartido.dominio.calendario_habil import CalendarioHabil
from compartido.dominio.errores import ReglaDeNegocioError
from modulos.sustentacion.dominio.calificacion import (
    ResultadoSustentacion,
    calcular_nota_final,
    resultado_de,
    validar_nota,
)

TAMANO_JURADO = 3                    # Arts. 36 / 61
PLAZO_PARA_SUSTENTAR = 30            # días hábiles desde la aprobación, Arts. 28 / 58
ANTICIPACION_DE_EJEMPLARES = 7       # días hábiles antes de sustentar, Arts. 38 / 63


@dataclass(frozen=True)
class ResultadoFinal:
    """Nota final (entero) y su resultado; inmutable."""
    nota_final: int
    resultado: ResultadoSustentacion


class Sustentacion:
    def __init__(self, jurado: tuple[str, ...], aprobado_el: date, calendario: CalendarioHabil) -> None:
        # Constructor "privado" por convención: se usa conformar(), que valida.
        self._jurado = jurado
        self._aprobado_el = aprobado_el
        self._calendario = calendario
        self._ejemplares_entregados_el: date | None = None
        self._fecha: date | None = None
        self._notas: dict[str, int] = {}

    @classmethod
    def conformar(cls, jurado: Iterable[str], aprobado_el: date, calendario: CalendarioHabil) -> Sustentacion:
        jurado = tuple(jurado)
        if len(jurado) != TAMANO_JURADO or len(set(jurado)) != TAMANO_JURADO:
            raise ReglaDeNegocioError(
                f"El jurado debe tener exactamente {TAMANO_JURADO} miembros distintos (Arts. 36 / 61)."
            )
        return cls(jurado, aprobado_el, calendario)

    # --- consulta (solo lectura) -----------------------------------------
    @property
    def jurado(self) -> tuple[str, ...]:
        return self._jurado

    @property
    def fecha(self) -> date | None:
        return self._fecha

    @property
    def notas(self) -> dict[str, int]:
        return dict(self._notas)  # copia: quien la reciba no puede alterar la entidad

    # --- comportamiento ---------------------------------------------------
    def entregar_ejemplares(self, fecha: date) -> None:
        self._ejemplares_entregados_el = fecha

    def programar(self, fecha: date) -> None:
        if self._ejemplares_entregados_el is None:
            raise ReglaDeNegocioError("Primero deben entregarse los ejemplares al jurado (Arts. 38 / 63).")

        desde_aprobacion = self._calendario.dias_habiles_entre(self._aprobado_el, fecha)
        if not 1 <= desde_aprobacion <= PLAZO_PARA_SUSTENTAR:
            raise ReglaDeNegocioError(
                f"La sustentación debe ser dentro de {PLAZO_PARA_SUSTENTAR} días hábiles "
                f"desde la aprobación (Arts. 28 / 58)."
            )

        desde_entrega = self._calendario.dias_habiles_entre(self._ejemplares_entregados_el, fecha)
        if desde_entrega < ANTICIPACION_DE_EJEMPLARES:
            raise ReglaDeNegocioError(
                f"El jurado debe tener los ejemplares al menos {ANTICIPACION_DE_EJEMPLARES} "
                f"días hábiles antes (Arts. 38 / 63)."
            )
        self._fecha = fecha

    def registrar_nota(self, miembro_id: str, nota: int) -> None:
        if self._fecha is None:
            raise ReglaDeNegocioError("La sustentación aún no está programada.")
        if miembro_id not in self._jurado:
            raise ReglaDeNegocioError("Solo los miembros del jurado pueden calificar (Art. 41).")
        if miembro_id in self._notas:
            raise ReglaDeNegocioError("Cada miembro califica una sola vez.")
        validar_nota(nota)
        self._notas[miembro_id] = nota

    def resultado(self) -> ResultadoFinal:
        if len(self._notas) != TAMANO_JURADO:
            raise ReglaDeNegocioError(
                f"Faltan calificaciones: hay {len(self._notas)} de {TAMANO_JURADO}."
            )
        nota_final = calcular_nota_final(self._notas.values())
        return ResultadoFinal(nota_final, resultado_de(nota_final))
