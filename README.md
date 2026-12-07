# Sistema de Gestión de Grados y Títulos

## Nombre
[Completar con los nombres de los integrantes]

## Descripción
Sistema web académico que apoya a la **Facultad de Ingeniería de Minas, Geología y Civil de la UNSCH** en el trámite del **Grado de Bachiller** y del **Título Profesional** (por tesis y por trabajo de suficiencia profesional), reflejando los pasos, responsables y plazos del reglamento vigente.

## Caso de estudio
Reglamento General de Grados Académicos y Títulos Profesionales de la UNSCH (RCU N.° 3403-2024-UNSCH-CU).

## Curso
Arquitectura de Software · Docente: Ing. Lizbeth Jaico Quispe

---

## Alcance del sistema

| Zona | Qué incluye |
|---|---|
| **Dentro del sistema** | Presentación de la solicitud y documentos, revisión en la Escuela y en la Comisión Dictaminadora, designación de asesor y jurado, revisión de proyecto/tesis/TSP, sustentación y calificación, resoluciones de la Facultad, control de plazos, notificaciones y reportes |
| **Frontera (se conecta, no se controla)** | Mesa de Partes central, cobro por caja o servicio de pago, servicio de originalidad, firma digital, correo electrónico |
| **Fuera del sistema** | Revisión central, conferimiento del grado o título por el Consejo Universitario, emisión del diploma, subida al repositorio y registro en SUNEDU |

## Estructura de la documentación

| Carpeta | Contenido |
|---|---|
| `docs/01-analisis-de-sistema` | Actores, historias de usuario, requisitos, atributos de calidad, restricciones, drivers, decisiones arquitectónicas y escenarios de calidad |
| `docs/02-arquitectura-software` | Arquitectura inicial, estilo, enfoque y componentes |
| `docs/03-diseño-de-software` | Diseño interno de módulos, patrones de diseño y principios SOLID |
| `docs/04-modelo-c4` | Niveles 1 al 4 del modelo C4 |
| `backend` | Código del backend en Python y sus pruebas (ver `backend/README.md`) |

> Los diagramas están escritos en **Mermaid** y se visualizan directamente en GitHub. Si se necesita una imagen, se pueden redibujar en draw.io con el mismo contenido.

## Supuestos y datos por validar

| # | Tema | Estado |
|---|---|---|
| 1 | Servicio de pago externo: lo mencionó una docente de forma verbal; falta confirmar proveedor y si la facultad puede usarlo. Hoy el cobro es por caja | Por confirmar |
| 2 | Mesa de Partes central: falta saber si ofrece una API; mientras tanto el N° de trámite se registra manualmente | Por confirmar |
| 3 | Los 2000 usuarios: se asume **2000 registrados y 200 simultáneos en el pico** (10 %) | Por validar con datos reales |
| 4 | Quién administra el sistema en la facultad (secretaría de Decanato, Unidad de Investigación u otra) | Por confirmar |
| 5 | Si la Comisión Dictaminadora es de la Facultad o central (se asume de la Facultad por los Arts. 11 y 74) | Por confirmar |
| 6 | Si el Decano preside la sustentación sin ser miembro del jurado, se asume que **solo califican los 3 miembros del jurado** (Arts. 36 y 41) | Supuesto |
| 7 | El reglamento no regula qué ocurre si se desaprueba la sustentación de un trabajo de suficiencia profesional | Vacío del reglamento |
| 8 | Calendario de días hábiles y feriados oficiales de la UNSCH | Por obtener |
| 9 | Acceso de la facultad a Turnitin y forma de obtener el informe de similitud | Por confirmar |
| 10 | Viabilidad de la firma digital certificada (p. ej. Firma Perú); por ahora se diseña como punto de integración | Por confirmar |
| 11 | Stack tecnológico: Python con FastAPI, Vue 3, PostgreSQL y Redis (ADR-007), todo software libre | Cerrado |
| 13 | En la demostración, Mesa de Partes, pago, originalidad y firma usan adaptadores simulados (ADR-010) | Decisión |
| 12 | **Despliegue:** el docente indicó que el sistema deberá desplegarse. Se define en una fase posterior | Pendiente |
