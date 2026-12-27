
from database import Base
from enums import UserRole
from sqlalchemy.orm import Mapped , mapped_column , relationship
from sqlalchemy import String, Enum, Text , ForeignKey, UniqueConstraint,DateTime ,func,CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True )
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum (UserRole,values_callable=lambda roles:[role.value for role in roles] ))

    enrollments : Mapped[list["Enrollment"]] = relationship(back_populates="user")
    quiz_attempts: Mapped[list["QuizAttempt"]] = relationship(back_populates="student",order_by="QuizAttempt.submitted_at",passive_deletes="all")


class Course(Base):
     __tablename__ = "courses"

     course_id: Mapped[int] = mapped_column(primary_key=True)
     title: Mapped[str] = mapped_column(String(350))
     description:  Mapped[str] = mapped_column(Text)
     
     units : Mapped[list["Unit"]] = relationship(back_populates="course", order_by="Unit.position")
     enrollments : Mapped[list["Enrollment"]] = relationship(back_populates="course")
   

class Unit(Base): 
     __tablename__ ="units"
     __table_args__ = (
    UniqueConstraint("course_id", "position", name="uq_units_course_position"),
)

     unit_id: Mapped[int] = mapped_column(primary_key=True)
     title: Mapped[str] = mapped_column(String(350))
     course_id: Mapped[int] = mapped_column(ForeignKey( "courses.course_id"))
     position : Mapped[int] = mapped_column(nullable=False)

     course :Mapped["Course"] = relationship(back_populates="units")
     lessons : Mapped[list["Lesson"]] = relationship(back_populates="unit", order_by="Lesson.position")
     quiz : Mapped[dict | None] = mapped_column(JSONB, nullable=True)
     quiz_attempts: Mapped[list["QuizAttempt"]] = relationship(back_populates="unit",order_by="QuizAttempt.submitted_at",passive_deletes="all")


class Lesson(Base):
     __tablename__ ="lessons"
     __table_args__ = (
         UniqueConstraint("unit_id", "position", name="uq_lessons_unit_position"),
     )

     lesson_id : Mapped[int]= mapped_column(primary_key=True)
     title : Mapped[str]= mapped_column(String(350))
     content: Mapped[str | None ]= mapped_column(Text, nullable=True)
     unit_id: Mapped[int] = mapped_column(ForeignKey("units.unit_id"))
     position: Mapped[int] = mapped_column(nullable=False)
     unit: Mapped["Unit"] = relationship(back_populates= "lessons")
     quiz :Mapped[dict| None] = mapped_column (JSONB, nullable=True)
     quiz_attempts: Mapped[list["QuizAttempt"]] = relationship(back_populates="lesson",order_by="QuizAttempt.submitted_at",passive_deletes="all")
     

class Enrollment(Base):
     __tablename__ = "enrollments"
     __table_args__ = (
         UniqueConstraint("user_id", "course_id", name="uq_enrollments_user_course"),
     )

     enrollment_id: Mapped[int] = mapped_column(primary_key=True)
     user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
     course_id: Mapped[int] = mapped_column(ForeignKey("courses.course_id"))

     user: Mapped["User"] = relationship(back_populates="enrollments")
     course: Mapped["Course"] = relationship(back_populates="enrollments")    

class QuizAttempt(Base):
     __tablename__ = "quiz_attempts"
     __table_args__ = (
    CheckConstraint(
        "(unit_id IS NOT NULL AND lesson_id IS NULL) OR "
        "(lesson_id IS NOT NULL AND unit_id IS NULL)",
        name="ck_quiz_attempt_one_target"
    ),
    CheckConstraint(
    "score >= 0 AND score <= total_questions "
    "AND total_questions > 0",
    name="ck_quiz_attempt_valid_score"
),)
     

     attempt_id: Mapped[int] = mapped_column(primary_key=True)
     student_id: Mapped[int] = mapped_column(ForeignKey("users.user_id",ondelete="RESTRICT"), nullable=False)
     unit_id: Mapped[int | None] = mapped_column(ForeignKey("units.unit_id",ondelete="RESTRICT"),nullable=True)
     lesson_id: Mapped[int | None] = mapped_column(ForeignKey("lessons.lesson_id",ondelete="RESTRICT",), nullable=True)
     answers: Mapped[dict] = mapped_column(JSONB,nullable=False)
     score: Mapped[int] = mapped_column(nullable=False)
     total_questions: Mapped[int] = mapped_column(nullable=False)
     submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(), nullable=False)

     student: Mapped["User"] = relationship(back_populates="quiz_attempts")
     unit: Mapped["Unit | None"] = relationship( back_populates="quiz_attempts")
     lesson: Mapped["Lesson | None"] =relationship( back_populates="quiz_attempts")

