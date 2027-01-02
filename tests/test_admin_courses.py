import pytest

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from auth import create_access_token
from models import Course, Unit

@pytest.fixture
def admin_headers() -> dict[str, str]:
    token = create_access_token(
        user_id=1,
        role="admin"
    )

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def student_headers() -> dict[str, str]:
    token = create_access_token(
        user_id=2,
        role="student"
    )

    return {"Authorization": f"Bearer {token}"}

def test_get_courses_without_token(
    client: TestClient
) -> None:

    response = client.get("/admin/courses")

    assert response.status_code == 401


def test_get_courses_as_student(
    client: TestClient,
    student_headers: dict[str, str]
) -> None:

    response = client.get(
        "/admin/courses",
        headers=student_headers
    )

    assert response.status_code == 403


def test_get_courses_as_admin(
    client: TestClient,
    admin_headers: dict[str, str]
) -> None:

    response = client.get(
        "/admin/courses",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_course(
    client: TestClient,
    admin_headers: dict[str, str],
    db_session: Session
) -> None:

    response = client.post(
        "/admin/courses",
        headers=admin_headers,
        json={
            "title": "Python Basics",
            "description": "Learn Python programming."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Python Basics"
    assert data["description"] == "Learn Python programming."

    course = db_session.get(Course, data["course_id"])

    assert course is not None
    assert course.title == "Python Basics"


def test_create_course_invalid_title(
    client: TestClient,
    admin_headers: dict[str, str]
) -> None:

    response = client.post(
        "/admin/courses",
        headers=admin_headers,
        json={
            "title": "",
            "description": "Learn Python programming."
        }
    )

    assert response.status_code == 422


def test_get_all_courses(
    client: TestClient,
    admin_headers: dict[str, str],
    db_session: Session
) -> None:

    course1 = Course(
        title="Python Basics",
        description="Learn Python."
    )

    course2 = Course(
        title="SQL Basics",
        description="Learn SQL."
    )

    db_session.add_all([course1, course2])
    db_session.commit()

    response = client.get(
        "/admin/courses",
        headers=admin_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["title"] == "Python Basics"
    assert data[1]["title"] == "SQL Basics"


def test_get_course_by_id(
    client: TestClient,
    admin_headers: dict[str, str],
    db_session: Session
) -> None:

    course = Course(
        title="Python Basics",
        description="Learn Python."
    )

    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    response = client.get(
        f"/admin/courses/{course.course_id}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["course_id"] == course.course_id
    assert response.json()["title"] == "Python Basics"


def test_get_course_not_found(
    client: TestClient,
    admin_headers: dict[str, str]
) -> None:

    response = client.get(
        "/admin/courses/999999",
        headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Course not found"

def test_update_course(
    client: TestClient,
    admin_headers: dict[str, str],
    db_session: Session
) -> None:

    course = Course(
        title="Python Basics",
        description="Learn Python."
    )

    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    response = client.patch(
        f"/admin/courses/{course.course_id}",
        headers=admin_headers,
        json={"title": "Advanced Python"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Advanced Python"
    assert data["description"] == "Learn Python."

    db_session.refresh(course)

    assert course.title == "Advanced Python"
    assert course.description == "Learn Python."

def test_update_course_not_found(
    client: TestClient,
    admin_headers: dict[str, str]
) -> None:

    response = client.patch(
        "/admin/courses/999999",
        headers=admin_headers,
        json={"title": "Advanced Python"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Course not found"    
def test_update_course_null_value(
    client: TestClient,
    admin_headers: dict[str, str],
    db_session: Session
) -> None:

    course = Course(
        title="Python Basics",
        description="Learn Python."
    )

    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    response = client.patch(
        f"/admin/courses/{course.course_id}",
        headers=admin_headers,
        json={
            "title": "Advanced Python",
            "description": None
        }
    )

    assert response.status_code == 422

    assert course.title == "Python Basics"
    assert course.description == "Learn Python."    

def test_delete_course(
    client: TestClient,
    admin_headers: dict[str, str],
    db_session: Session
) -> None:

    course = Course(
        title="Python Basics",
        description="Learn Python."
    )

    db_session.add(course)
    db_session.commit()

    course_id = course.course_id

    response = client.delete(
        f"/admin/courses/{course_id}",
        headers=admin_headers
    )

    assert response.status_code == 204
    assert response.content == b""

    assert db_session.get(Course, course_id) is None

def test_delete_course_not_found(
    client: TestClient,
    admin_headers: dict[str, str]
) -> None:

    response = client.delete(
        "/admin/courses/999999",
        headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Course not found"    

def test_delete_course_with_units(
    client: TestClient,
    admin_headers: dict[str, str],
    db_session: Session
) -> None:

    course = Course(
        title="Python Basics",
        description="Learn Python."
    )

    db_session.add(course)
    db_session.flush()

    unit = Unit(
        title="Introduction to Python",
        course_id=course.course_id,
        position=1
    )

    db_session.add(unit)
    db_session.commit()

    course_id = course.course_id
    unit_id = unit.unit_id

    response = client.delete(
        f"/admin/courses/{course_id}",
        headers=admin_headers
    )

    assert response.status_code == 409

    assert response.json()["detail"] == (
        "Cannot delete a course with related records"
    )

    assert db_session.get(Course, course_id) is not None
    assert db_session.get(Unit, unit_id) is not None    
