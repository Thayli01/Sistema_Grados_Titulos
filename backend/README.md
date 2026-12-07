# Backend · Sistema de Gestión de Grados y Títulos

Backend en **Python** (stack del ADR-007). Monolito modular con Clean Architecture.

## Cómo ejecutar las pruebas

```bash
cd backend
python -m venv .venv
# Windows:  .venv\Scripts\activate        Linux/Mac:  source .venv/bin/activate
pip install -r requirements.txt
pytest
```

Resultado esperado en este paso: `192 passed`.

> Si ves fallos raros después de editar un archivo muy rápido, borra las carpetas `__pycache__` y vuelve a correr.

## Estructura

```text
backend/
├── src/
│   ├── compartido/dominio/     Núcleo compartido (calendario de días hábiles, errores)
│   └── modulos/                Los 9 módulos del monolito
│       └── <modulo>/
│           ├── dominio/          reglas del reglamento y contratos
│           ├── aplicacion/       casos de uso
│           ├── infraestructura/  repositorios y adaptadores
│           ├── presentacion/     controladores y rutas
│           └── __init__.py       API pública del módulo
└── pruebas/
    ├── compartido/             pruebas del núcleo
    └── arquitectura/           pruebas que hacen cumplir la regla de dependencia
```

## Avance

| Paso | Contenido | Estado |
|---|---|---|
| 1 | Esqueleto, calendario de días hábiles, pruebas de arquitectura | Hecho |
| 2 | Módulo Expedientes (dominio): estados, flujos, plazos, historial | Hecho |
| 3 | Sustentación y Pagos | Siguiente |
| 4 | PostgreSQL y Redis | Pendiente |
| 5 | API REST con permisos | Pendiente |
| 6 | Frontend | Pendiente |
| 7 | Despliegue | Pendiente |

## Módulo Expedientes (paso 2)

| Archivo (`src/modulos/expedientes/dominio/`) | Qué contiene |
|---|---|
| `tipo_expediente.py` | Bachiller, título por tesis y título por TSP |
| `estado_expediente.py` | Catálogo de estados |
| `flujos.py` | Una tabla de transiciones por tipo (patrón State) |
| `plazos.py` | Plazos del reglamento con su artículo, y su cálculo |
| `evento_expediente.py` | Evento inmutable del historial (ADR-006) |
| `expediente.py` | Entidad: avanza de estado, aplica las 2 rondas de observaciones y el Art. 45, calcula plazos |
| `errores.py` | `TransicionInvalidaError` |

Convenciones y supuestos que debes poder explicar:

- El día de recepción **no cuenta** en un plazo (el reglamento no lo precisa).
- Art. 28: se interpreta que el plazo de 30 días hábiles es para *programar* la sustentación. Por confirmar.
- Dictamen desfavorable del bachiller (estado `OBSERVADO`): supuesto, el Art. 11 no lo regula.
- TSP desaprobado: el reglamento no lo regula; el expediente queda sin salida y `requiere_decision_de_la_facultad()` es verdadero.
