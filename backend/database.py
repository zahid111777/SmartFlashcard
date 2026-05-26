from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smart_flashcard.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from models.user import User
    from models.document import Document
    from models.deck import Deck
    from models.flashcard import Flashcard
    from models.quiz_question import QuizQuestion
    from models.study_session import StudySession
    from models.concept_map import ConceptMap
    Base.metadata.create_all(bind=engine)
