from models import Course, Unit
import pytest
from sqlalchemy.exc import IntegrityError


def test_create_course(db_session):
    
    
    course = Course(
        title="Python Basics",
        description="Introduction to Python programming"
    )

    db_session.add(course)
    db_session.flush()
    course_id = course.course_id
    db_session.expunge_all()
    saved_course = db_session.get(Course, course_id)


    assert saved_course is not None
    assert saved_course.title == "Python Basics"
    assert saved_course.description == "Introduction to Python programming"

def test_course_required_title(db_session):

    # Arrange
    course = Course(
        description="Introduction to Python programming"
    )

    # Act
    db_session.add(course)

    # Assert
    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()


def test_course_units_relationship(db_session):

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
        position=2
    )

    # Act
    db_session.add_all([unit2, unit1])
    db_session.flush()

    course_id = course.course_id
    db_session.expunge_all()

    saved_course = db_session.get(Course, course_id)

    # Assert
    assert saved_course is not None
    assert len(saved_course.units) == 2

    # Verify ordering
    assert saved_course.units[0].title == "Variables"
    assert saved_course.units[1].title == "Loops"

    # Verify reverse relationship
    assert saved_course.units[0].course.course_id == course_id
    assert saved_course.units[1].course.course_id == course_id