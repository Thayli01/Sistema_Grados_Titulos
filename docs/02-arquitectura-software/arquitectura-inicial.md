# Arquitectura inicial del sistema

## Diagrama de arquitectura

```mermaid
flowchart TD

subgraph ACTORES["ACTORES"]
    Egresado["Egresado / Bachiller"]
    Docente["Docente (asesor, jurado)"]
    Autoridades["Autoridades de la facultad<br/>(Director, Comisión, Decano)"]
    Admin["Administrador de la facultad"]
end

subgraph PRESENTACION["PRESENTACIÓN"]
    Web["Aplicación web"]
    API["API REST"]
end

subgraph NEGOCIO["LÓGICA DE NEGOCIO"]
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

subgraph DATOS["DATOS"]
    BD[("Base de datos")]
    Cache[("Caché")]
    Archivos[("Almacén de documentos")]
end

subgraph EXTERNOS["SISTEMAS EXTERNOS"]
    MesaPartes["Mesa de Partes central"]
    Caja["Caja / servicio de pago"]
    Originalidad["Servicio de originalidad"]
    Firma["Servicio de firma digital"]
    Correo["Correo electrónico"]
    Certificacion["Unidad de Certificación central"]
end

ACTORES --> Web
Web --> API
API --> NEGOCIO
NEGOCIO --> BD
NEGOCIO --> Cache
NEGOCIO --> Archivos
NEGOCIO --> EXTERNOS
```

## Descripción

La arquitectura inicial se organiza en tres capas principales:

- **Presentación:** permite la interacción de los usuarios con el sistema mediante la aplicación web y la API REST.
- **Lógica de negocio:** contiene los módulos responsables de las funcionalidades: usuarios, catálogo académico, expedientes, revisión, sustentación, pagos, documentos y firma, notificaciones y reportes.
- **Datos:** almacena la información en una base de datos, usa una caché para las consultas frecuentes y guarda los documentos en un almacén aparte.

Además, el sistema se comunica con sistemas externos: Mesa de Partes central, caja o servicio de pago, servicio de originalidad, firma digital, correo electrónico y la Unidad de Certificación a la que se eleva el expediente.
