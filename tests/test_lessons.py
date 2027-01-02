import pytest
from sqlalchemy.exc import IntegrityError
from models import Course, Unit, Lesson


# Helper function to create a course and a unit
def create_unit(db_session):
    course = Course(
        title="Python Basics",
        description="Introduction to Python"
    )

    db_session.add(course)
    db_session.flush()

    unit = Unit(
        title="Variables",
        course_id=course.course_id,
        position=1
    )

    db_session.add(unit)
    db_session.flush()

    return unit


# Test 1: Create a lesson successfully
def test_create_lesson(db_session):
    unit = create_unit(db_session)

    lesson = Lesson(
        title="Introduction to Variables",
        content="Variables are used to store data",
        unit_id=unit.unit_id,
        position=1
    )

    db_session.add(lesson)
    db_session.flush()

    lesson_id = lesson.lesson_id
    unit_id = unit.unit_id

    db_session.expunge_all()

    saved_lesson = db_session.get(Lesson, lesson_id)

    assert saved_lesson is not None
    assert saved_lesson.title == "Introduction to Variables"
    assert saved_lesson.content == "Variables are used to store data"
    assert saved_lesson.unit_id == unit_id
    assert saved_lesson.position == 1


# Test 2: Reject an invalid unit ID
def test_lesson_invalid_unit(db_session):
    assert db_session.get(Unit, 999999) is None

    lesson = Lesson(
        title="Introduction to Variables",
        unit_id=999999,
        position=1
    )

    db_session.add(lesson)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23503"

    db_session.rollback()


# Test 3: Reject duplicate positions in the same unit
def test_lesson_duplicate_position(db_session):
    unit = create_unit(db_session)

    lesson1 = Lesson(
        title="Introduction",
        unit_id=unit.unit_id,
        position=1
    )

    lesson2 = Lesson(
        title="Data Types",
        unit_id=unit.unit_id,
        position=1
    )

    db_session.add(lesson1)
    db_session.flush()

    db_session.add(lesson2)

    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23505"
    assert error.value.orig.diag.constraint_name == "uq_lessons_unit_position"

    db_session.rollback()


# Test 4: Allow the same position in different units
def test_lessons_same_position_different_units(db_session):
    unit1 = create_unit(db_session)

    unit2 = Unit(
        title="Loops",
        course_id=unit1.course_id,
        position=2
    )

    db_session.add(unit2)
    db_session.flush()

    lesson1 = Lesson(
        title="Introduction to Variables",
        unit_id=unit1.unit_id,
        position=1
    )

    lesson2 = Lesson(
        title="Introduction to Loops",
        unit_id=unit2.unit_id,
        position=1
    )

    db_session.add_all([lesson1, lesson2])
    db_session.flush()

    assert lesson1.lesson_id is not None
    assert lesson2.lesson_id is not None
    assert lesson1.position == lesson2.position
    assert lesson1.unit_id != lesson2.unit_id


# Test 5: Verify relationships and ordering
def test_unit_lessons_relationship(db_session):
    unit = create_unit(db_session)

    lesson1 = Lesson(
        title="Introduction",
        unit_id=unit.unit_id,
        position=1
    )

    lesson2 = Lesson(
        title="Data Types",
        unit_id=unit.unit_id,
        position=2
    )

    db_session.add_all([lesson2, lesson1])
    db_session.flush()

    unit_id = unit.unit_id

    db_session.expunge_all()

    saved_unit = db_session.get(Unit, unit_id)

    assert saved_unit is not None
    assert len(saved_unit.lessons) == 2
    assert saved_unit.lessons[0].title == "Introduction"
    assert saved_unit.lessons[1].title == "Data Types"
    assert saved_unit.lessons[0].unit.unit_id == unit_id
    assert saved_unit.lessons[1].unit.unit_id == unit_id