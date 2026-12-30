import pytest
from sqlalchemy.exc import IntegrityError
from models import User, Course, Unit, Lesson, QuizAttempt
from enums import UserRole
from security import hash_password


# Helper function to prepare the required records
def create_quiz_data(db_session):
    student = User(
        first_name="Ahmed",
        last_name="Test",
        email="student@example.com",
        hashed_password=hash_password("TestPassword123"),
        role=UserRole.STUDENT
    )

    course = Course(
        title="Python Basics",
        description="Introduction to Python"
    )

    db_session.add_all([student, course])
    db_session.flush()

    unit = Unit(
        title="Variables",
        course_id=course.course_id,
        position=1
    )

    db_session.add(unit)
    db_session.flush()

    lesson = Lesson(
        title="Introduction to Variables",
        content="Variables store data",
        unit_id=unit.unit_id,
        position=1
    )

    db_session.add(lesson)
    db_session.flush()

    return student, unit, lesson


# Test 1: Create a unit quiz attempt
def test_create_unit_quiz_attempt(db_session):
    student, unit, lesson = create_quiz_data(db_session)

    attempt = QuizAttempt(
        student_id=student.user_id,
        unit_id=unit.unit_id,
        answers={"1": "A", "2": "B"},
        score=2,
        total_questions=2
    )

    db_session.add(attempt)
    db_session.flush()

    attempt_id = attempt.attempt_id
    unit_id = unit.unit_id

    db_session.expunge_all()

    saved_attempt = db_session.get(QuizAttempt, attempt_id)

    assert saved_attempt is not None
    assert saved_attempt.unit_id == unit_id
    assert saved_attempt.lesson_id is None
    assert saved_attempt.score == 2
    assert saved_attempt.total_questions == 2
    assert saved_attempt.answers == {"1": "A", "2": "B"}
    assert saved_attempt.submitted_at is not None


# Test 2: Create a lesson quiz attempt
def test_create_lesson_quiz_attempt(db_session):
    student, unit, lesson = create_quiz_data(db_session)

    attempt = QuizAttempt(
        student_id=student.user_id,
        lesson_id=lesson.lesson_id,
        answers={"1": "A"},
        score=1,
        total_questions=1
    )

    db_session.add(attempt)
    db_session.flush()

    assert attempt.attempt_id is not None
    assert attempt.lesson_id == lesson.lesson_id
    assert attempt.unit_id is None


# Test 3: Reject an attempt with both targets
def test_quiz_attempt_both_targets(db_session):
    student, unit, lesson = create_quiz_data(db_session)

    attempt = QuizAttempt(
        student_id=student.user_id,
        unit_id=unit.unit_id,
        lesson_id=lesson.lesson_id,
        answers={"1": "A"},
        score=1,
        total_questions=1
    )

    db_session.add(attempt)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23514"
    assert error.value.orig.diag.constraint_name == (
        "ck_quiz_attempt_one_target"
    )

    db_session.rollback()


# Test 4: Reject an attempt without a target
def test_quiz_attempt_no_target(db_session):
    student, unit, lesson = create_quiz_data(db_session)

    attempt = QuizAttempt(
        student_id=student.user_id,
        answers={"1": "A"},
        score=1,
        total_questions=1
    )

    db_session.add(attempt)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23514"
    assert error.value.orig.diag.constraint_name == (
        "ck_quiz_attempt_one_target"
    )

    db_session.rollback()


# Tests 5, 6 and 7: Reject invalid scores
@pytest.mark.parametrize(
    "score, total_questions",
    [
        (5, 3),
        (-1, 3),
        (0, 0)
    ]
)
def test_quiz_attempt_invalid_score(
    db_session, score, total_questions
):
    student, unit, lesson = create_quiz_data(db_session)

    attempt = QuizAttempt(
        student_id=student.user_id,
        unit_id=unit.unit_id,
        answers={"1": "A"},
        score=score,
        total_questions=total_questions
    )

    db_session.add(attempt)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23514"
    assert error.value.orig.diag.constraint_name == (
        "ck_quiz_attempt_valid_score"
    )

    db_session.rollback()


# Test 8: Reject an invalid student ID
def test_quiz_attempt_invalid_student(db_session):
    student, unit, lesson = create_quiz_data(db_session)

    assert db_session.get(User, 999999) is None

    attempt = QuizAttempt(
        student_id=999999,
        unit_id=unit.unit_id,
        answers={"1": "A"},
        score=1,
        total_questions=1
    )

    db_session.add(attempt)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23503"

    db_session.rollback()


# Test 9: Verify relationships
def test_quiz_attempt_relationships(db_session):
    student, unit, lesson = create_quiz_data(db_session)

    attempt = QuizAttempt(
        student_id=student.user_id,
        lesson_id=lesson.lesson_id,
        answers={"1": "A"},
        score=1,
        total_questions=1
    )

    db_session.add(attempt)
    db_session.flush()

    attempt_id = attempt.attempt_id
    student_id = student.user_id
    lesson_id = lesson.lesson_id

    db_session.expunge_all()

    saved_attempt = db_session.get(QuizAttempt, attempt_id)

    assert saved_attempt is not None
    assert saved_attempt.student.user_id == student_id
    assert saved_attempt.lesson.lesson_id == lesson_id
    assert saved_attempt.unit is None

    assert len(saved_attempt.student.quiz_attempts) == 1
    assert len(saved_attempt.lesson.quiz_attempts) == 1


# Test 10: Protect quiz attempt history
def test_delete_unit_with_quiz_attempt(db_session):
    student, unit, lesson = create_quiz_data(db_session)

    # Remove the lesson to isolate the quiz attempt constraint
    db_session.delete(lesson)
    db_session.flush()

    attempt = QuizAttempt(
        student_id=student.user_id,
        unit_id=unit.unit_id,
        answers={"1": "A"},
        score=1,
        total_questions=1
    )

    db_session.add(attempt)
    db_session.flush()

    db_session.delete(unit)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate in ("23001", "23503")
    db_session.rollback()