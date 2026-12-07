# Spec NNN — <Nombre de la funcionalidad>

> Una spec responde QUÉ debe hacer el sistema y CÓMO sabremos que lo hace.
> Se escribe ANTES de los tests y del código. Si algo cambia, se cambia
> primero aquí.

| Campo | Valor |
|---|---|
| Estado | Borrador / Aprobada / Implementada |
| Módulo | <módulo del sistema> |
| Historias de usuario | HU-xx |
| Requisitos funcionales | RF-xx |
| Reglamento | Art. xx, xx |

## 1. Contexto
Una o dos frases: qué problema resuelve y en qué parte del proceso encaja.

## 2. Reglas de negocio
Cada regla con su código, su texto y el artículo que la respalda.

| Código | Regla | Artículo |
|---|---|---|

## 3. Escenarios de aceptación
Formato Dado / Cuando / Entonces. Cada escenario tiene un código (E-01...)
que luego aparece en el nombre del test que lo comprueba.

### E-01 <título>
- **Dado** ...
- **Cuando** ...
- **Entonces** ...

## 4. Casos límite
Valores en el borde, entradas inválidas, situaciones raras.

## 5. Supuestos por validar
Lo que el reglamento no dice con claridad y qué decidimos mientras tanto.

## 6. Fuera de alcance
Lo que esta spec NO cubre (y dónde se cubre).

## 7. Trazabilidad
Escenario -> test que lo verifica (se completa al implementar).

| Escenario | Test |
|---|---|
