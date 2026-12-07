# Requisitos funcionales

## Requisitos funcionales

| ID | Requisito funcional |
|---|---|
| RF01 | El sistema debe permitir registrar la solicitud de grado de bachiller con sus documentos adjuntos. |
| RF02 | El sistema debe permitir registrar la solicitud de título eligiendo la modalidad: tesis o trabajo de suficiencia profesional. |
| RF03 | El sistema debe permitir registrar el N° de trámite de Mesa de Partes y vincularlo al expediente. |
| RF04 | El sistema debe permitir registrar y verificar el pago de los derechos mediante el N° de recibo de caja, o mediante un servicio de pago externo si se habilita. |
| RF05 | El sistema debe permitir consultar el estado, el historial de etapas y los plazos de un expediente. |
| RF06 | El sistema debe permitir almacenar las versiones del proyecto, la tesis o el trabajo, y los demás documentos del expediente. |
| RF07 | El sistema debe permitir designar y registrar al asesor y al jurado revisor de un expediente. |
| RF08 | El sistema debe permitir registrar las observaciones y el dictamen del jurado, con un máximo de dos rondas de observaciones. |
| RF09 | El sistema debe permitir registrar el informe de originalidad y no permitir avanzar sin él. |
| RF10 | El sistema debe permitir registrar el dictamen de cumplimiento de requisitos de la Comisión Dictaminadora. |
| RF11 | El sistema debe permitir programar la sustentación y publicarla en la web con la anticipación exigida. |
| RF12 | El sistema debe permitir registrar las calificaciones individuales, calcular el promedio y el resultado, y generar el acta de sustentación. |
| RF13 | El sistema debe permitir registrar las resoluciones de la Facultad y elevar el expediente a la Unidad de Certificación. |
| RF14 | El sistema debe controlar los plazos del reglamento en días hábiles y generar alertas ante su vencimiento. |
| RF15 | El sistema debe notificar a los usuarios cuando cambia el estado de un expediente. |
| RF16 | El sistema debe permitir firmar electrónicamente los dictámenes y las actas, y dejar prevista la integración con firma digital certificada. |
| RF17 | El sistema debe permitir gestionar usuarios, roles, docentes, escuelas y líneas de investigación. |
| RF18 | El sistema debe generar indicadores y reportes de expedientes por escuela y por etapa. |

---

## Relación entre historias de usuario y requisitos funcionales

| Historia de usuario | Requisitos funcionales relacionados |
|---|---|
| HU01 Solicitar grado de bachiller | RF01, RF03, RF04, RF06 |
| HU02 Solicitar título | RF02, RF03, RF04, RF06 |
| HU03 Consultar estado y plazos | RF05, RF14 |
| HU04 Subir versiones y levantar observaciones | RF06, RF08 |
| HU05 Dictaminar requisitos | RF10 |
| HU06 Designar jurado y asesor | RF07 |
| HU07 Revisar y dictaminar | RF08, RF09, RF16 |
| HU08 Consultar mis asesorados | RF05 |
| HU09 Programar sustentación | RF11, RF04 |
| HU10 Calificar la sustentación | RF12, RF16 |
| HU11 Registrar resoluciones y elevar | RF13 |
| HU12 Registrar trámite y pago | RF03, RF04 |
| HU13 Gestionar información base | RF17 |
| HU14 Recibir alertas de plazos | RF14, RF15 |
| HU15 Ver indicadores | RF18 |
