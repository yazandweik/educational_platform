
from models import User
from enums import UserRole
from security import hash_password, verify_password
import pytest
from sqlalchemy.exc import IntegrityError


def test_create_user(db_session):

    # Arrange: prepare a student
    password = "TestPassword123"

    student = User(
        first_name="Ahmed",
        last_name="Test",
        email="ahmed.test@example.com",
        hashed_password=hash_password(password),
        role=UserRole("student")
    )

    # Act: save the student
    db_session.add(student)
    db_session.flush()

    # Retrieve the student
    saved_student = db_session.get(User, student.user_id)

    # Assert: verify the result
    assert saved_student is not None
    assert saved_student.first_name == "Ahmed"
    assert saved_student.email == "ahmed.test@example.com"
    assert saved_student.role == UserRole("student")

    # Verify password security
    assert saved_student.hashed_password != password
    assert verify_password(saved_student.hashed_password, password)


def test_user_email_unique(db_session):
    student1 = User(
        first_name="Ahmed",
        last_name="Test",
        email="student@example.com",
        hashed_password=hash_password("Password123"),
        role=UserRole("student")
    )

    student2 = User(
        first_name="Omar",
        last_name="Test",
        email="student@example.com",
        hashed_password=hash_password("Password456"),
        role=UserRole("student")
    )
    db_session.add(student1)
    db_session.flush()

    db_session.add(student2)

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()    
