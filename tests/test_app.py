import pytest
from app import create_app
from app.db import get_certificate

@pytest.fixture
def app(tmp_path): return create_app({'TESTING':True,'DB_PATH':str(tmp_path/'t.db'),'SIGNING_KEY':b'x'*32})

@pytest.fixture
def client(app): return app.test_client()
