import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.engine import make_url

from config import settings
from database import Base, get_db
from main import app

from models import User, Course, Unit, Lesson, Enrollment, QuizAttempt


@pytest.fixture
def course_title():
    return "Python Basics"


@pytest.fixture(scope="session")
def test_engine():

    url = make_url(settings.test_database_url)

    if url.database != "educational_platform_test":
        raise RuntimeError(
            "Wrong database! Tests must use educational_platform_test."
        )

    engine = create_engine(settings.test_database_url)

    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)

    engine.dispose()


@pytest.fixture
def db_session(test_engine):

    connection = test_engine.connect()

    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield session
    finally:
        session.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()


@pytest.fixture
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)