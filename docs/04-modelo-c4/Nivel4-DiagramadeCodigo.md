# Nivel 4 · Diagrama de código

> **Proyecto:** Sistema de Gestión de Grados y Títulos · **Módulos detallados:** Sustentación y Pagos
> **Modelo:** C4 · Nivel 4 de 4 · **Notación:** UML · **Versión:** 1.0

---

## 1. Objetivo

Mostrar **cómo está organizado el código** de un componente del nivel 3: sus clases, interfaces y la forma en que colaboran. Se detalla el flujo **Programar sustentación**, que involucra a los módulos **Sustentación** y **Pagos**, y consulta a Expedientes y Revisión.

| Aspecto | Descripción |
|---|---|
| Pregunta que responde | ¿Qué clases existen dentro de un módulo y cómo se relacionan? |
| Audiencia | Desarrolladores |
| Notación | UML (diagrama de clases y diagrama de secuencia) |
| Por qué solo dos módulos | El nivel 4 es opcional en C4 y se dibuja solo para los componentes más importantes. Sustentación concentra las reglas del reglamento y Pagos concentra una integración aún no definida |
| Nivel anterior | `Nivel3-Diagrama-de-Componentes.md` |

---

## 2. Diagrama de clases

```mermaid
classDiagram
    class SustentacionControlador {
        +programar(solicitud)
    }
    class ProgramarSustentacionCasoUso {
        +ejecutar(comando)
    }
    class Sustentacion {
        -estado EstadoSustentacion
        -fecha_programada Date
        +programar(expediente_id, jurado_ids, fecha)$ Sustentacion
    }
    class RepositorioSustentaciones {
        <<interface>>
        +guardar(sustentacion)
        +buscar_por_id(id)
    }
    class NotificadorExpediente {
        <<interface>>
        +avisar_sustentacion(expediente_id, fecha)
    }
    class PostgresRepositorioSustentaciones
    class NotificadorCorreo

    class VerificarPagoCasoUso {
        +ejecutar(recibo_numero, concepto)
    }
    class ReciboPago {
        -numero string
        -monto decimal
        -usado boolean
        +consumir() void
    }
    class VerificadorPagos {
        <<interface>>
        +verificar(recibo_numero, concepto)
    }
    class ResultadoVerificacion {
        +verificado boolean
        +motivo string
    }
    class VerificadorPagoCaja
    class VerificadorServicioExterno

    class ObtenerJuradoCasoUso {
        +ejecutar(expediente_id)
    }
    class ConsultarExpedienteCasoUso {
        +ejecutar(expediente_id)
    }

    SustentacionControlador --> ProgramarSustentacionCasoUso
    ProgramarSustentacionCasoUso --> RepositorioSustentaciones
    ProgramarSustentacionCasoUso --> NotificadorExpediente
    ProgramarSustentacionCasoUso --> VerificarPagoCasoUso
    ProgramarSustentacionCasoUso --> ObtenerJuradoCasoUso
    ProgramarSustentacionCasoUso --> ConsultarExpedienteCasoUso
    ProgramarSustentacionCasoUso ..> Sustentacion : crea
    VerificarPagoCasoUso --> VerificadorPagos
    VerificarPagoCasoUso ..> ResultadoVerificacion : devuelve
    VerificadorPagoCaja ..> ReciboPago : consulta
    PostgresRepositorioSustentaciones ..|> RepositorioSustentaciones
    NotificadorCorreo ..|> NotificadorExpediente
    VerificadorPagoCaja ..|> VerificadorPagos
    VerificadorServicioExterno ..|> VerificadorPagos
```

> Archivo detallado del módulo Sustentación (calificaciones, escala y resultados): `03-diseño-de-software/diseño-interno/diseño-interno-de-modulos.md`.

### 2.1 Capas de Clean Architecture

| Capa | Contiene | Regla |
|---|---|---|
| **Presentación** | Controladores | Traduce HTTP a llamadas del caso de uso y viceversa |
| **Aplicación** | Casos de uso | Coordina los pasos del proceso; no conoce la tecnología |
| **Dominio** | Entidades, objetos de valor, interfaces | Contiene las reglas del reglamento; no importa nada de las otras capas |
| **Infraestructura** | Repositorios y adaptadores | Implementa las interfaces del dominio con una tecnología concreta |

> **Regla de dependencia:** las flechas del código apuntan hacia el dominio. Las clases de infraestructura implementan interfaces del dominio (triángulo hueco); el dominio nunca conoce a la infraestructura.

### 2.2 Clases del módulo Sustentación

| Clase | Tipo | Capa | Responsabilidad |
|---|---|---|---|
| `SustentacionControlador` | Controlador | Presentación | Recibe `POST /api/v1/sustentaciones` y responde al usuario |
| `ProgramarSustentacionCasoUso` | Caso de uso | Aplicación | Verifica las condiciones, programa la sustentación, la guarda y avisa |
| `Sustentacion` | Entidad | Dominio | Valida la programación y controla los estados, calificaciones y resultado |
| `RepositorioSustentaciones` | Interfaz | Dominio | Contrato para guardar y buscar sustentaciones |
| `NotificadorExpediente` | Interfaz | Dominio | Contrato para avisar del cambio |
| `PostgresRepositorioSustentaciones` | Repositorio | Infraestructura | Implementa el repositorio con PostgreSQL |
| `NotificadorCorreo` | Adaptador | Infraestructura | Implementa el aviso por correo |

### 2.3 Clases del módulo Pagos

| Clase | Tipo | Capa | Responsabilidad |
|---|---|---|---|
| `VerificarPagoCasoUso` | Caso de uso (API pública) | Aplicación | Único punto por el que otros módulos piden verificar un pago |
| `ReciboPago` | Entidad | Dominio | Número, monto y si ya fue usado; garantiza que se use una sola vez |
| `VerificadorPagos` | Interfaz | Dominio | Contrato para verificar un pago |
| `ResultadoVerificacion` | DTO | Dominio | Indica si el pago está verificado y el motivo si no lo está |
| `VerificadorPagoCaja` | Adaptador | Infraestructura | Verifica contra los recibos registrados por el administrador |
| `VerificadorServicioExterno` | Adaptador | Infraestructura | Verificará contra un servicio de pago externo (por confirmar) |

### 2.4 Notación UML utilizada

| Símbolo | Significado | Ejemplo |
|---|---|---|
| Línea continua con flecha abierta | Asociación: la clase tiene una referencia a la otra | `ProgramarSustentacionCasoUso` → `RepositorioSustentaciones` |
| Línea discontinua con flecha abierta | Dependencia: la usa o la crea | `ProgramarSustentacionCasoUso` «crea» `Sustentacion` |
| Línea discontinua con triángulo hueco | Realización: implementa una interfaz | `VerificadorPagoCaja` ▷ `VerificadorPagos` |
| «interface» | Interfaz | `VerificadorPagos` |
| `-` y `+` | Atributo o método privado y público | `- estado`, `+ consumir()` |

---

## 3. Diagrama de secuencia: programar sustentación

```mermaid
sequenceDiagram
    autonumber
    actor Dec as Decano
    participant Web as Aplicación web
    participant Ctl as SustentacionControlador
    participant UC as ProgramarSustentacionCasoUso
    participant Exp as ConsultarExpedienteCasoUso
    participant Jur as ObtenerJuradoCasoUso
    participant Pag as VerificarPagoCasoUso
    participant Sus as Sustentacion
    participant Rep as RepositorioSustentaciones
    participant Not as NotificadorExpediente

    Dec->>Web: Elige fecha y hora
    Web->>Ctl: POST /api/v1/sustentaciones (JWT)
    Ctl->>UC: ejecutar(comando)
    UC->>Exp: consultar el estado del expediente
    Exp-->>UC: tesis aprobada con acto administrativo
    UC->>Jur: obtener el jurado revisor
    Jur-->>UC: tres miembros
    UC->>Pag: verificar el pago del derecho de sustentación
    Pag-->>UC: pago verificado
    UC->>Sus: programar(expediente_id, jurado_ids, fecha)
    Note over Sus: Valida las reglas RN-S01 a RN-S07
    UC->>Rep: guardar(sustentacion)
    UC->>Not: avisar_sustentacion(expediente_id, fecha)
    Ctl-->>Web: 201 Created con el id de la sustentación
    alt Pago no verificado
        Pag-->>UC: pago no verificado
        UC-->>Ctl: error de pago
        Ctl-->>Web: 402 Payment Required
    else Regla del reglamento incumplida
        Sus-->>UC: error de regla de negocio
        UC-->>Ctl: error de regla
        Ctl-->>Web: 422 Unprocessable Entity
    end
```

| Paso | Origen → destino | Acción |
|---|---|---|
| 1–2 | Decano → Controlador | Envía la fecha y hora con su sesión (JWT) |
| 3 | Controlador → Caso de uso | Ejecuta el caso de uso |
| 4–5 | Caso de uso → Expedientes | Confirma que la tesis esté aprobada con acto administrativo |
| 6–7 | Caso de uso → Revisión | Obtiene los tres miembros del jurado revisor |
| 8–9 | Caso de uso → Pagos | Verifica el pago del derecho de sustentación |
| 10 | Caso de uso → `Sustentacion` | Crea la sustentación; el dominio valida las reglas |
| 11 | Caso de uso → Repositorio | Guarda la sustentación en PostgreSQL |
| 12 | Caso de uso → Notificador | Avisa a los involucrados y activa la publicación en la web |
| 13 | Controlador → Aplicación web | Responde `201 Created` |
| 14–19 | Alternativas | Si el pago no está verificado se responde `402`; si se incumple una regla del reglamento, `422` |

---

## 4. Patrones y principios que se ven en este nivel

| Elemento del diagrama | Patrón o principio |
|---|---|
| `VerificadorPagoCaja`, `VerificadorServicioExterno`, `NotificadorCorreo` | Patrón **Adapter** |
| `RepositorioSustentaciones` y `PostgresRepositorioSustentaciones` | Patrón **Repository** |
| El caso de uso recibe interfaces, no clases concretas | Principio de **inversión de dependencias** (SOLID) |
| Una clase por responsabilidad (controlador, caso de uso, entidad, repositorio) | Principio de **responsabilidad única** (SOLID) |
| Dos verificadores con el mismo contrato | Principios **abierto/cerrado** y de **Liskov** |
| Sustentación usa a Pagos solo mediante `VerificarPagoCasoUso` | Regla del **monolito modular**: comunicación por la API pública del módulo |

> Detalle completo en `03-diseño-de-software/diseño-interno/patrones-de-diseño.md` y `principios-de-diseño.md`.

---
