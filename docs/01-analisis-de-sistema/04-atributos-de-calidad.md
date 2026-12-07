# Atributos de calidad

| ID | Atributo de calidad | Escenario de calidad |
|---|---|---|
| AC01 | **Rendimiento** | Las consultas de estado de expedientes y de catálogos deben responder rápidamente, incluso en las fechas cercanas a un plazo, cuando muchos usuarios consultan a la vez. |
| AC02 | **Disponibilidad** | El sistema debe estar disponible durante el horario de atención de la facultad. Si falla un servicio externo (correo, pago, originalidad), el resto de operaciones debe seguir funcionando. |
| AC03 | **Escalabilidad** | El sistema debe soportar 2000 usuarios registrados, con picos de uso concentrados, y poder extenderse a otras facultades sin rediseñarlo. |
| AC04 | **Seguridad** | Los datos personales (DNI, antecedentes, notas) y los documentos de cada expediente deben estar protegidos: solo los usuarios autorizados para ese expediente pueden verlos o modificarlos. |
| AC05 | **Mantenibilidad** | Si el reglamento cambia (plazos, escala de notas, composición del jurado), el cambio debe poder hacerse en un solo lugar sin afectar el resto de funcionalidades. |
| AC06 | **Trazabilidad** | Cada cambio de estado, dictamen, calificación o resolución debe quedar registrado con quién lo hizo y cuándo, porque son actos con efecto administrativo. |
