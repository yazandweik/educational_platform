from datetime import datetime, timedelta, timezone

import jwt
import pytest

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from models import User
from enums import UserRole
from security import hash_password, verify_password
from auth import create_access_token, decode_access_token
from config import settings


# ==================================================
# Helper function
# ==================================================

def create_user(
    db_session: Session,
    role: UserRole = UserRole.STUDENT
) -> User:

    user = User(
        first_name="Ahmed",
        last_name="Test",
        email=f"{role.value}@example.com",
        hashed_password=hash_password("TestPassword123"),
        role=role
    )

    db_session.add(user)
    db_session.flush()

    return user


# ==================================================
# Password hashing tests
# ==================================================

def test_hash_password() -> None:

    password = "TestPassword123"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert hashed_password.startswith("$argon2")


def test_verify_correct_password() -> None:

    password = "TestPassword123"
    hashed_password = hash_password(password)

    assert verify_password(hashed_password, password) is True


def test_verify_wrong_password() -> None:

    hashed_password = hash_password("TestPassword123")

    assert verify_password(
        hashed_password,
        "WrongPassword"
    ) is False


# ==================================================
# JWT tests
# ==================================================

def test_create_and_decode_token() -> None:

    token = create_access_token(
        user_id=1,
        role="student"
    )

    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert payload["role"] == "student"
    assert "exp" in payload


def test_expired_token() -> None:

    payload = {
        "sub": "1",
        "role": "student",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=1)
    }

    token = jwt.encode(
        payload,
        settings.secret_key,
        algorithm="HS256"
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_invalid_token() -> None:

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid.token.value")


# ==================================================
# Login tests
# ==================================================

def test_successful_student_login(
    client: TestClient,
    db_session: Session
) -> None:

    student = create_user(db_session)

    response = client.post(
        "/auth/login",
        json={
            "email": student.email,
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"

    payload = decode_access_token(data["access_token"])

    assert payload["sub"] == str(student.user_id)
    assert payload["role"] == "student"


def test_successful_admin_login(
    client: TestClient,
    db_session: Session
) -> None:

    admin = create_user(db_session, UserRole.ADMIN)

    response = client.post(
        "/auth/login",
        json={
            "email": admin.email,
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"

    payload = decode_access_token(data["access_token"])

    assert payload["sub"] == str(admin.user_id)
    assert payload["role"] == "admin"


def test_login_wrong_password(
    client: TestClient,
    db_session: Session
) -> None:

    student = create_user(db_session)

    response = client.post(
        "/auth/login",
        json={
            "email": student.email,
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid email or password"
    )


def test_login_unregistered_email(
    client: TestClient
) -> None:

    response = client.post(
        "/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid email or password"
    )


def test_login_invalid_email(
    client: TestClient
) -> None:

    response = client.post(
        "/auth/login",
        json={
            "email": "invalidemail",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 422


def test_login_missing_password(
    client: TestClient
) -> None:

    response = client.post(
        "/auth/login",
        json={
            "email": "student@example.com"
        }
    )

    assert response.status_code == 422


def test_login_missing_email(
    client: TestClient
) -> None:

    response = client.post(
        "/auth/login",
        json={
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 422


# ==================================================
# Authentication and authorization tests
# ==================================================

def test_student_access_student_endpoint(
    client: TestClient,
    db_session: Session
) -> None:

    student = create_user(db_session)

    token = create_access_token(
        user_id=student.user_id,
        role=student.role.value
    )

    response = client.get(
        "/portal/test",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200


def test_student_access_admin_endpoint(
    client: TestClient,
    db_session: Session
) -> None:

    student = create_user(db_session)

    token = create_access_token(
        user_id=student.user_id,
        role=student.role.value
    )

    response = client.get(
        "/admin/test",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403


def test_admin_access_admin_endpoint(
    client: TestClient,
    db_session: Session
) -> None:

    admin = create_user(db_session, UserRole.ADMIN)

    token = create_access_token(
        user_id=admin.user_id,
        role=admin.role.value
    )

    response = client.get(
        "/admin/test",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200


def test_admin_access_student_endpoint(
    client: TestClient,
    db_session: Session
) -> None:

    admin = create_user(db_session, UserRole.ADMIN)

    token = create_access_token(
        user_id=admin.user_id,
        role=admin.role.value
    )

    response = client.get(
        "/portal/test",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "endpoint",
    ["/admin/test", "/portal/test"]
)
def test_access_without_token(
    client: TestClient,
    endpoint: str
) -> None:

    response = client.get(endpoint)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "endpoint",
    ["/admin/test", "/portal/test"]
)
def test_access_with_invalid_token(
    client: TestClient,
    endpoint: str
) -> None:

    response = client.get(
        endpoint,
        headers={
            "Authorization": "Bearer invalid.token.value"
        }
    )

    assert response.status_code == 401


def test_access_with_expired_token(
    client: TestClient
) -> None:

    payload = {
        "sub": "1",
        "role": "student",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=1)
    }

    token = jwt.encode(
        payload,
        settings.secret_key,
        algorithm="HS256"
    )

    response = client.get(
        "/portal/test",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


# ==================================================
# Complete login and authorization flow
# ==================================================

@pytest.mark.parametrize(
    "role, allowed_endpoint, forbidden_endpoint",
    [
        (UserRole.STUDENT, "/portal/test", "/admin/test"),
        (UserRole.ADMIN, "/admin/test", "/portal/test")
    ]
)
def test_complete_login_flow(
    client: TestClient,
    db_session: Session,
    role: UserRole,
    allowed_endpoint: str,
    forbidden_endpoint: str
) -> None:

    user = create_user(db_session, role)

    login_response = client.post(
        "/auth/login",
        json={
            "email": user.email,
            "password": "TestPassword123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    allowed_response = client.get(
        allowed_endpoint,
        headers=headers
    )

    assert allowed_response.status_code == 200

    forbidden_response = client.get(
        forbidden_endpoint,
        headers=headers
    )

    assert forbidden_response.status_code == 403