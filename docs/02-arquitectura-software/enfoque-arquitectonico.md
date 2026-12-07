# Enfoque arquitectónico

Se utiliza el enfoque **Clean Architecture** dentro de cada módulo del monolito.

| Elemento | Descripción aplicada al sistema |
|---|---|
| Patrón / enfoque arquitectónico | Clean Architecture (Arquitectura Limpia). |
| Objetivo | Separar las reglas del reglamento de los detalles tecnológicos y controlar las dependencias hacia el dominio. |
| ¿Qué problema resuelve? | Evita el acoplamiento entre la interfaz, las reglas de negocio (plazos, jurados, notas) y las tecnologías externas (base de datos, pagos, firma, correo). |
| Capas definidas | Presentación, Aplicación, Dominio e Infraestructura. |
| Beneficios | • Si el reglamento cambia, el cambio se hace en el dominio.<br>• Se puede cambiar el servicio de pago, de firma o de correo sin tocar las reglas.<br>• Las reglas se pueden probar sin base de datos ni servicios externos. |

```mermaid
flowchart LR
    Pres["Presentación<br/>controladores y rutas"]
    App["Aplicación<br/>casos de uso"]
    Dom["Dominio<br/>entidades, reglas y contratos"]
    Infra["Infraestructura<br/>repositorios y adaptadores"]
    Pres -->|"depende de"| App
    App -->|"depende de"| Dom
    Infra -->|"implementa contratos de"| Dom
```

**Regla de dependencia:** el código solo apunta hacia el dominio. El dominio no conoce la base de datos, el framework ni ningún servicio externo.
