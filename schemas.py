from pydantic import BaseModel, EmailStr ,Field,ConfigDict


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CourseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=350)
    description: str = Field(min_length=1)


class CourseUpdate(BaseModel):
    title: str | None = Field(
        default=None, min_length=1, max_length=350
    )
    description: str | None = Field(
        default=None, min_length=1
    )


class CourseResponse(BaseModel):
    course_id: int
    title: str
    description: str

    model_config = ConfigDict(from_attributes=True)