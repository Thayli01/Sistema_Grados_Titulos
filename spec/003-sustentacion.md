# Spec 003 — Sustentación: calificación y resultado

| Campo | Valor |
|---|---|
| Estado | Borrador |
| Módulo | `sustentacion` (dominio) |
| Historias de usuario | las de sustentación y calificación (ver docs/01-analisis-de-sistema/02) |
| Reglamento | Tesis: Arts. 28, 34-45. TSP: Arts. 58-59, 61-62, 66-69 |

## 1. Contexto
Una vez aprobada la tesis (o el TSP) por el jurado revisor, la facultad programa
un acto público de sustentación. Al terminar, cada miembro del jurado califica
de forma individual; el presidente promedia las notas y el sistema determina el
resultado. Esta spec cubre únicamente la **programación válida** y el
**cálculo del resultado**. Los pagos y documentos requeridos van en la spec 004.

## 2. Reglas de negocio

| Código | Regla | Artículo |
|---|---|---|
| RN-S01 | La sustentación se realiza dentro de 30 días hábiles desde la aprobación (tesis y TSP). | 28 / 58 |
| RN-S02 | El jurado de sustentación son 3 miembros, los mismos del jurado revisor; uno es el asesor. | 36 / 61 |
| RN-S03 | Los jurados reciben los ejemplares al menos 7 días hábiles antes de la sustentación. | 38 / 63 |
| RN-S04 | La facultad publica la fecha con al menos 48 horas de anticipación. | 35 / 60 |
| RN-S05 | Si falta, con justificación, la mayoría del jurado o el sustentante, se suspende y se reprograma en las 48 horas siguientes. | 37 / 62 |
| RN-S06 | Cada miembro califica individualmente, en escala vigesimal (0 a 20). | 41 / 66 |
| RN-S07 | La nota final es el promedio de las notas individuales, en entero. Una fracción de 0,5 o más sube al entero siguiente. | 42 / 67 |
| RN-S08 | 0-10 desaprobado; 11-16 aprobado; 17-19 aprobado con mención honrosa; 20 aprobado con excelencia. | 43 / 68 |
| RN-S09 | Un trabajo puede ser aprobado con observaciones: plazo de 15 días hábiles desde la sustentación para subsanar. | 44 / 69 |
| RN-S10 | Tesis desaprobada: puede pedir nueva fecha en máximo 3 meses; si desaprueba otra vez, nuevo proyecto y tesis. | 45 |
| RN-S11 | Tesis aprobada: 30 días hábiles para continuar con el trámite del título; a los 6 meses sin hacerlo queda sin efecto. | 46 |

## 3. Escenarios de aceptación

### E-01 Promedio con redondeo hacia arriba
- **Dado** un jurado de 3 miembros con notas 14, 15 y 15
- **Cuando** se calcula la nota final
- **Entonces** el promedio es 14,67 y la nota final es **15**

### E-02 Promedio con redondeo hacia abajo
- **Dado** notas 13, 12 y 12
- **Cuando** se calcula la nota final
- **Entonces** el promedio es 12,33 y la nota final es **12**

### E-03 La fracción exacta de 0,5 sube
- **Dado** dos notas 12 y 13 (promedio 12,5)
- **Cuando** se calcula la nota final
- **Entonces** la nota final es **13** (no 12)

### E-04 El redondeo puede cambiar el resultado
- **Dado** notas 10, 11 y 11 (promedio 10,67)
- **Cuando** se calcula la nota final
- **Entonces** la nota final es 11 y el resultado es **aprobado** (truncar daría 10, desaprobado)

### E-05 Mención honrosa
- **Dado** notas 17, 17 y 16 (promedio 16,67)
- **Cuando** se calcula el resultado
- **Entonces** la nota final es 17 y el resultado es **aprobado con mención honrosa**

### E-06 Excelencia
- **Dado** notas 19, 20 y 20 (promedio 19,67)
- **Cuando** se calcula el resultado
- **Entonces** la nota final es 20 y el resultado es **aprobado con excelencia**

### E-07 Desaprobado
- **Dado** notas 8, 9 y 10
- **Cuando** se calcula el resultado
- **Entonces** la nota final es 9 y el resultado es **desaprobado**

### E-08 Nota fuera de escala
- **Dado** que un jurado ingresa la nota 21 (o -1)
- **Cuando** se registra la calificación
- **Entonces** el sistema la rechaza con un error de regla de negocio

### E-09 Calificaciones incompletas
- **Dado** un jurado de 3 miembros donde solo 2 han calificado
- **Cuando** se intenta calcular el resultado
- **Entonces** el sistema lo rechaza: faltan calificaciones

### E-10 Un miembro no puede calificar dos veces
- **Dado** que un miembro ya registró su nota
- **Cuando** intenta registrar otra
- **Entonces** el sistema la rechaza

### E-11 Quien califica debe ser del jurado
- **Dado** un usuario que no es miembro del jurado
- **Cuando** intenta calificar
- **Entonces** el sistema lo rechaza

### E-12 Programación dentro de 30 días hábiles
- **Dado** un trabajo aprobado el lunes 2024-03-04
- **Cuando** se programa la sustentación para una fecha posterior al día hábil 30 contado desde esa aprobación
- **Entonces** el sistema la rechaza por plazo vencido

### E-13 Ejemplares con 7 días hábiles de anticipación
- **Dado** ejemplares entregados al jurado un lunes
- **Cuando** se programa la sustentación con menos de 7 días hábiles de diferencia
- **Entonces** el sistema la rechaza

### E-14 Jurado de tamaño incorrecto
- **Dado** un jurado con 2 miembros (o 4)
- **Cuando** se intenta conformar la sustentación
- **Entonces** el sistema lo rechaza: se requieren 3

## 4. Casos límite
- Notas 0, 0, 0 -> 0 (desaprobado). Notas 20, 20, 20 -> 20 (excelencia).
- Frontera 10/11 y 16/17 por redondeo (E-04, E-05).
- La fecha de sustentación cae exactamente en el día hábil 30 (permitida) y en el 31 (rechazada).
- Fin de semana o feriado: no cuenta como hábil (usa `CalendarioHabil`).

## 5. Supuestos por validar
| # | Supuesto | Por qué |
|---|---|---|
| S1 | DECIDIDO: las notas individuales son enteros de 0 a 20. | El reglamento dice "sistema vigesimal" sin precisar decimales. |
| S2 | DECIDIDO: califica quien es miembro del jurado (3), incluido el presidente si es uno de ellos. Si el decano preside sin ser miembro, no califica. | El Art. 41 dice "incluido el presidente"; el Art. 36 dice que lo preside el decano, que puede o no ser miembro. |
| S3 | Con 3 notas enteras nunca aparece una fracción de exactamente 0,5; la regla se prueba con 2 notas (E-03). | Solo se verifica la función de redondeo, que debe ser correcta para cualquier cantidad. |
| S4 | TSP desaprobado: el reglamento no lo regula. El sistema no inventa un camino. | Vacío del reglamento (ver README). |
| S5 | El plazo de 7 días hábiles se cuenta desde el registro de entrega de ejemplares en el sistema. | Evidencia que la facultad debe poder mostrar. |

## 6. Fuera de alcance
- Pagos y recibo de derecho de sustentación -> spec 004.
- Documentos y firma del acta -> módulo `documentos`.
- Revisión del proyecto y dictamen -> módulo `revision`.
- Trámite posterior en Unidad de Certificación y Consejo Universitario.

## 7. Trazabilidad
| Escenario | Test |
|---|---|
| (se completa al implementar) | |
