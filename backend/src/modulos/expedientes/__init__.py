"""API pública del módulo expedientes.

Núcleo del trámite: flujos de bachiller, tesis y TSP, estados, plazos e historial.

Regla: otros módulos solo pueden importar lo que se exponga AQUÍ,
nunca los archivos internos de dominio/, aplicacion/, etc.

Por ahora se exponen solo los tipos y estados, que otros módulos necesitan para
referirse a ellos. Los casos de uso se agregarán cuando exista la capa de aplicación.
"""
from modulos.expedientes.dominio.estado_expediente import EstadoExpediente
from modulos.expedientes.dominio.tipo_expediente import TipoExpediente

__all__ = ["EstadoExpediente", "TipoExpediente"]
