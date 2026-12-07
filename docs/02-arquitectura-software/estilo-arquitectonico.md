# Estilo arquitectónico

Se utiliza el estilo arquitectónico: **monolito modular + capas**.

```mermaid
flowchart TD
    subgraph CAPA1["Capa de presentación"]
        SPA["Aplicación web"]
    end
    subgraph CAPA2["Capa de lógica de negocio: un solo despliegue"]
        direction LR
        M1["Expedientes"]
        M2["Revisión"]
        M3["Sustentación"]
        M4["Pagos"]
        M5["Otros módulos"]
    end
    subgraph CAPA3["Capa de datos"]
        BD[("PostgreSQL")]
        CA[("Redis")]
        AL[("Documentos")]
    end
    SPA -->|"API REST"| CAPA2
    CAPA2 --> CAPA3
```

| Elemento | Descripción aplicada al sistema |
|---|---|
| Estilo | Monolito modular organizado en capas. |
| Qué significa | Una sola aplicación desplegable, dividida por dentro en módulos con responsabilidades claras. |
| Por qué se eligió | La escala (una facultad, 2000 usuarios) y el tamaño del equipo no justifican microservicios; los módulos separan las responsabilidades y permiten dividir el sistema más adelante. |
| Drivers que atiende | DA01 (escalabilidad), DA06 (mantenibilidad), DA08 (otras facultades). |
| Qué **no** es | No es microservicios: no hay servicios independientes por módulo ni una base de datos por módulo. |
| Regla clave | Un módulo usa a otro solo mediante su API pública y no toca las tablas del otro. |
