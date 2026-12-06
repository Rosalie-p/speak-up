import os

# must be set before the app is imported
os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("JWT_SECRET", "test-secret-test-secret-test-secret-123")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Role, User
from app.security import hash_password


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    session = Session()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture()
def client(db_session):
    def override():
        yield db_session

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def make_user(db, email, role):
    user = User(email=email, name=email.split("@")[0], password_hash=hash_password("Passw0rd!"), role=role)
    db.add(user)
    db.commit()
    return user


def login(client, email):
    res = client.post("/auth/login", json={"email": email, "password": "Passw0rd!"})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture()
def officer_headers(client, db_session):
    make_user(db_session, "officer@t.test", Role.officer)
    return login(client, "officer@t.test")


@pytest.fixture()
def citizen_headers(client, db_session):
    make_user(db_session, "citizen@t.test", Role.citizen)
    return login(client, "citizen@t.test")
