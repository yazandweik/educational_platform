import pytest

import pytest

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from sqlalchemy.engine import make_url

from config import settings 
from database import Base

# Import all models so their tables are registered in Base.metadata
from models import User, Course, Unit, Lesson, Enrollment, QuizAttempt


@pytest.fixture
def course_title():
    return "Python Basics"


@pytest.fixture(scope="session")
def test_engine():

    # Safety check: never run tests against the development database
    url = make_url(settings.test_database_url)

    if url.database != "educational_platform_test":
        raise RuntimeError("Wrong database! Tests must use educational_platform_test.")

    engine = create_engine(settings.test_database_url)

    # Create all database tables
    Base.metadata.create_all(bind=engine)

    yield engine

    # Remove tables after all tests finish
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

def course_title():
    return "Python Basics"
