# Spec 004 — Pagos: recibos, verificación y pago en línea simulado

| Campo | Valor |
|---|---|
| Estado | Borrador |
| Módulo | `pagos` (dominio y puertos) |
| Reglamento | Art. 10 b), 15 c), 24 c), 29 b), 51 b), 73 b) |

## 1. Contexto
Casi cada paso del trámite exige un recibo de pago "según TUPA". El sistema
busca eliminar el papel: el estudiante no entrega el recibo físico, lo registra
en el sistema. El sistema **no cobra dinero real**. Ofrece dos caminos hacia un
recibo VERIFICADO:

1. **Recibo de caja:** el estudiante pagó en caja, declara el número y sube el
   comprobante; personal autorizado lo contrasta con el registro de caja.
2. **Pago en línea (simulado):** el sistema inicia un pago y recibe su
   confirmación. En la demo es una pasarela simulada. La universidad usa Izipay,
   pero no hay credenciales disponibles; su adaptador queda como evolución
   futura sin tocar el dominio.

El dominio solo conoce **puertos** (interfaces); los adaptadores son intercambiables.

## 2. Conceptos de pago

| Concepto | Trámite | Artículo |
|---|---|---|
| DERECHO_GRADO_BACHILLER | Grado de bachiller | 10 b) |
| PRESENTACION_PROYECTO_TESIS | Revisión del proyecto de tesis | 15 c) |
| REVISION_TESIS | Revisión y aprobación de la tesis | 24 c) |
| DERECHO_SUSTENTACION | Sustentación de tesis | 29 b) |
| REVISION_TSP | Revisión y aprobación del TSP | 51 b) |
| DERECHO_TITULO | Título profesional (ambas modalidades) | 73 b) |

El monto de cada concepto sale del catálogo TUPA, no del código.

## 3. Estados de un recibo
`DECLARADO` -> `VERIFICADO` -> `USADO`
`DECLARADO` -> `RECHAZADO` (con motivo). Un RECHAZADO no se reutiliza.
El pago en línea confirmado nace directamente en `VERIFICADO`.

## 4. Reglas de negocio

| Código | Regla | Fuente |
|---|---|---|
| RP-01 | Un recibo se declara con número, concepto, monto, fecha de pago, titular y comprobante adjunto. Todos obligatorios. | Arts. citados |
| RP-02 | El monto debe ser mayor que cero y coincidir con el TUPA del concepto. | "según TUPA" |
| RP-03 | Un recibo solo puede usarse una vez (no en otro expediente). | Antifraude |
| RP-04 | El recibo debe corresponder al concepto que el trámite exige. | Arts. citados |
| RP-05 | El recibo debe ser del mismo titular que el solicitante. | Antifraude |
| RP-06 | Solo un recibo VERIFICADO puede usarse; un DECLARADO no habilita ningún trámite. | Control |
| RP-07 | Rechazar un recibo exige un motivo escrito. | Trazabilidad |
| RP-08 | La verificación se pide al puerto `VerificadorPagos`; el dominio no sabe si es manual, simulado o externo. | ADR-010 |
| RP-09 | Si el verificador no responde, el resultado es NO_DISPONIBLE: no se aprueba ni se rechaza. | Disponibilidad |
| RP-10 | El pago en línea se inicia por el puerto `PasarelaDePago`; su confirmación se procesa una sola vez aunque llegue repetida. | Idempotencia |

## 5. Escenarios de aceptación

### E-01 Declarar un recibo válido
- **Dado** un recibo N° 000123, concepto DERECHO_SUSTENTACION, monto TUPA, fecha, titular y comprobante
- **Cuando** el estudiante lo declara
- **Entonces** queda en estado DECLARADO

### E-02 Datos incompletos
- **Dado** un recibo sin número, sin titular, sin comprobante, o con monto 0 o negativo
- **Cuando** se intenta declarar
- **Entonces** se rechaza

### E-03 Verificar un recibo
- **Dado** un recibo DECLARADO que figura en caja con los mismos datos
- **Cuando** el personal autorizado lo verifica
- **Entonces** pasa a VERIFICADO

### E-04 Rechazar con motivo
- **Dado** un recibo DECLARADO que no figura en caja
- **Cuando** el personal lo rechaza con el motivo "no figura en caja"
- **Entonces** pasa a RECHAZADO y el estudiante ve el motivo

### E-05 Rechazar sin motivo
- **Cuando** se intenta rechazar sin escribir motivo
- **Entonces** se rechaza la operación

### E-06 Monto distinto al TUPA
- **Dado** un recibo de DERECHO_SUSTENTACION con monto menor al TUPA
- **Cuando** se declara
- **Entonces** se rechaza por MONTO_INCORRECTO

### E-07 Recibo ya usado
- **Dado** un recibo consumido por el expediente A
- **Cuando** el expediente B intenta usarlo
- **Entonces** se rechaza como YA_USADO

### E-08 Concepto equivocado
- **Dado** un recibo de PRESENTACION_PROYECTO_TESIS
- **Cuando** se intenta usar para DERECHO_SUSTENTACION
- **Entonces** se rechaza como CONCEPTO_INCORRECTO

### E-09 Titular distinto
- **Dado** un recibo a nombre de otra persona
- **Cuando** se usa en el expediente de otra
- **Entonces** se rechaza como TITULAR_DISTINTO

### E-10 Un recibo sin verificar no sirve
- **Dado** un recibo en estado DECLARADO
- **Cuando** se intenta usar para avanzar un trámite
- **Entonces** se rechaza: aún no está verificado

### E-11 Uso correcto
- **Dado** un recibo VERIFICADO, del concepto, monto y titular correctos
- **Cuando** se usa en el expediente
- **Entonces** pasa a USADO y queda asociado a ese expediente

### E-12 Verificador caído
- **Dado** que el verificador no responde
- **Cuando** se pide verificar
- **Entonces** el resultado es NO_DISPONIBLE y el recibo sigue DECLARADO

### E-13 Pago en línea confirmado
- **Dado** un pago iniciado en la pasarela simulada
- **Cuando** llega su confirmación
- **Entonces** se crea un recibo VERIFICADO con los datos del pago

### E-14 Confirmación repetida
- **Dado** un pago ya confirmado
- **Cuando** la misma confirmación llega otra vez
- **Entonces** no se crea un segundo recibo

### E-15 Pago en línea fallido
- **Dado** un pago que la pasarela reporta como fallido
- **Cuando** llega la notificación
- **Entonces** no se crea ningún recibo

### E-16 El dominio no depende del adaptador
- **Dado** cualquier adaptador que cumpla los puertos (manual, simulado, de prueba)
- **Cuando** el caso de uso los invoca
- **Entonces** funciona igual, sin cambiar el dominio

## 6. Casos límite
- Dos solicitudes simultáneas con el mismo recibo: solo una lo consume (en la base de datos se refuerza con restricción única).
- Número de recibo con espacios o minúsculas: se normaliza antes de comparar.

## 7. Supuestos por validar
| # | Supuesto |
|---|---|
| S1 | DECIDIDO: opción mixta, sin papel. El estudiante declara el recibo y el personal autorizado de la facultad lo verifica contra caja. |
| S2 | Los montos TUPA son datos del catálogo. Dato del video: bachiller S/ 290 (por confirmar con el TUPA vigente). |
| S3 | No se conoce el formato del número de recibo; se trata como texto. |
| S4 | La universidad usa Izipay, pero no hay credenciales ni sandbox. El adaptador real queda como evolución futura; la demo usa pasarela simulada. |
| S5 | El reglamento pide expediente físico (Arts. 10, 73). El flujo sin papel es una propuesta que requiere aprobación de la universidad. |

## 8. Fuera de alcance
- Cobro real y cuenta comercial de pasarela.
- Adaptador real de Izipay (documentado, no implementado).
- Conciliación contable con tesorería y devoluciones.

## 9. Trazabilidad
| Escenario | Test |
|---|---|
| (se completa al implementar) | |
