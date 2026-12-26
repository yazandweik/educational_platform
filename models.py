from database import Base
from enums import UserRole
from sqlalchemy.orm import Mapped , mapped_column 
from sqlalchemy import String, Enum


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True )
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum (UserRole,values_callable=lambda roles:[role.value for role in roles] ))