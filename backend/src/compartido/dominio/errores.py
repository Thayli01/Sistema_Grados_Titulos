"""Errores de negocio compartidos.

ReglaDeNegocioError significa: "lo que se pidió incumple una regla del reglamento".
No es un fallo técnico. La capa de presentación la traducirá a HTTP 422
(ver Nivel4: respuesta `422 Unprocessable Entity`).
"""


class ReglaDeNegocioError(Exception):
    """Se incumplió una regla del reglamento."""
