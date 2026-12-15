"""Protege los límites del hexágono: el núcleo no puede depender de infraestructura."""

import ast
from pathlib import Path

import pytest

TURNOS_DIR = Path(__file__).resolve().parents[2] / "turnos"

FORBIDDEN_IN_HEXAGON = ("django", "psycopg", "requests", "turnos.adapters")
FORBIDDEN_IN_DOMAIN = (*FORBIDDEN_IN_HEXAGON, "turnos.application")


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(), filename=str(path))
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            modules.add(node.module)
    return modules


def python_files(layer: str) -> list[Path]:
    return sorted((TURNOS_DIR / layer).rglob("*.py"))


def violations(files: list[Path], forbidden: tuple[str, ...]) -> list[str]:
    return [
        f"{file.relative_to(TURNOS_DIR.parent)} importa {module}"
        for file in files
        for module in imported_modules(file)
        if any(module == f or module.startswith(f + ".") for f in forbidden)
    ]


@pytest.mark.parametrize(
    ("layer", "forbidden"),
    [("domain", FORBIDDEN_IN_DOMAIN), ("application", FORBIDDEN_IN_HEXAGON)],
)
def test_el_hexagono_no_depende_de_infraestructura(layer, forbidden):
    assert violations(python_files(layer), forbidden) == []
