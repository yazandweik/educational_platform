from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from auth import require_admin
from models import Course
from schemas import CourseCreate, CourseUpdate, CourseResponse

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_admin)]
)

@router.post(
    "/courses",
    response_model=CourseResponse,
    status_code=201
)
def create_course(
    request: CourseCreate,
    db: Session = Depends(get_db)
) -> CourseResponse:

    course = Course(
        title=request.title,
        description=request.description
    )

    db.add(course)
    db.commit()
    db.refresh(course)

    return CourseResponse.model_validate(course)

@router.get("/courses", response_model=list[CourseResponse])
def get_courses(
    db: Session = Depends(get_db)
) -> list[CourseResponse]:

    courses = db.scalars(
        select(Course).order_by(Course.course_id)
    ).all()

    return [
        CourseResponse.model_validate(course)
        for course in courses
    ]

@router.get(
    "/courses/{course_id}",
    response_model=CourseResponse
)
def get_course(
    course_id: int,
    db: Session = Depends(get_db)
) -> CourseResponse:

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    return CourseResponse.model_validate(course)

@router.patch(
    "/courses/{course_id}",
    response_model=CourseResponse
)
def update_course(
    course_id: int,
    request: CourseUpdate,
    db: Session = Depends(get_db)
) -> CourseResponse:

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    update_data = request.model_dump(exclude_unset=True)

    for field, value in update_data.items():
      if value is None:
         raise HTTPException(
            status_code=422,
            detail=f"{field} cannot be null"
        )

    for field, value in update_data.items():
       setattr(course, field, value)

    db.commit()
    db.refresh(course)

    return CourseResponse.model_validate(course)


@router.delete(
    "/courses/{course_id}",
    status_code=204
)
def delete_course(
    course_id: int,
    db: Session = Depends(get_db)
) -> None:

    course = db.get(Course, course_id)

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    try:
        db.delete(course)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,#409 Conflict error
            detail="Cannot delete a course with related records"
        )

