import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app():
    app = create_app()
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        JWT_SECRET_KEY="test-jwt",
        SECRET_KEY="test-secret",
    )

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def register_user(client, email="a@test.com", password="password", full_name="A"):
    return client.post("/auth/register", json={"email": email, "password": password, "full_name": full_name})


def login_user(client, email="a@test.com", password="password"):
    res = client.post("/auth/login", json={"email": email, "password": password})
    token = res.get_json().get("access_token")
    return token
