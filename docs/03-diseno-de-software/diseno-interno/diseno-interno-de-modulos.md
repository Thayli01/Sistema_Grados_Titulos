# Diseño interno de módulos

> **Proyecto:** Sistema de Gestión de Grados y Títulos · **Módulos de referencia:** Sustentación y Pagos
> **Enfoque arquitectónico:** Clean Architecture dentro de cada módulo del monolito modular
> **Nivel C4:** 4 – Código · **Versión:** 1.0

---

## 1. Propósito

Este documento describe **cómo se organiza el código dentro de un módulo** del backend. Tiene tres objetivos:

- que todos los módulos se construyan con la misma estructura;
- que las reglas del reglamento queden aisladas de la tecnología;
- que cualquier integrante del equipo sepa dónde va cada archivo y de qué puede depender.

**Por qué Sustentación y Pagos:** Sustentación concentra la mayor cantidad de reglas del reglamento (jurado, notas, resultados, plazos) y Pagos concentra una integración que todavía no está definida (caja o servicio externo). Los demás módulos siguen la misma estructura.

> Los archivos siguen la convención de Python (`snake_case`) del stack definido en el ADR-007.

## 2. Estructura de carpetas

```text
src/
└── modulos/
    ├── sustentacion/
    │   ├── dominio/
    │   │   ├── sustentacion.py                       Entidad Sustentacion y sus reglas
    │   │   ├── calificacion.py                       Objeto de valor: nota de un jurado
    │   │   ├── escala_vigesimal.py                   Promedio, redondeo y resultado
    │   │   ├── estado_sustentacion.py                Enumeración de estados
    │   │   ├── resultado_sustentacion.py             Enumeración de resultados
    │   │   ├── repositorio_sustentaciones.py         Contrato de persistencia
    │   │   ├── servicio_firma.py                     Contrato de firma del acta
    │   │   └── notificador_expediente.py             Contrato de notificación
    │   ├── aplicacion/
    │   │   ├── programar_sustentacion_caso_uso.py    Caso de uso ProgramarSustentacion
    │   │   ├── programar_sustentacion_comando.py     Datos de entrada
    │   │   ├── registrar_calificacion_caso_uso.py    Caso de uso RegistrarCalificacion
    │   │   └── registrar_calificacion_comando.py     Datos de entrada
    │   ├── infraestructura/
    │   │   ├── postgres_repositorio_sustentaciones.py  Implementación con PostgreSQL
    │   │   ├── firma_electronica_simple_adaptador.py   Firma electrónica interna
    │   │   ├── firma_digital_certificada_adaptador.py  Firma con validez legal (futuro)
    │   │   └── notificador_correo_adaptador.py         Envío por correo
    │   ├── presentacion/
    │   │   ├── sustentacion_controlador.py           Traduce HTTP a casos de uso
    │   │   └── sustentacion_rutas.py                 Rutas /api/v1/sustentaciones
    │   ├── sustentacion_modulo.py                    Raíz de composición del módulo
    │   └── __init__.py                                  API pública del módulo
    │
    └── pagos/
        ├── dominio/
        │   ├── recibo_pago.py                        Entidad ReciboPago y sus reglas
        │   ├── verificador_pagos.py                  Contrato de verificación de pagos
        │   ├── resultado_verificacion.py             Resultado de la verificación
        │   └── repositorio_recibos.py                Contrato de persistencia
        ├── aplicacion/
        │   ├── verificar_pago_caso_uso.py            API pública: verificar un pago
        │   └── registrar_recibo_caso_uso.py          Registrar un recibo de caja
        ├── infraestructura/
        │   ├── verificador_pago_caja_adaptador.py    Verifica contra recibos registrados
        │   ├── verificador_servicio_externo_adaptador.py  Servicio de pago externo (por confirmar)
        │   └── postgres_repositorio_recibos.py       Implementación con PostgreSQL
        ├── presentacion/
        │   └── pagos_controlador.py
        ├── pagos_modulo.py
        └── __init__.py
```

| Archivo | Capa | Responsabilidad | Importa de |
|---|---|---|---|
| `sustentacion.py` | Dominio | Programar, reprogramar, registrar calificaciones, calcular promedio y resultado | Solo dominio |
| `calificacion.py` | Dominio | Representar la nota de un jurado y validar que esté entre 0 y 20 | Nada |
| `escala_vigesimal.py` | Dominio | Promediar, redondear y clasificar la nota final | Nada |
| `repositorio_sustentaciones.py` | Dominio | Declarar **qué** operaciones de persistencia necesita el módulo | `sustentacion.py` |
| `servicio_firma.py` | Dominio | Declarar **qué** necesita el módulo para firmar el acta | Nada |
| `programar_sustentacion_caso_uso.py` | Aplicación | Coordinar los pasos de la programación | Dominio y API pública de otros módulos |
| `registrar_calificacion_caso_uso.py` | Aplicación | Registrar la nota, cerrar el acto y firmar el acta | Dominio |
| `postgres_repositorio_sustentaciones.py` | Infraestructura | Guardar y leer sustentaciones en PostgreSQL | Dominio y driver de BD |
| `verificador_pago_caja_adaptador.py` | Infraestructura | Traducir `verificar()` a la consulta de recibos de caja | Dominio de Pagos |
| `sustentacion_controlador.py` | Presentación | Leer la petición HTTP, invocar el caso de uso y responder | Aplicación |
| `sustentacion_modulo.py` | Composición | Crear las instancias concretas e inyectarlas | Todas las capas |
| `__init__.py` | Composición | Exponer solo lo que otros módulos pueden usar | `sustentacion_modulo.py` |

---

## 3. Capas del módulo y regla de dependencia

```mermaid
flowchart TD
    PRES["Presentación<br/>controlador y rutas"]
    APL["Aplicación<br/>casos de uso"]
    DOM["Dominio<br/>entidad, reglas y contratos"]
    INF["Infraestructura<br/>repositorio y adaptadores"]
    COMP["Composición<br/>sustentacion_modulo.py"]

    PRES --> APL
    APL --> DOM
    INF -.->|"implementa"| DOM
    COMP --> PRES
    COMP --> APL
    COMP --> INF
```

**Regla de dependencia:** el código solo puede importar hacia el centro (dominio). El dominio no conoce FastAPI, PostgreSQL ni ningún servicio externo.

| Capa | Contiene | Responsabilidad | Puede depender de | **No** puede depender de |
|---|---|---|---|---|
| **Dominio** | Entidades, objetos de valor, enumeraciones, contratos | Reglas del reglamento que serían ciertas con cualquier tecnología | Nada externo | Aplicación, infraestructura, presentación, framework, base de datos |
| **Aplicación** | Casos de uso y comandos | Orquestar el flujo: qué paso va primero y qué hacer si falla | Dominio | Infraestructura, presentación, framework |
| **Infraestructura** | Repositorios y adaptadores | Implementar los contratos del dominio con una tecnología | Dominio, librerías externas | Aplicación, presentación |
| **Presentación** | Controladores y rutas | Traducir HTTP a casos de uso y viceversa | Aplicación | Infraestructura, base de datos |
| **Composición** | `*_modulo.py` | Elegir las implementaciones y conectarlas | Todas | — |

> **Cómo comprobarlo:** basta revisar los `import` de `dominio/`. Si aparece el framework web, el driver de la base de datos o un archivo de `infraestructura/`, la regla se rompió.

---

## 4. Diagrama de clases del módulo Sustentación

```mermaid
classDiagram
    class SustentacionControlador {
        +programar(solicitud)
        +registrar_calificacion(solicitud)
    }
    class ProgramarSustentacionCasoUso {
        +ejecutar(comando)
    }
    class RegistrarCalificacionCasoUso {
        +ejecutar(comando)
    }
    class Sustentacion {
        -estado EstadoSustentacion
        -fecha_programada Date
        -calificaciones List~Calificacion~
        +programar(expediente_id, jurado_ids, fecha)$ Sustentacion
        +reprogramar(nueva_fecha, motivo) void
        +registrar_calificacion(jurado_id, nota) void
        +promedio() int
        +resultado() ResultadoSustentacion
        +cerrar(con_observaciones) void
    }
    class Calificacion {
        +jurado_id string
        +nota int
    }
    class EscalaVigesimal {
        +promediar(notas)$ int
        +clasificar(promedio)$ ResultadoSustentacion
    }
    class EstadoSustentacion {
        <<enumeration>>
        PROGRAMADA
        REPROGRAMADA
        FINALIZADA
    }
    class ResultadoSustentacion {
        <<enumeration>>
        DESAPROBADO
        APROBADO
        APROBADO_MENCION_HONROSA
        APROBADO_EXCELENCIA
    }
    class RepositorioSustentaciones {
        <<interface>>
        +guardar(sustentacion)
        +buscar_por_id(id)
    }
    class ServicioFirma {
        <<interface>>
        +firmar(documento_id, firmante_id)
    }
    class NotificadorExpediente {
        <<interface>>
        +avisar_sustentacion(expediente_id, fecha)
    }
    class PostgresRepositorioSustentaciones
    class FirmaElectronicaSimple
    class NotificadorCorreo

    SustentacionControlador --> ProgramarSustentacionCasoUso
    SustentacionControlador --> RegistrarCalificacionCasoUso
    ProgramarSustentacionCasoUso --> RepositorioSustentaciones
    ProgramarSustentacionCasoUso --> NotificadorExpediente
    RegistrarCalificacionCasoUso --> RepositorioSustentaciones
    RegistrarCalificacionCasoUso --> ServicioFirma
    ProgramarSustentacionCasoUso ..> Sustentacion : crea
    Sustentacion "1" *-- "3" Calificacion
    Sustentacion --> EstadoSustentacion
    Sustentacion ..> EscalaVigesimal : usa
    EscalaVigesimal ..> ResultadoSustentacion
    PostgresRepositorioSustentaciones ..|> RepositorioSustentaciones
    FirmaElectronicaSimple ..|> ServicioFirma
    NotificadorCorreo ..|> NotificadorExpediente
```

### 4.1 Notación UML utilizada

| Símbolo | Significado | Ejemplo en el diagrama |
|---|---|---|
| Línea continua con flecha abierta | Asociación: la clase guarda una referencia a la otra | `ProgramarSustentacionCasoUso` → `RepositorioSustentaciones` |
| Línea discontinua con flecha abierta | Dependencia: la usa o la crea, pero no la guarda | `ProgramarSustentacionCasoUso` «crea» `Sustentacion` |
| Línea discontinua con triángulo hueco | Realización: implementa una interfaz | `PostgresRepositorioSustentaciones` ▷ `RepositorioSustentaciones` |
| Rombo relleno | Composición: la parte no existe sin el todo | `Sustentacion` ◆ `Calificacion` (3) |
| «interface» | Interfaz: contrato sin implementación | `ServicioFirma` |
| `-` / `+` | Privado / público | `- estado`, `+ promedio()` |

---

## 5. Flujo de ejecución: registrar calificación y cerrar el acto

```mermaid
sequenceDiagram
    autonumber
    actor Jur as Jurado
    participant Web as Aplicación web
    participant Ctl as SustentacionControlador
    participant UC as RegistrarCalificacionCasoUso
    participant Rep as RepositorioSustentaciones
    participant Sus as Sustentacion
    participant Fir as ServicioFirma

    Jur->>Web: Ingresa su nota
    Web->>Ctl: POST /api/v1/sustentaciones/id/calificaciones (JWT)
    Ctl->>UC: ejecutar(comando)
    UC->>Rep: buscar_por_id(id)
    Rep-->>UC: sustentacion
    UC->>Sus: registrar_calificacion(jurado_id, nota)
    Note over Sus: Valida que sea miembro del jurado, que la nota esté entre 0 y 20 y que no haya calificado antes
    UC->>Rep: guardar(sustentacion)
    opt Ya calificaron los tres miembros
        UC->>Sus: cerrar(con_observaciones)
        Sus-->>UC: promedio y resultado
        UC->>Fir: firmar(acta, firmante_id)
        UC->>Rep: guardar(sustentacion)
    end
    Ctl-->>Web: 200 OK con el estado y el resultado
```

| Paso | Origen → destino | Acción | Capa |
|---|---|---|---|
| 1–2 | Jurado → Controlador | Envía su nota con su sesión (JWT) | Presentación |
| 3 | Controlador → Caso de uso | `ejecutar(comando)` | Presentación → Aplicación |
| 4–5 | Caso de uso → Repositorio | Recupera la sustentación | Aplicación → Dominio (contrato) |
| 6 | Caso de uso → `Sustentacion` | Registra la nota; el dominio valida las reglas | Aplicación → Dominio |
| 7 | Caso de uso → Repositorio | Guarda el cambio | Aplicación → Dominio (contrato) |
| 8–10 | Caso de uso → `Sustentacion` y `ServicioFirma` | Si ya calificaron los tres: cierra, calcula el resultado y firma el acta | Aplicación → Dominio |
| 11 | Controlador → Aplicación web | Responde con el estado y el resultado | Presentación |

---

## 6. Reglas de negocio del módulo Sustentación

| ID | Regla | Artículo |
|---|---|---|
| RN-S01 | Solo se programa la sustentación si la tesis (o el trabajo) está aprobada mediante acto administrativo. | Arts. 28 y 58 |
| RN-S02 | La sustentación debe programarse dentro de los 30 días hábiles posteriores a la aprobación. | Arts. 28 y 58 |
| RN-S03 | Se requiere el dictamen favorable con las firmas de los tres miembros del jurado. | Art. 29 |
| RN-S04 | Se requiere el pago del derecho de sustentación verificado. | Art. 29 |
| RN-S05 | El jurado de sustentación es el mismo que revisó el proyecto o la tesis: tres miembros, uno de ellos el asesor. | Arts. 36 y 61 |
| RN-S06 | La sustentación se publica en la web al menos 48 horas antes. | Arts. 35 y 60 |
| RN-S07 | Los jurados deben tener los ejemplares al menos 7 días hábiles antes de la sustentación. | Arts. 38 y 63 |
| RN-S08 | Si la mayoría del jurado o el titulando no asiste con justificación, se reprograma en las 48 horas siguientes. | Arts. 37 y 62 |
| RN-S09 | Cada miembro califica de forma individual, de 0 a 20, y solo una vez. | Arts. 41 y 66 |
| RN-S10 | La nota final es el promedio; una fracción de 0,5 o más se redondea al entero superior. | Arts. 42 y 67 |
| RN-S11 | Resultado: 0–10 desaprobado, 11–16 aprobado, 17–19 aprobado con mención honrosa, 20 aprobado con excelencia. | Arts. 43 y 68 |
| RN-S12 | Si se aprueba con observaciones, el titulando tiene 15 días hábiles para subsanarlas. | Arts. 44 y 69 |
| RN-S13 | Si se desaprueba una tesis, puede solicitar nueva fecha dentro de 3 meses; si se desaprueba otra vez, debe presentar un nuevo proyecto y una nueva tesis. | Art. 45 |
| RN-S14 | Si se desaprueba un trabajo de suficiencia profesional, **el reglamento no lo regula**: el sistema lo marca como "requiere decisión de la facultad". | Vacío |

**Supuesto S-02:** se asume que califican exactamente los 3 miembros del jurado. Si preside el acto una autoridad que no integra el jurado, no califica. Por validar con la facultad.

## 7. Reglas de negocio del módulo Pagos

| ID | Regla | Artículo |
|---|---|---|
| RN-P01 | Cada trámite exige el pago de su derecho según el TUPA antes de continuar. | Arts. 10, 15, 24, 29, 73 |
| RN-P02 | Un recibo de pago solo puede usarse una vez. | Supuesto de diseño |
| RN-P03 | El monto del recibo debe cubrir el derecho que fija el TUPA para ese concepto. | Supuesto de diseño |
| RN-P04 | El concepto del recibo debe corresponder al trámite que se está realizando. | Supuesto de diseño |

---

## 8. Estados del expediente (módulo Expedientes)

### 8.1 Grado de bachiller

```mermaid
stateDiagram-v2
    [*] --> Presentado
    Presentado --> EnEscuela : se registra el N° de trámite
    EnEscuela --> EnComision : Director deriva (5 días hábiles)
    EnComision --> Dictaminado : dictamen favorable (5 días hábiles)
    EnComision --> Observado : requisitos incompletos
    Observado --> EnEscuela : el egresado subsana
    Dictaminado --> EnConsejoFacultad : Director tramita al Decano
    EnConsejoFacultad --> Resuelto : resolución de la Facultad (7 días hábiles)
    Resuelto --> ElevadoACertificacion : se eleva a la Unidad de Certificación
    ElevadoACertificacion --> [*]
```

> La rama **Observado** es un supuesto: el Art. 11 no dice qué ocurre si la Comisión considera que el expediente no cumple los requisitos.

### 8.2 Título por tesis

```mermaid
stateDiagram-v2
    [*] --> ProyectoPresentado
    ProyectoPresentado --> JuradoNominado : nominación (7 días hábiles)
    JuradoNominado --> ProyectoEnRevision
    ProyectoEnRevision --> ProyectoObservado : observación (máx. 2 veces)
    ProyectoObservado --> ProyectoEnRevision : se levantan (7 días hábiles)
    ProyectoEnRevision --> ProyectoAprobado : dictamen favorable (15 días hábiles)
    ProyectoAprobado --> TesisEnEjecucion : proyecto inscrito
    TesisEnEjecucion --> TesisPresentada
    TesisPresentada --> TesisEnRevision : entrega al jurado (5 días hábiles)
    TesisEnRevision --> TesisObservada : observación (máx. 2 veces)
    TesisObservada --> TesisEnRevision : se levantan
    TesisEnRevision --> TesisAprobada : dictamen favorable (15 días hábiles)
    TesisAprobada --> SustentacionProgramada : programar (30 días hábiles)
    SustentacionProgramada --> Sustentada
    Sustentada --> TramiteDeTitulo : aprobada
    Sustentada --> SustentacionProgramada : nueva fecha (3 meses)
    Sustentada --> ProyectoPresentado : segunda desaprobación
    TramiteDeTitulo --> EnComision : inicia en 30 días hábiles
    EnComision --> EnConsejoFacultad : dictamen (5 días hábiles)
    EnConsejoFacultad --> ElevadoACertificacion : resolución de la Facultad
    TramiteDeTitulo --> SinEfecto : pasan 6 meses sin trámite
    ElevadoACertificacion --> [*]
    SinEfecto --> [*]
```

### 8.3 Diferencias del trabajo de suficiencia profesional

| Aspecto | Tesis | TSP |
|---|---|---|
| Proyecto previo | Sí, con revisión y aprobación | No |
| Requisito de experiencia | No | Mínimo 2 años de servicios relacionados (Art. 49) |
| Asesor | Lo propone el titulando | Lo nominan el Decano y el Director de Escuela (Art. 52) |
| Revisión por el jurado | Proyecto y tesis | Solo el trabajo (Arts. 54 y 55) |
| Desaprobación en sustentación | Regulada (Art. 45) | **No regulada** |
