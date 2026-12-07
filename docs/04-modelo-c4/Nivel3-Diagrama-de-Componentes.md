# Nivel 3 · Diagrama de componentes

> **Proyecto:** Sistema de Gestión de Grados y Títulos · **Contenedor detallado:** API del sistema
> **Modelo:** C4 · Nivel 3 de 4 · **Versión:** 1.0

---

## 1. Objetivo

Abrir el contenedor **API del sistema** del nivel 2 y mostrar sus **componentes**: los módulos del monolito modular, la responsabilidad de cada uno y cómo se relacionan entre sí y con la base de datos, la caché y los sistemas externos.

| Aspecto | Descripción |
|---|---|
| Pregunta que responde | ¿Cómo se divide el backend por dentro y qué hace cada parte? |
| Audiencia | Arquitectos y desarrolladores |
| Qué es un componente | Un grupo de funcionalidades con una responsabilidad clara, accesible mediante una interfaz. En este proyecto, cada **módulo** del monolito es un componente |
| Nivel anterior | `Nivel2-DiagramadeContenedores.md` |
| Siguiente nivel | `Nivel4-DiagramadeCodigo.md` |

---

## 2. Diagrama

```mermaid
flowchart TD
    Web["Aplicación web"]

    subgraph API["API del sistema: monolito modular"]
        REST["API REST<br/>rutas, autenticación y validación"]
        Usuarios["Usuarios"]
        Catalogo["Catálogo académico"]
        Expedientes["Expedientes"]
        Revision["Revisión"]
        Sustentacion["Sustentación"]
        Pagos["Pagos"]
        Documentos["Documentos y firma"]
        Notificaciones["Notificaciones"]
        Reportes["Reportes"]
    end

    BD[("PostgreSQL")]
    Cache[("Redis")]
    Almacen[("Almacén de documentos")]
    Caja["Caja / servicio de pago"]
    Orig["Servicio de originalidad"]
    Firma["Servicio de firma digital"]
    Correo["Servicio de correo"]
    Mesa["Mesa de Partes central"]

    Web --> REST
    REST --> Usuarios
    REST --> Catalogo
    REST --> Expedientes
    REST --> Revision
    REST --> Sustentacion
    REST --> Pagos
    REST --> Documentos
    REST --> Reportes

    Expedientes --> Catalogo
    Expedientes --> Usuarios
    Revision --> Expedientes
    Revision --> Catalogo
    Revision --> Documentos
    Sustentacion --> Expedientes
    Sustentacion --> Revision
    Sustentacion --> Pagos
    Sustentacion --> Documentos
    Expedientes -.->|"eventos"| Notificaciones
    Revision -.->|"eventos"| Notificaciones
    Sustentacion -.->|"eventos"| Notificaciones
    Reportes --> Expedientes

    Catalogo --> Cache
    Expedientes --> BD
    Pagos --> Caja
    Revision --> Orig
    Documentos --> Firma
    Documentos --> Almacen
    Notificaciones --> Correo
    Expedientes -.->|"futuro"| Mesa
```

---

## 3. Componentes

| Componente | Responsabilidad | Funcionalidades principales | Carpeta en el código |
|---|---|---|---|
| **API REST** | Punto de entrada HTTP del contenedor | Rutas `/api/v1`, autenticación JWT, validación de la entrada, manejo de errores | `src/api/` |
| **Usuarios** | Identidad y acceso | Registro, inicio de sesión, roles y permisos | `src/modulos/usuarios/` |
| **Catálogo académico** | Información base | Escuelas, docentes, líneas de investigación, requisitos y derechos del TUPA | `src/modulos/catalogo/` |
| **Expedientes** | Núcleo del trámite | Los tres flujos (bachiller, tesis, TSP), estados, plazos en días hábiles, historial de eventos | `src/modulos/expedientes/` |
| **Revisión** | Revisión académica | Designación de jurado, observaciones, dictámenes, informe de originalidad | `src/modulos/revision/` |
| **Sustentación** | Acto de sustentación | Programación, publicación, calificaciones, resultado y acta | `src/modulos/sustentacion/` |
| **Pagos** | Verificación de derechos | Registro de recibos de caja y verificación del pago | `src/modulos/pagos/` |
| **Documentos y firma** | Archivos del expediente | Almacenamiento, versiones, huella digital y firma | `src/modulos/documentos/` |
| **Notificaciones** | Comunicación con los usuarios | Avisos de cambio de estado y alertas de plazos | `src/modulos/notificaciones/` |
| **Reportes** | Seguimiento de la gestión | Indicadores por escuela y etapa | `src/modulos/reportes/` |

---

## 4. Relaciones entre componentes

| Origen | Destino | Descripción | Tipo de comunicación |
|---|---|---|---|
| Aplicación web | API REST | Llama a la API | HTTPS/JSON |
| API REST | Módulos de negocio | Invoca los casos de uso | Llamada en memoria |
| Expedientes | Catálogo académico | Consulta la escuela y la línea de investigación | Llamada en memoria (API pública) |
| Expedientes | Usuarios | Identifica al solicitante | Llamada en memoria (API pública) |
| Revisión | Expedientes | Consulta y actualiza el estado | Llamada en memoria (API pública) |
| Revisión | Documentos y firma | Accede a las versiones y firma el dictamen | Llamada en memoria (API pública) |
| Sustentación | Revisión | Obtiene el jurado revisor | Llamada en memoria (API pública) |
| Sustentación | Pagos | Verifica el pago del derecho | Llamada en memoria (API pública) |
| Sustentación | Documentos y firma | Firma el acta | Llamada en memoria (API pública) |
| Expedientes, Revisión y Sustentación | Notificaciones | Publican el cambio de estado | Evento en memoria |
| Notificaciones | Expedientes | Consulta los plazos próximos a vencer (tarea programada diaria) | Llamada en memoria (API pública) |
| Reportes | Expedientes | Lee los datos para los indicadores | Llamada en memoria (solo lectura) |

---

## 5. Relaciones con contenedores y sistemas externos

| Componente | Destino | Descripción | Protocolo | Patrón aplicado |
|---|---|---|---|---|
| Todos los módulos | Base de datos (PostgreSQL) | Cada módulo lee y escribe **solo sus propias tablas** | SQL | Repository |
| Catálogo académico | Caché (Redis) | Guarda y lee catálogos en memoria | TCP | Decorator |
| Pagos | Caja / servicio de pago | Verifica el pago | Registro de recibos; HTTPS/REST si hay servicio | Adapter |
| Revisión | Servicio de originalidad | Obtiene el informe de similitud | Carga del informe; HTTPS/REST si hay API | Adapter |
| Documentos y firma | Servicio de firma digital | Firma documentos oficiales | HTTPS/REST | Adapter |
| Documentos y firma | Almacén de documentos | Guarda y lee archivos | Acceso a archivos | Adapter |
| Notificaciones | Servicio de correo | Envía los avisos | SMTP o HTTPS | Adapter |
| Expedientes | Mesa de Partes central | Referencia del N° de trámite (futuro) | HTTPS/REST | Adapter |

---

## 6. Reglas del monolito modular

| # | Regla | Motivo |
|---|---|---|
| 1 | Todos los componentes se despliegan juntos en el contenedor API del sistema | Es un monolito: un solo proceso y un solo despliegue |
| 2 | Un módulo usa a otro solo a través de su API pública (`__init__.py`) | Evita que un cambio interno en un módulo rompa a los demás |
| 3 | Un módulo no lee ni escribe las tablas de otro módulo | Mantiene la independencia de los datos de cada módulo |
| 4 | Cada sistema externo se integra en un único módulo | La integración queda en un solo lugar y es fácil de reemplazar |
| 5 | Cada módulo se organiza por dentro con Clean Architecture | Las reglas del reglamento no dependen de la tecnología (ver nivel 4) |

---
