"""Calificación de la sustentación (Arts. 41-43 tesis, 66-68 TSP)."""
from enum import Enum

from compartido.dominio.errores import ReglaDeNegocioError

NOTA_MINIMA = 0
NOTA_MAXIMA = 20


class ResultadoSustentacion(Enum):
    DESAPROBADO = "desaprobado"
    APROBADO = "aprobado"
    APROBADO_CON_MENCION_HONROSA = "aprobado con mención honrosa"
    APROBADO_CON_EXCELENCIA = "aprobado con excelencia"


def _validar_nota(nota) -> None:
    # bool es un tipo de int en Python (True == 1), por eso se excluye aparte.
    if not isinstance(nota, int) or isinstance(nota, bool):
        raise ReglaDeNegocioError(f"La nota debe ser un entero, se recibió {nota!r}.")
    if not NOTA_MINIMA <= nota <= NOTA_MAXIMA:
        raise ReglaDeNegocioError(
            f"La nota debe estar entre {NOTA_MINIMA} y {NOTA_MAXIMA}, se recibió {nota}."
        )


def calcular_nota_final(notas) -> int:
    notas = list(notas)
    if not notas:
        raise ReglaDeNegocioError("No hay notas para calcular la nota final.")
    for nota in notas:
        _validar_nota(nota)

    suma, cantidad = sum(notas), len(notas)
    # Art. 42: el promedio se redondea, y una fracción de 0,5 o más sube.
    # (2*suma + cantidad) // (2*cantidad) equivale a floor(promedio + 0,5)
    # usando solo enteros, sin errores de decimales ni el redondeo de Python.
    return (2 * suma + cantidad) // (2 * cantidad)


def resultado_de(nota_final: int) -> ResultadoSustentacion:
    _validar_nota(nota_final)
    if nota_final <= 10:
        return ResultadoSustentacion.DESAPROBADO
    if nota_final <= 16:
        return ResultadoSustentacion.APROBADO
    if nota_final <= 19:
        return ResultadoSustentacion.APROBADO_CON_MENCION_HONROSA
    return ResultadoSustentacion.APROBADO_CON_EXCELENCIA