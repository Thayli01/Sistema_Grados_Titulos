"""Errores propios del módulo Expedientes."""
from compartido.dominio.errores import ReglaDeNegocioError
from modulos.expedientes.dominio.estado_expediente import EstadoExpediente


class TransicionInvalidaError(ReglaDeNegocioError):
    """Se intentó pasar a un estado que el flujo no permite desde el estado actual."""

    def __init__(self, desde: EstadoExpediente, hacia: EstadoExpediente, permitidas: frozenset[EstadoExpediente]) -> None:
        self.desde = desde
        self.hacia = hacia
        self.permitidas = permitidas
        opciones = ", ".join(sorted(e.value for e in permitidas)) or "ninguno (estado sin salida)"
        super().__init__(f"No se puede pasar de {desde.value} a {hacia.value}. Estados permitidos: {opciones}.")
