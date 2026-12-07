"""Tipos de expediente (ADR-005: un solo expediente con flujo según su tipo)."""
from enum import Enum


class TipoExpediente(Enum):
    BACHILLER = "BACHILLER"          # Arts. 8 al 12
    TITULO_TESIS = "TITULO_TESIS"    # Arts. 14 al 48 y 73 al 75
    TITULO_TSP = "TITULO_TSP"        # Arts. 49 al 72 y 73 al 75
