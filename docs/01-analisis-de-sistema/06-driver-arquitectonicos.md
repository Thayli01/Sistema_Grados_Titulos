# Drivers arquitectónicos

Los **drivers arquitectónicos** identificados para el sistema son los siguientes:

| ID | Driver arquitectónico | Origen | ¿Por qué influye en la arquitectura? |
|---|---|---|---|
| DA01 | El sistema debe soportar 2000 usuarios registrados, con picos de uso cerca de los plazos. | AC03 – Escalabilidad | Influye en la estrategia de escalamiento y en el uso de caché. |
| DA02 | Las consultas frecuentes deben responder con tiempos adecuados. | AC01 – Rendimiento | Influye en el acceso a datos y en qué información se guarda en memoria. |
| DA03 | El sistema debe proteger los datos personales y los documentos de cada expediente. | AC04 – Seguridad; RC08 | Influye en autenticación, autorización por expediente y almacenamiento de documentos. |
| DA04 | El sistema debe integrarse con Mesa de Partes, pagos, originalidad, firma y correo, y varios de ellos aún no están definidos. | RC05, RC06 | Obliga a desacoplar cada integración para poder cambiarla o activarla después. |
| DA05 | El frontend debe comunicarse con el backend mediante una API REST. | RC03 | Limita las alternativas de comunicación entre las partes del sistema. |
| DA06 | Los cambios del reglamento deben poder hacerse sin afectar otros módulos. | AC05; RC04 | Influye en la modularidad y en que las reglas vivan en un solo lugar. |
| DA07 | Todo acto con efecto administrativo debe quedar registrado de forma verificable. | AC06 | Influye en el modelo de datos y en cómo se guardan las transiciones de estado. |
| DA08 | La solución debe poder usarse en otras facultades de la UNSCH. | AC03 | Influye en que la facultad sea un dato del sistema y no algo fijo en el código. |
