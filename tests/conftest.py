from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).parent


def pytest_collection_modifyitems(items):
    """Marca cada test según su carpeta: permite `pytest -m unit`, etc."""
    for item in items:
        layer = Path(item.fspath).relative_to(TESTS_DIR).parts[0]
        if layer in {"unit", "integration", "acceptance"}:
            item.add_marker(getattr(pytest.mark, layer))


@pytest.fixture(autouse=True)
def _estaticos_sin_manifest(settings):
    """En tests no se corre collectstatic: se usa el storage simple en lugar del de manifest."""
    settings.STORAGES = {
        **settings.STORAGES,
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
