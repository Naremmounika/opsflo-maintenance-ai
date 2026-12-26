
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings


database_url = make_url(settings.DATABASE_URL)
connect_args = {}

if database_url.get_backend_name() == "sqlite":
    connect_args = {"check_same_thread": False}

    if database_url.database and database_url.database != ":memory:":
        database_path = Path(database_url.database)
        database_path.parent.mkdir(parents=True, exist_ok=True)


engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
