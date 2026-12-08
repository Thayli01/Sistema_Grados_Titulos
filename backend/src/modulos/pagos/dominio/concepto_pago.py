"""Conceptos por los que el reglamento exige un recibo de pago."""
from enum import Enum


class ConceptoPago(Enum):
    DERECHO_GRADO_BACHILLER = "derecho de grado de bachiller"            # Art. 10 b)
    PRESENTACION_PROYECTO_TESIS = "presentación de proyecto de tesis"    # Art. 15 c)
    REVISION_TESIS = "revisión y aprobación de tesis"                    # Art. 24 c)
    DERECHO_SUSTENTACION = "derecho de sustentación"                     # Art. 29 b)
    REVISION_TSP = "revisión y aprobación del TSP"                       # Art. 51 b)
    DERECHO_TITULO = "derecho de título profesional"                     # Art. 73 b)
