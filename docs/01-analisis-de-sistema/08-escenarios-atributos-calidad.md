# Escenarios de atributos de calidad

> Todas las cifras son **propuestas por validar** con la facultad. Parten de la hipótesis de 2000 usuarios registrados y 200 simultáneos en el pico.

## EQ-01. Rendimiento: consulta de estado y catálogos

| Elemento | Descripción |
|---|---|
| **Atributo de calidad** | Rendimiento |
| **Fuente** | Egresado, docente o autoridad de la facultad |
| **Estímulo** | El usuario consulta el estado de un expediente o un listado de catálogo. |
| **Condición** | El sistema funciona normalmente con 200 usuarios simultáneos. |
| **Respuesta esperada** | El sistema muestra la información sin errores inesperados. |
| **Medida** | **Propuesta por validar:** el 95 % de las consultas responde en 2 segundos o menos, con menos del 1 % de errores técnicos. |
| **Verificación** | Pruebas de carga que registren tiempos de respuesta, errores y usuarios simultáneos. |
| **Estado** | Pendiente de confirmar el número real de usuarios simultáneos. |

## EQ-02. Disponibilidad: continuidad del servicio

| Elemento | Descripción |
|---|---|
| **Atributo de calidad** | Disponibilidad |
| **Fuente** | Cualquier usuario del sistema |
| **Estímulo** | Un usuario realiza una operación cuando falla un servicio externo (correo, pago u originalidad). |
| **Condición** | El sistema está publicado y cuenta con monitoreo. |
| **Respuesta esperada** | Las demás operaciones siguen disponibles y lo pendiente (por ejemplo, un correo) queda en espera para reintentarse. |
| **Medida** | **Propuesta por validar:** disponibilidad mensual de 99 % durante el horario de atención de la facultad. |
| **Verificación** | Revisar los registros de monitoreo y simular la caída de cada servicio externo. |
| **Estado** | Pendiente de definir el horario de atención. |

## EQ-03. Escalabilidad: más usuarios y más facultades

| Elemento | Descripción |
|---|---|
| **Atributo de calidad** | Escalabilidad |
| **Fuente** | Incremento de usuarios o incorporación de otra facultad |
| **Estímulo** | La carga se duplica a 400 usuarios simultáneos, o se registra una nueva facultad. |
| **Condición** | Prueba con datos y configuración documentados. |
| **Respuesta esperada** | El sistema responde dentro de los límites acordados y la nueva facultad se incorpora sin tocar las reglas del dominio. |
| **Medida** | **Propuesta por validar:** con 400 usuarios simultáneos, el 95 % de respuestas bajo 3 segundos y menos del 1 % de errores; la nueva facultad se da de alta solo con datos de configuración. |
| **Verificación** | Aumentar la carga progresivamente y revisar que "facultad" sea un dato y no código. |
| **Estado** | Pendiente de confirmar la infraestructura de prueba. |

## EQ-04. Seguridad: acceso a documentos de un expediente

| Elemento | Descripción |
|---|---|
| **Atributo de calidad** | Seguridad |
| **Fuente** | Usuario sin sesión, con credenciales inválidas o sin relación con el expediente |
| **Estímulo** | Intenta ver o modificar documentos, notas o dictámenes de un expediente que no le corresponde. |
| **Condición** | Se realizan pruebas sobre las operaciones protegidas. |
| **Respuesta esperada** | El sistema rechaza la operación, no ejecuta el cambio y no expone datos personales. |
| **Medida** | Rechazar el 100 % de los intentos no autorizados de las pruebas definidas, sin exponer datos sensibles en las respuestas. |
| **Verificación** | Pruebas de acceso autorizado y no autorizado por rol y por expediente. |
| **Estado** | Pendiente de definir la matriz de permisos por rol. |

## EQ-05. Mantenibilidad: cambio de una regla del reglamento

| Elemento | Descripción |
|---|---|
| **Atributo de calidad** | Mantenibilidad |
| **Fuente** | Equipo de desarrollo |
| **Estímulo** | Se modifica un plazo, la escala de calificación o la composición del jurado en el reglamento. |
| **Condición** | El sistema está organizado en módulos y cuenta con pruebas de las reglas. |
| **Respuesta esperada** | El cambio se concentra en el dominio del módulo responsable sin afectar funciones no relacionadas. |
| **Medida** | Las pruebas del módulo modificado y las de regresión acordadas deben aprobarse, y el cambio debe tocar un solo lugar del código. |
| **Verificación** | Revisar el cambio, ejecutar las pruebas e inspeccionar las dependencias entre módulos. |
| **Estado** | Pendiente de definir las pruebas obligatorias. |

## EQ-06. Trazabilidad: registro de actos del expediente

| Elemento | Descripción |
|---|---|
| **Atributo de calidad** | Trazabilidad |
| **Fuente** | Cualquier usuario que realiza una acción sobre un expediente |
| **Estímulo** | Se cambia el estado, se emite un dictamen, se registra una calificación o una resolución. |
| **Condición** | El sistema funciona normalmente. |
| **Respuesta esperada** | La acción queda registrada con usuario, fecha y hora, estado anterior y estado nuevo, sin posibilidad de modificarse. |
| **Medida** | El 100 % de las transiciones de las pruebas queda registrado y los registros no pueden editarse ni borrarse desde la aplicación. |
| **Verificación** | Ejecutar un flujo completo y comparar el historial con las acciones realizadas. |
| **Estado** | Pendiente de definir el periodo de conservación de los registros. |

## Resumen de escenarios

| Código | Atributo de calidad | Qué se busca comprobar |
|---|---|---|
| EQ-01 | Rendimiento | Que las consultas respondan dentro del tiempo establecido. |
| EQ-02 | Disponibilidad | Que el sistema siga operando si falla un servicio externo. |
| EQ-03 | Escalabilidad | Que soporte más usuarios y otras facultades. |
| EQ-04 | Seguridad | Que nadie acceda a lo que no le corresponde. |
| EQ-05 | Mantenibilidad | Que un cambio del reglamento afecte un solo lugar. |
| EQ-06 | Trazabilidad | Que todo acto quede registrado. |
