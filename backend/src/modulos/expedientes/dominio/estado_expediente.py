"""Estados posibles de un expediente.

Un mismo nombre de estado puede aparecer en varios flujos (por ejemplo EN_COMISION
lo usan el bachiller y los dos títulos). Qué transiciones se permiten desde cada
estado lo decide el FLUJO de cada tipo (ver flujos.py), no el estado.
"""
from enum import Enum


class EstadoExpediente(Enum):
    # --- Bachiller (Arts. 10 al 12)
    PRESENTADO = "PRESENTADO"
    EN_ESCUELA = "EN_ESCUELA"
    OBSERVADO = "OBSERVADO"  # SUPUESTO: el Art. 11 no regula un dictamen desfavorable
    DICTAMINADO = "DICTAMINADO"
    RESUELTO = "RESUELTO"

    # --- Título por tesis (Arts. 15 al 46)
    PROYECTO_PRESENTADO = "PROYECTO_PRESENTADO"
    PROYECTO_EN_REVISION = "PROYECTO_EN_REVISION"
    PROYECTO_OBSERVADO = "PROYECTO_OBSERVADO"
    PROYECTO_APROBADO = "PROYECTO_APROBADO"
    TESIS_EN_EJECUCION = "TESIS_EN_EJECUCION"
    TESIS_PRESENTADA = "TESIS_PRESENTADA"
    TESIS_EN_REVISION = "TESIS_EN_REVISION"
    TESIS_OBSERVADA = "TESIS_OBSERVADA"
    TESIS_APROBADA = "TESIS_APROBADA"

    # --- Título por trabajo de suficiencia profesional (Arts. 51 al 58)
    TRABAJO_PRESENTADO = "TRABAJO_PRESENTADO"
    TRABAJO_EN_REVISION = "TRABAJO_EN_REVISION"
    TRABAJO_OBSERVADO = "TRABAJO_OBSERVADO"
    TRABAJO_APROBADO = "TRABAJO_APROBADO"

    # --- Compartidos por los dos títulos
    JURADO_NOMINADO = "JURADO_NOMINADO"
    SUSTENTACION_PROGRAMADA = "SUSTENTACION_PROGRAMADA"
    SUSTENTADA_CON_OBSERVACIONES = "SUSTENTADA_CON_OBSERVACIONES"  # Arts. 44 y 69
    DESAPROBADA = "DESAPROBADA"                                    # Art. 45
    TRAMITE_DE_TITULO = "TRAMITE_DE_TITULO"                        # Arts. 46, 71 y 73
    SIN_EFECTO = "SIN_EFECTO"                                      # Arts. 46 y 71

    # --- Compartidos por los tres flujos
    EN_COMISION = "EN_COMISION"
    EN_CONSEJO_FACULTAD = "EN_CONSEJO_FACULTAD"
    ELEVADO_A_CERTIFICACION = "ELEVADO_A_CERTIFICACION"
