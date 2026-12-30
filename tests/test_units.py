import pytest
from sqlalchemy.exc import IntegrityError
from models import Course, Unit


def test_unit_invalid_course(db_session):

    # Arrange
    unit = Unit(
        title="Variables",
        course_id=999999,
        position=1
    )

    # Verify that the course does not exist
    assert db_session.get(Course, 999999) is None

    # Act
    db_session.add(unit)

    # Assert
    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23503"

    db_session.rollback()


def test_unit_duplicate_position(db_session):

    # Arrange
    course = Course(
        title="Python Basics",
        description="Introduction to Python"
    )

    db_session.add(course)
    db_session.flush()

    unit1 = Unit(
        title="Variables",
        course_id=course.course_id,
        position=1
    )

    unit2 = Unit(
        title="Loops",
        course_id=course.course_id,
        position=1
    )

    # Act
    db_session.add(unit1)
    db_session.flush()

    db_session.add(unit2)

    # Assert
    with pytest.raises(IntegrityError) as error:
        db_session.flush()

    assert error.value.orig.sqlstate == "23505"

    db_session.rollback()


def test_units_same_position_different_courses(db_session):

    course1 = Course(
        title="Python Basics",
        description="Introduction to Python"
    )

    course2 = Course(
        title="Java Basics",
        description="Introduction to Java"
    )

    db_session.add_all([course1, course2])
    db_session.flush()
    
    unit1 = Unit(
        title="Variables",
        course_id=course1.course_id,
        position=1
    )

    unit2 = Unit(
        title="Classes",
        course_id=course2.course_id,
        position=1
    )

    db_session.add_all([unit1, unit2])
    db_session.flush() 


  
    assert unit1.unit_id is not None
    assert unit2.unit_id is not None

    assert unit1.position == unit2.position
    assert unit1.course_id != unit2.course_id