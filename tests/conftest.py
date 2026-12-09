import pytest
from coinnest.database import initialize_database


@pytest.fixture
def db():
    conn = initialize_database(":memory:")
    yield conn
    conn.close()
