
from sqlalchemy import create_engine 
from sqlalchemy.orm import sessionmaker,DeclarativeBase, Session
from  config import settings
from typing import Generator

engine = create_engine(settings.database_url)                                                   

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)

class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
