from app.core.config import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

db_url = settings.DATABASE_URL
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

# For SQLite, set check_same_thread=False. For PostgreSQL, enforce fast 5s connect_timeout to prevent Render boot hangs.
is_sqlite = "sqlite" in db_url
connect_args = {"check_same_thread": False} if is_sqlite else {"connect_timeout": 5}

engine = create_engine(
    db_url,
    connect_args=connect_args,
    pool_pre_ping=True,
    pool_recycle=300,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
