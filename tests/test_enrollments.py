import pytest
from sqlalchemy.exc import IntegrityError
from models import User, Course, Enrollment
from enums import UserRole
from security import hash_password


# Helper function to create a student
def create_student(db_session, email="student@example.com"):
    student = User(
        first_name="Ahmed",
        last_name="Test",
        email=email,
        hashed_password=hash_password("TestPassword123"),
        role=UserRole.STUDENT
    )

    db_session.add(student)
    db_session.flush()

    return student


# Helper function to create a course
def create_course(db_session, title="Python Basics"):
    course = Course(
        title=title,
        description="Introduction to programming"
    )

    db_session.add(course)
    db_session.flush()

    return course


# Test 1: Create an enrollment successfully
def test_create_enrollment(db_session):
    student = create_student(db_session)
    course = create_course(db_session)

    enrollment = Enrollment(
        user_id=student.user_id,
        course_id=course.course_id
    )

    db_session.add(enrollment)
    db_session.flush()

    enrollment_id = enrollment.enrollment_id
    user_id = student.user_id
    course_id = course.course_id

    db_session.expunge_all()

    saved_enrollment = db_session.get(
        Enrollment, enrollment_id
    )

    assert saved_enrollment is not None
    assert saved_enrollment.user_id == user_id
    assert saved_enrollment.course_id == course_id


# Test 2: Reject duplicate enrollment
def test_duplicate_enrollment(db_session):
    student = create_student(db_session)
    course = create_course(db_session)

    enrollment1 = Enrollment(
        user_id=student.user_id,
        course_id=course.course_id
    )

    enrollment2 = Enrollment(
        user_id=student.user_id,
        course_id=course.course_id
    )

    db_session.add(enrollment1)
    db_session.flush()

    db_session.add(enrollment2)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23505"
    assert error.value.orig.diag.constraint_name == (
        "uq_enrollments_user_course"
    )

    db_session.rollback()


# Test 3: Reject an invalid user ID
def test_enrollment_invalid_user(db_session):
    course = create_course(db_session)

    assert db_session.get(User, 999999) is None

    enrollment = Enrollment(
        user_id=999999,
        course_id=course.course_id
    )

    db_session.add(enrollment)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23503"

    db_session.rollback()


# Test 4: Reject an invalid course ID
def test_enrollment_invalid_course(db_session):
    student = create_student(db_session)

    assert db_session.get(Course, 999999) is None

    enrollment = Enrollment(
        user_id=student.user_id,
        course_id=999999
    )

    db_session.add(enrollment)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23503"

    db_session.rollback()


# Test 5: One student can enroll in multiple courses
def test_student_multiple_courses(db_session):
    student = create_student(db_session)

    course1 = create_course(db_session, "Python Basics")
    course2 = create_course(db_session, "Java Basics")

    enrollment1 = Enrollment(
        user_id=student.user_id,
        course_id=course1.course_id
    )

    enrollment2 = Enrollment(
        user_id=student.user_id,
        course_id=course2.course_id
    )

    db_session.add_all([enrollment1, enrollment2])
    db_session.flush()

    user_id = student.user_id

    db_session.expunge_all()

    saved_student = db_session.get(User, user_id)

    assert saved_student is not None
    assert len(saved_student.enrollments) == 2

    course_titles = {
        enrollment.course.title
        for enrollment in saved_student.enrollments
    }

    assert course_titles == {"Python Basics", "Java Basics"}


# Test 6: One course can have multiple students
def test_course_multiple_students(db_session):
    student1 = create_student(
        db_session, "student1@example.com"
    )

    student2 = create_student(
        db_session, "student2@example.com"
    )

    course = create_course(db_session)

    enrollment1 = Enrollment(
        user_id=student1.user_id,
        course_id=course.course_id
    )

    enrollment2 = Enrollment(
        user_id=student2.user_id,
        course_id=course.course_id
    )

    db_session.add_all([enrollment1, enrollment2])
    db_session.flush()

    course_id = course.course_id

    db_session.expunge_all()

    saved_course = db_session.get(Course, course_id)

    assert saved_course is not None
    assert len(saved_course.enrollments) == 2

    student_emails = {
        enrollment.user.email
        for enrollment in saved_course.enrollments
    }

    assert student_emails == {
        "student1@example.com",
        "student2@example.com"
    }