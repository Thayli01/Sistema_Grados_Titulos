# Nivel 1 · Diagrama de contexto del sistema

> **Proyecto:** Sistema de Gestión de Grados y Títulos
> **Modelo:** C4 · Nivel 1 de 4 · **Versión:** 1.0

---

## 1. Objetivo

Mostrar el **sistema como una sola caja**: quiénes lo usan y con qué sistemas externos se comunica. Es la vista de mayor nivel y la primera que se presenta a cualquier persona, técnica o no.

| Aspecto | Descripción |
|---|---|
| Pregunta que responde | ¿Qué es el sistema, quién lo usa y con quién se integra? |
| Audiencia | Todos: autoridades, docentes, equipo de desarrollo |
| Qué **no** muestra | Tecnologías, servidores, bases de datos ni módulos internos |
| Siguiente nivel | `Nivel2-DiagramadeContenedores.md` |

---

## 2. Diagrama

```mermaid
flowchart TD
    Egresado["Egresado / Bachiller<br/>Persona"]
    Docente["Docente: asesor o jurado<br/>Persona"]
    Autoridad["Director, Comisión Dictaminadora y Decano<br/>Personas"]
    Admin["Administrador de la facultad<br/>Persona"]

    SGT["Sistema de Gestión de Grados y Títulos<br/>Facultad de Ingeniería de Minas, Geología y Civil<br/>SISTEMA EN ALCANCE"]

    Mesa["Mesa de Partes central<br/>Sistema externo"]
    Pago["Caja / servicio de pago<br/>Sistema externo"]
    Orig["Servicio de originalidad<br/>Sistema externo"]
    Firma["Servicio de firma digital<br/>Sistema externo"]
    Correo["Servicio de correo<br/>Sistema externo"]
    Cert["Unidad de Certificación y Consejo Universitario<br/>Sistema externo"]

    Egresado -->|"Solicita trámites, sube documentos y consulta su estado"| SGT
    Docente -->|"Revisa, dictamina y califica"| SGT
    Autoridad -->|"Dictamina, resuelve y programa sustentaciones"| SGT
    Admin -->|"Registra trámites y pagos, administra datos"| SGT

    SGT -->|"Registra el N° de trámite"| Mesa
    SGT -->|"Verifica el pago de derechos"| Pago
    SGT -->|"Registra el informe de similitud"| Orig
    SGT -->|"Firma dictámenes y actas"| Firma
    SGT -->|"Envía notificaciones"| Correo
    SGT -->|"Eleva el expediente"| Cert
```

---

## 3. Personas (usuarios)

| Persona | Descripción | Qué hace en el sistema |
|---|---|---|
| **Egresado / Bachiller** | Persona que solicita su grado o su título | Registra la solicitud, sube documentos, levanta observaciones, solicita la sustentación y consulta el estado de su expediente |
| **Docente** | Profesor de la facultad | Como asesor acompaña al asesorado; como jurado revisa, dictamina y califica |
| **Director de Escuela, Comisión Dictaminadora y Decano** | Autoridades de la facultad | Derivan el expediente, dictaminan requisitos, nominan jurados, emiten resoluciones y programan sustentaciones |
| **Administrador de la facultad** | Personal administrativo | Registra el N° de trámite y los recibos de pago, administra usuarios y catálogos, consulta reportes |

---

## 4. Sistemas

| Sistema | Tipo | Responsabilidad | Quién lo construye |
|---|---|---|---|
| **Sistema de Gestión de Grados y Títulos** | Sistema en alcance | Apoya a la facultad en el trámite de grados y títulos, controla plazos y registra cada acto | El equipo del proyecto |
| **Mesa de Partes central** | Sistema externo | Recibe oficialmente los expedientes y asigna el N° de trámite | La universidad |
| **Caja / servicio de pago** | Sistema externo | Cobra los derechos y emite el recibo | La universidad / proveedor de pagos |
| **Servicio de originalidad** | Sistema externo | Genera el informe de similitud | Proveedor del servicio |
| **Servicio de firma digital** | Sistema externo | Firma documentos con validez legal | Proveedor del servicio |
| **Servicio de correo** | Sistema externo | Entrega las notificaciones | Proveedor de correo |
| **Unidad de Certificación y Consejo Universitario** | Sistema externo | Revisan el expediente elevado y confieren el grado o título | La universidad |

---

## 5. Relaciones

| Origen | Destino | Descripción | Protocolo |
|---|---|---|---|
| Egresado | Sistema | Solicita trámites y consulta su estado | — |
| Docente | Sistema | Revisa, dictamina y califica | — |
| Autoridades | Sistema | Dictaminan, resuelven y programan | — |
| Administrador | Sistema | Registra trámites, pagos y datos | — |
| Sistema | Mesa de Partes | Registra el N° de trámite | Manual en esta versión; API futura |
| Sistema | Caja / servicio de pago | Verifica el pago de los derechos | Registro de recibos; HTTPS/REST si hay servicio externo |
| Sistema | Servicio de originalidad | Registra el informe de similitud | Carga del informe; HTTPS/REST si hay API |
| Sistema | Servicio de firma digital | Firma documentos oficiales | HTTPS/REST (por confirmar) |
| Sistema | Servicio de correo | Envía notificaciones | SMTP o HTTPS |
| Sistema | Unidad de Certificación | Entrega el expediente elevado | Por definir |

> En el nivel 1 no se indica el protocolo entre personas y sistema: eso se detalla en el nivel 2.

---

## 6. Decisiones y supuestos

| # | Decisión o supuesto | Motivo |
|---|---|---|
| 1 | El N° de trámite oficial nace en la Mesa de Partes central; el sistema solo lo guarda como referencia | La Mesa de Partes es central y el sistema no reemplaza la recepción oficial |
| 2 | Los sistemas externos no se modifican | Son de terceros; el sistema se adapta a ellos (patrón Adapter) |
| 3 | El sistema **no almacena datos de tarjetas** | Si se habilita un servicio de pago, los datos de pago los procesa ese servicio |
| 4 | La etapa central (Unidad de Certificación, Consejo Universitario, diploma, repositorio y SUNEDU) queda fuera | El sistema cubre solo la etapa de la Facultad |

### Pendientes por definir

| Tema | Detalle |
|---|---|
| Servicio de pago externo | Confirmar proveedor y si la facultad puede usarlo; mientras tanto, cobro por caja |
| API de Mesa de Partes | Confirmar si existe; si no, el N° de trámite se ingresa manualmente |
| Firma digital | Confirmar viabilidad y proveedor |
| Entrega a la Unidad de Certificación | Definir el medio (digital o físico) |
| Proveedor de correo | Definir el servicio de notificaciones |
| Administrador de la facultad | Confirmar qué unidad cumple ese rol |

---
