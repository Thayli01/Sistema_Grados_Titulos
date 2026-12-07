# Patrones de diseño

## Objetivo

Documentar los patrones de diseño aplicados en el backend del sistema, indicando dónde se usan, qué problema resuelven y con qué tecnología se implementan, para que el equipo programe de forma uniforme.

## Contexto

- **Estilo:** monolito modular.
- **Enfoque interno:** Clean Architecture.
- **Base:** diagrama de componentes (C4 nivel 3).

## Patrones aplicados

| Patrón | Dónde se usa | Problema que resuelve | Se implementa con | Archivos en el código |
|---|---|---|---|---|
| Adapter | Pagos → caja o servicio de pago externo | Cada forma de cobro funciona distinto y aún no está definida | Registro de recibos de caja; API REST del servicio de pago | `verificador_pagos.py`, `verificador_pago_caja_adaptador.py`, `verificador_servicio_externo_adaptador.py` |
| Adapter | Documentos y firma → firma electrónica o digital | La firma simple y la firma con validez legal funcionan distinto | Registro interno de firma; API del servicio de firma digital | `servicio_firma.py`, `firma_electronica_simple_adaptador.py`, `firma_digital_certificada_adaptador.py` |
| Adapter | Revisión → servicio de originalidad | El servicio de originalidad tiene su propia forma de entregar el informe | Carga del informe o API del servicio | `servicio_originalidad.py`, `turnitin_adaptador.py` |
| Adapter | Notificaciones → correo | El proveedor de correo puede cambiar | SMTP o API del proveedor | `notificador_expediente.py`, `notificador_correo_adaptador.py` |
| Repository | Todos los módulos → base de datos | El negocio no debe conocer SQL | PostgreSQL | `repositorio_sustentaciones.py`, `postgres_repositorio_sustentaciones.py` |
| Decorator | Catálogo académico → caché | Consultar catálogos más rápido sin modificar el repositorio | Redis | `repositorio_catalogo_con_cache.py` |
| State | Expedientes → estados del trámite | Cada tipo de trámite permite solo ciertas transiciones | Máquina de estados dentro de la entidad | `expediente.py`, `estado_expediente.py` |
| Observer | Expedientes, Revisión y Sustentación → Notificaciones e Historial | Avisar y registrar cada cambio sin que el módulo conozca a quién le interesa | Eventos de dominio en memoria | `eventos_expediente.py` |

## Cómo funciona cada patrón

| Patrón | En pocas palabras |
|---|---|
| Adapter | Traduce: el sistema dice `verificar(recibo)` y el adaptador lo convierte en la consulta propia de la caja o del servicio de pago. |
| Repository | El negocio dice `guardar(sustentacion)`; el repositorio escribe el SQL. |
| Decorator | Busca primero en Redis; si no está, consulta PostgreSQL y lo guarda en Redis para la próxima vez. |
| State | El expediente solo acepta los cambios de estado que su flujo permite; por ejemplo, no se puede sustentar sin tesis aprobada. |
| Observer | Cuando cambia el estado, el expediente publica un evento; Notificaciones envía el aviso e Historial guarda el registro. |

## Beneficio

- Cambiar la forma de pago, la firma o el correo solo afecta al adaptador.
- La caché con Redis se puede activar o retirar sin tocar las reglas de negocio.
- Los tres flujos (bachiller, tesis y TSP) comparten la misma entidad con distintas transiciones.

## Patrones previstos para siguientes iteraciones

| Patrón | Dónde se aplicaría | Cuándo |
|---|---|---|
| Factory | Expedientes → crear expedientes según su tipo | Si la creación de cada tipo se vuelve compleja |
| Facade | Comunicación entre módulos | Cuando los módulos crezcan y necesiten una única puerta de entrada |
| Adapter | Expedientes → Mesa de Partes | Si la Mesa de Partes central ofrece una API |
