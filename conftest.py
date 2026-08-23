import pytest

from app import app as flask_app


@pytest.fixture
def client():
    """Flask test client with TESTING mode enabled (e.g. exceptions propagate)."""
    flask_app.config.update(TESTING=True)
    with flask_app.test_client() as test_client:
        yield test_client
