"""Stable dates for the repository's dated course fixture, not the application clock."""
from datetime import date
import json

import pytest


@pytest.fixture
def catalogue_fixture_date(monkeypatch):
    # The bundled fixture's intakes close in December 2026. Expiry-specific
    # tests supply as_of explicitly; runtime timestamps and production stay real.
    from learning_lab import catalogue

    class FixtureDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 11, 10)

    monkeypatch.setattr(catalogue, 'date', FixtureDate)


@pytest.fixture
def available_catalogue(monkeypatch, tmp_path):
    """Lifecycle/MCP tests need stable listings, independently of intake expiry.

    Use a temporary catalogue in both parent and real MCP child processes.
    Expiry behaviour is covered separately against the unchanged dated catalogue.
    """
    from learning_lab import catalogue

    value = json.loads((catalogue.ROOT / 'catalogue/courses.json').read_text())
    for course in value['courses']:
        course.update(registration_closes=None, end_date=None)
    root = tmp_path / 'available-catalogue'
    (root / 'catalogue').mkdir(parents=True)
    path = root / 'catalogue/courses.json'
    path.write_text(json.dumps(value))
    monkeypatch.setattr(catalogue, 'ROOT', root)
    monkeypatch.setenv('LAB_CATALOGUE_FILE', str(path))
