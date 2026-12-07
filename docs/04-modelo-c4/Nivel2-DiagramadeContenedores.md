# Nivel 2 · Diagrama de contenedores

> **Proyecto:** Sistema de Gestión de Grados y Títulos
> **Modelo:** C4 · Nivel 2 de 4 · **Versión:** 1.0

---

## 1. Objetivo

Abrir la caja del nivel 1 y mostrar los **contenedores** que la forman: las aplicaciones y almacenes de datos que se ejecutan por separado, la tecnología de cada uno y cómo se comunican.

| Aspecto | Descripción |
|---|---|
| Pregunta que responde | ¿De qué piezas ejecutables se compone el sistema y con qué tecnología? |
| Audiencia | Arquitectos, desarrolladores, operaciones |
| Qué es un contenedor | Algo que se ejecuta o almacena datos de forma independiente: una aplicación web, una API, una base de datos (no es lo mismo que un contenedor Docker) |
| Nivel anterior | `Nivel1-DiagramadeContextodelSistema.md` |
| Siguiente nivel | `Nivel3-Diagrama-de-Componentes.md` |

> La tecnología de cada contenedor corresponde al stack definido en el ADR-007.

---

## 2. Diagrama

```mermaid
flowchart TD
    Usuarios["Egresado, docente, autoridades y administrador<br/>Personas"]

    subgraph SISTEMA["Sistema de Gestión de Grados y Títulos"]
        Web["Aplicación web<br/>SPA Vue 3"]
        API["API del sistema<br/>Python + FastAPI, monolito modular"]
        BD[("Base de datos<br/>PostgreSQL")]
        Cache[("Caché<br/>Redis")]
        Docs[("Almacén de documentos<br/>por definir")]
    end

    Externos["Mesa de Partes, caja o servicio de pago,<br/>originalidad, firma digital y correo<br/>Sistemas externos"]

    Usuarios -->|"HTTPS"| Web
    Web -->|"HTTPS/JSON con JWT"| API
    API -->|"SQL sobre TCP"| BD
    API -->|"TCP"| Cache
    API -->|"Lee y guarda archivos"| Docs
    API -->|"HTTPS o SMTP"| Externos
```

---

## 3. Contenedores

| Contenedor | Tecnología | Responsabilidad | Datos que maneja |
|---|---|---|---|
| **Aplicación web** | SPA · Vue 3 (Vite) | Interfaz para egresados, docentes, autoridades y administrador. Se ejecuta en el navegador | Ninguno persistente; solo el estado de la pantalla |
| **API del sistema** | Python + FastAPI | Expone la API REST, aplica las reglas del reglamento e integra los servicios externos. Es un **monolito modular**: un solo proceso con módulos internos | Ninguno propio; usa la base de datos, la caché y el almacén |
| **Base de datos** | PostgreSQL | Almacena de forma permanente la información del negocio | Usuarios, expedientes, historial de eventos, designaciones, dictámenes, calificaciones, recibos y metadatos de documentos |
| **Caché** | Redis | Guarda en memoria los catálogos más consultados | Copia temporal de catálogos e indicadores |
| **Almacén de documentos** | Por definir (sistema de archivos del servidor o almacenamiento de objetos) | Guarda los archivos PDF de proyectos, tesis, actas y documentos del expediente | Archivos; la base de datos guarda solo la referencia y la huella (hash) |

---

## 4. Relaciones

| Origen | Destino | Descripción | Protocolo |
|---|---|---|---|
| Usuarios | Aplicación web | Usan la aplicación desde el navegador | HTTPS |
| Aplicación web | API del sistema | Llama a la API | HTTPS/JSON |
| API del sistema | Base de datos | Lee y escribe información | SQL sobre TCP |
| API del sistema | Caché | Lee y escribe catálogos en memoria | TCP |
| API del sistema | Almacén de documentos | Guarda y recupera archivos | Acceso a archivos |
| API del sistema | Servicios externos | Verifica pagos, firma, notifica y registra referencias | HTTPS/REST o SMTP |

---

## 5. Decisiones arquitectónicas reflejadas

| Decisión | Alternativa descartada | Motivo |
|---|---|---|
| Un único contenedor de backend (monolito modular) | Microservicios | Escala acotada y equipo pequeño; los módulos permiten separar servicios en el futuro |
| Frontend separado del backend (SPA + API REST) | Páginas generadas en el servidor | El frontend y el backend evolucionan y se despliegan de forma independiente |
| PostgreSQL como base de datos | Base de datos NoSQL | Los expedientes, pagos y estados tienen muchas relaciones y necesitan transacciones y consistencia |
| Redis como caché de catálogos | Consultar siempre la base de datos | Los catálogos se leen mucho y casi no cambian |
| Documentos fuera de la base de datos | Guardar los PDF en PostgreSQL | Evita inflar la base y facilita los respaldos |
| Solo la API se comunica con los sistemas externos | Llamarlos desde el navegador | Las credenciales quedan en el servidor y no se exponen al cliente |

---

## 6. Seguridad entre contenedores

| Comunicación | Medida |
|---|---|
| Navegador → Aplicación web y API | Tráfico cifrado con HTTPS |
| Aplicación web → API | Autenticación con token JWT en cada petición; permisos por rol y por expediente |
| API → Base de datos, caché y almacén | Acceso solo desde la red interna; credenciales en variables de entorno |
| API → Sistemas externos | Credenciales de cada proveedor guardadas solo en el servidor |

---

## 7. Evolución prevista (no forma parte de la arquitectura actual)

Como la API no guarda estado de sesión en memoria, si el uso crece o se suman otras facultades se podría ejecutar en varias instancias detrás de un balanceador y añadir una réplica de lectura de PostgreSQL. No se incluye hoy porque la escala actual no lo justifica.

### Pendientes por definir

| Tema | Detalle |
|---|---|
| **Despliegue** | El docente indicó que el sistema deberá desplegarse. Se definirá en una fase posterior. Opción evaluada: planes gratuitos (API en Render, PostgreSQL en Neon, Redis en Upstash), sujeta a verificar los límites vigentes |
| Almacén de documentos | Elegir entre el sistema de archivos del servidor o un almacenamiento de objetos |

---
