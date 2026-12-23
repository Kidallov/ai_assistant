from collections.abc import Iterator

from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy import create_engine
from app.settings import settings

engine = create_engine(
    settings.database_url,
    echo=settings.sql_echo,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
