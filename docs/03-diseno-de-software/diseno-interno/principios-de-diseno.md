# Principios de diseño (SOLID)

## Objetivo

Documentar cómo se aplican los principios SOLID en el backend del sistema, organizado con Clean Architecture, para que cada módulo se programe de forma uniforme y las reglas del reglamento no dependan de la tecnología.

## Contexto

- **Estilo:** monolito modular.
- **Enfoque interno:** Clean Architecture (presentación, aplicación, dominio, infraestructura).
- **Módulos de referencia:** Sustentación (reglas del reglamento) y Pagos (integración externa).

## SOLID en los módulos Sustentación y Pagos

| Principio | Dónde se aplica (capa) | Cómo se cumple en el sistema | Archivos |
|---|---|---|---|
| **S** · Responsabilidad única | Todas las capas | El controlador recibe la petición HTTP, el caso de uso coordina los pasos, la entidad aplica las reglas de la sustentación y el repositorio guarda en PostgreSQL | `sustentacion_controlador.py`, `programar_sustentacion_caso_uso.py`, `sustentacion.py`, `postgres_repositorio_sustentaciones.py` |
| **O** · Abierto/cerrado | Infraestructura | Para activar un servicio de pago externo se crea un nuevo adaptador; el caso de uso de verificación no se modifica | `verificador_pago_caja_adaptador.py`, `verificador_servicio_externo_adaptador.py` |
| **L** · Sustitución de Liskov | Infraestructura | Ambos verificadores devuelven el mismo `ResultadoVerificacion`; el caso de uso funciona igual con cualquiera | `verificador_pago_caja_adaptador.py`, `verificador_servicio_externo_adaptador.py` |
| **I** · Segregación de interfaces | Dominio | Cada interfaz tiene solo lo que el módulo necesita: `VerificadorPagos` solo verifica, `ServicioFirma` solo firma, `NotificadorExpediente` solo notifica | `verificador_pagos.py`, `servicio_firma.py`, `notificador_expediente.py` |
| **D** · Inversión de dependencias | Aplicación | El caso de uso recibe interfaces por el constructor y no conoce PostgreSQL, el servicio de firma ni el correo; las implementaciones se conectan en `sustentacion_modulo.py` | `programar_sustentacion_caso_uso.py`, `sustentacion_modulo.py` |

## Qué pasaría sin SOLID en el sistema

| Situación real | Sin SOLID | Con SOLID |
|---|---|---|
| La facultad pasa del cobro por caja al servicio de pago externo | Hay que modificar la lógica de verificación y la programación de la sustentación | Solo se activa un nuevo adaptador |
| El reglamento cambia los rangos de la escala de notas | Hay que buscar el cálculo en controladores y servicios | Está solo en `escala_vigesimal.py` |
| Se quiere probar el cálculo del resultado | Se necesita base de datos y servicio de firma | Se prueba con implementaciones en memoria |
| Cambia la herramienta de originalidad | Se modifica el módulo de Revisión | Solo se reemplaza el adaptador |

## Relación con Clean Architecture y los patrones

| Principio | Lo cumple en el proyecto |
|---|---|
| Responsabilidad única | La separación en capas de Clean Architecture |
| Abierto/cerrado y Liskov | El patrón Adapter (pagos, firma, originalidad y correo) |
| Segregación de interfaces | Los contratos del dominio (`VerificadorPagos`, `ServicioFirma`, `RepositorioSustentaciones`) |
| Inversión de dependencias | El patrón Repository y la regla de dependencia: las capas externas dependen del dominio |
