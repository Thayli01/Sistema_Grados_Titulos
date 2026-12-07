"""Pruebas de arquitectura: hacen cumplir, con código, lo que dice la documentación.

Qué verifican (diseño-interno-de-modulos.md y Nivel3, "Reglas del monolito modular"):

  1. El DOMINIO no importa frameworks ni librerías de infraestructura, ni otras capas.
  2. La APLICACIÓN no importa infraestructura ni presentación ni frameworks.
  3. La INFRAESTRUCTURA no importa aplicación ni presentación.
  4. La PRESENTACIÓN no importa infraestructura.
  5. Un MÓDULO usa a otro solo mediante su API pública (su __init__.py),
     nunca mediante sus archivos internos.

Cómo funcionan:
  Leen el código con `ast` (sin ejecutarlo) y revisan los `import` de cada archivo.

Por qué hay pruebas "de la prueba":
  Una verificación que nunca puede fallar no demuestra nada. Por eso también se
  comprueba que el verificador SÍ detecta una violación inventada.
"""
import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src"
MODULOS = SRC / "modulos"

CAPAS = {"dominio", "aplicacion", "infraestructura", "presentacion"}

# Librerías de "mundo exterior" que el dominio y la aplicación no deben conocer.
LIBRERIAS_EXTERNAS = {"fastapi", "starlette", "sqlalchemy", "redis", "pydantic", "requests", "httpx", "psycopg2"}

# Qué NO puede importar cada capa (nombres de capa).
CAPAS_PROHIBIDAS = {
    "dominio": {"aplicacion", "infraestructura", "presentacion"},
    "aplicacion": {"infraestructura", "presentacion"},
    "infraestructura": {"aplicacion", "presentacion"},
    "presentacion": {"infraestructura"},
}
# Capas que además no pueden usar librerías externas.
SIN_LIBRERIAS_EXTERNAS = {"dominio", "aplicacion"}


# ---------------------------------------------------------------- verificador

def imports_de(codigo: str) -> list[str]:
    """Nombres completos de módulos importados en un texto de código Python."""
    arbol = ast.parse(codigo)
    nombres: list[str] = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            nombres.extend(alias.name for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0 and nodo.module:
            nombres.append(nodo.module)
    return nombres


def evaluar(capa: str | None, modulo_propio: str | None, imports: list[str]) -> list[str]:
    """Devuelve la lista de violaciones de un archivo (vacía si cumple)."""
    violaciones = []
    for nombre in imports:
        partes = nombre.split(".")

        if capa in SIN_LIBRERIAS_EXTERNAS and partes[0] in LIBRERIAS_EXTERNAS:
            violaciones.append(f"la capa {capa} no puede importar la librería externa '{nombre}'")

        if capa in CAPAS_PROHIBIDAS and partes[0] == "modulos":
            capas_usadas = CAPAS_PROHIBIDAS[capa] & set(partes)
            for prohibida in sorted(capas_usadas):
                violaciones.append(f"la capa {capa} no puede importar la capa {prohibida} ('{nombre}')")

        # Regla 5: de otro módulo solo se puede importar "modulos.<otro>", sin más niveles.
        if partes[0] == "modulos" and len(partes) >= 3 and modulo_propio and partes[1] != modulo_propio:
            violaciones.append(
                f"el módulo {modulo_propio} importa archivos internos de '{partes[1]}' ('{nombre}'); "
                f"debe usar su API pública: 'modulos.{partes[1]}'"
            )
    return violaciones


def ubicar(ruta: Path) -> tuple[str | None, str | None]:
    """A partir de la ruta de un archivo, devuelve (capa, módulo propio)."""
    partes = ruta.relative_to(SRC).parts
    capa = next((p for p in partes if p in CAPAS), None)
    modulo = partes[1] if partes[0] == "modulos" and len(partes) > 1 else None
    return capa, modulo


def archivos_del_proyecto() -> list[Path]:
    return sorted(p for p in SRC.rglob("*.py") if p.name != "__init__.py" or p.stat().st_size > 0)


# ---------------------------------------------------- 1) el código real cumple

@pytest.mark.parametrize("ruta", archivos_del_proyecto(), ids=lambda p: str(p.relative_to(SRC)))
def test_el_codigo_respeta_la_regla_de_dependencia(ruta):
    capa, modulo = ubicar(ruta)
    violaciones = evaluar(capa, modulo, imports_de(ruta.read_text(encoding="utf8")))
    assert violaciones == [], "\n".join(violaciones)


# -------------------------------------- 2) el verificador detecta violaciones

def test_detecta_una_libreria_externa_en_el_dominio():
    violaciones = evaluar("dominio", "expedientes", imports_de("import sqlalchemy"))
    assert len(violaciones) == 1 and "sqlalchemy" in violaciones[0]


def test_detecta_que_el_dominio_importe_infraestructura():
    codigo = "from modulos.expedientes.infraestructura.repo import Repo"
    violaciones = evaluar("dominio", "expedientes", imports_de(codigo))
    assert any("infraestructura" in v for v in violaciones)


def test_detecta_que_un_modulo_use_archivos_internos_de_otro():
    codigo = "from modulos.pagos.dominio.recibo_pago import ReciboPago"
    violaciones = evaluar("aplicacion", "sustentacion", imports_de(codigo))
    assert any("API pública" in v for v in violaciones)


def test_permite_usar_la_api_publica_de_otro_modulo():
    codigo = "from modulos.pagos import VerificarPagoCasoUso"
    assert evaluar("aplicacion", "sustentacion", imports_de(codigo)) == []


def test_permite_que_infraestructura_use_librerias_externas():
    assert evaluar("infraestructura", "expedientes", imports_de("import sqlalchemy")) == []


def test_permite_usar_el_nucleo_compartido_desde_cualquier_modulo():
    codigo = "from compartido.dominio.calendario_habil import CalendarioHabil"
    assert evaluar("dominio", "expedientes", imports_de(codigo)) == []
