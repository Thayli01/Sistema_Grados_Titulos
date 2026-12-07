# Decisiones arquitectónicas

| ID | Decisión arquitectónica | Driver relacionado | Justificación | Resultado |
|---|---|---|---|---|
| ADR-001 | Monolito modular | DA01 – Escalabilidad; DA06 – Mantenibilidad; DA08 – Otras facultades | Organizar las funcionalidades en módulos independientes dentro de una misma aplicación desplegable. | Módulos de Usuarios, Catálogo académico, Expedientes, Revisión, Sustentación, Pagos, Documentos y firma, Notificaciones y Reportes. |
| ADR-002 | Clean Architecture | DA06 – Mantenibilidad | Separar las reglas del reglamento de los detalles tecnológicos. | Capas de Dominio, Aplicación, Infraestructura y Presentación en cada módulo. |
| ADR-003 | Estrategia de caché con Redis | DA01, DA02 – Rendimiento | Reducir consultas repetitivas de información que cambia poco. | Caché para líneas de investigación, lista de docentes, requisitos y derechos del TUPA e indicadores. **No** se guarda en caché el estado del expediente, las notas, los dictámenes ni la confirmación de pagos. |
| ADR-004 | Integraciones mediante puertos y adaptadores | DA04 – Integraciones | Desacoplar los casos de uso de cada servicio externo. | Contratos para pagos, originalidad, firma, notificaciones y Mesa de Partes, con un adaptador por proveedor. |
| ADR-005 | Un solo expediente con flujo según su tipo | DA06, DA08 | Bachiller, título por tesis y título por TSP comparten jurado, plazos, pagos, documentos e historial; solo cambian las etapas. | Entidad Expediente con tipo y máquina de estados para cada flujo. |
| ADR-006 | Historial de eventos del expediente | DA07 – Trazabilidad | Cada transición debe quedar registrada y no modificarse. | Tabla de eventos de solo inserción con usuario, fecha, estado anterior y estado nuevo. |
| ADR-007 | Stack: Python con FastAPI (API), Vue 3 con Vite (web), PostgreSQL y Redis | DA05, DA06 – Mantenibilidad | FastAPI no impone un ORM ni una estructura de carpetas, lo que permite mantener el dominio libre del framework (Clean Architecture). SQLAlchemy se usa solo en infraestructura y pytest prueba las reglas sin base de datos. Todo el software base es libre y no tiene costo de licencia. | Backend, pruebas y adaptadores en Python; frontend en JavaScript. |
| ADR-008 | Plazos en días hábiles con calendario configurable | DA06 | El reglamento mide los plazos en días hábiles; los feriados cambian cada año. | Servicio de dominio de calendario hábil, con feriados cargados por el administrador. |
| ADR-009 | Documentos fuera de la base de datos, con huella digital | DA03, DA07 | Los PDF de tesis son pesados; la base guarda solo la referencia y la huella (hash) para verificar integridad. | Contenedor de almacén de documentos y tabla de metadatos en PostgreSQL. |
| ADR-010 | Software libre, costos diferidos e integraciones simuladas en la demostración | DA04 – Integraciones | Los servicios que pueden tener costo (pasarela de pago, firma digital, almacenamiento externo) quedan detrás de puertos y se activan cambiando un adaptador. Mientras no haya acuerdo con la universidad, cada integración tiene un adaptador simulado. | Adaptadores `*_simulado` para pagos, originalidad, firma y Mesa de Partes; infraestructura de la demo con planes gratuitos. |

## Alternativas descartadas

| ADR | Alternativa descartada | Motivo |
|---|---|---|
| ADR-001 | Microservicios | La escala (una facultad, 2000 usuarios) y el tamaño del equipo no lo justifican; los módulos permiten separar servicios más adelante. |
| ADR-003 | Sin caché | A esta escala la base de datos aguantaría, pero los catálogos se leen mucho y casi no cambian, y los picos cerca de los plazos justifican la caché. |
| ADR-005 | Una entidad distinta por cada trámite | Duplicaría jurado, plazos, pagos y documentos. |
| ADR-007 | Django | Su ORM trata la entidad como una tabla (Active Record), lo que acopla el dominio al framework y va contra la regla de dependencia. |
| ADR-007 | TypeScript con Express y Angular | Es válido, pero Python ya está instalado en el entorno de desarrollo, el proyecto es individual y la curva de aprendizaje de Angular es mayor. |
| ADR-009 | Guardar los PDF dentro de PostgreSQL | Infla la base, encarece los respaldos y complica el rendimiento. |
| ADR-010 | Contratar pasarela, firma o almacenamiento de pago desde el inicio | No hay acuerdo con la universidad ni presupuesto; el diseño permite incorporarlos después sin tocar el dominio. |
