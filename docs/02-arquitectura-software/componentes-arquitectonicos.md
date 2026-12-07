# Componentes arquitectónicos

Cada módulo del monolito tiene la misma organización interna. Este es el esquema general de una capa a otra:

```mermaid
flowchart TD
    subgraph EXT["Mundo exterior"]
        HTTP["Navegador / API REST"]
        BD[("PostgreSQL")]
        SRV["Servicios externos<br/>pago, firma, originalidad, correo"]
    end

    subgraph MODULO["Un módulo (por ejemplo, Sustentación)"]
        PRES["Presentación<br/>controlador y rutas"]
        APL["Aplicación<br/>casos de uso"]
        DOM["Dominio<br/>entidad, reglas y contratos"]
        INF["Infraestructura<br/>repositorio y adaptadores"]
    end

    HTTP --> PRES
    PRES --> APL
    APL --> DOM
    INF -.->|"implementa los contratos"| DOM
    INF --> BD
    INF --> SRV
```

| Componente | Capa | Qué contiene |
|---|---|---|
| Controlador y rutas | Presentación | Recibe la petición HTTP y llama al caso de uso. |
| Caso de uso | Aplicación | Coordina los pasos de una operación (por ejemplo, programar una sustentación). |
| Entidad y reglas | Dominio | Reglas del reglamento: plazos, jurado, notas y estados. |
| Contratos | Dominio | Interfaces que declaran lo que el módulo necesita (guardar, cobrar, firmar, notificar). |
| Repositorios y adaptadores | Infraestructura | Implementan los contratos con una tecnología concreta. |
