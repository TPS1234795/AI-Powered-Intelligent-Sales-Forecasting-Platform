
import os
from dotenv import load_dotenv

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables
load_dotenv()

# Select database from environment
# Defaults to SQLite if DATABASE_URL is not configured
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./salesgenie.db"
)

# Configure database connection
connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

elif not DATABASE_URL.startswith(
    ("postgresql://", "postgresql+psycopg2://")
):
    raise ValueError("Unsupported database URL")


# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)


# Create database sessions
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)


# SQLAlchemy base class
Base = declarative_base()


# FastAPI database dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Create tables and add missing columns
def ensure_schema():
    import models

    # Create missing tables
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    # Add missing columns to existing tables
    with engine.begin() as conn:
        for table in Base.metadata.sorted_tables:

            existing_columns = {
                column["name"]
                for column in inspector.get_columns(table.name)
            }

            for column in table.columns:

                if column.name not in existing_columns:

                    column_type = column.type.compile(
                        dialect=engine.dialect
                    )

                    conn.execute(
                        text(
                            f'ALTER TABLE "{table.name}" '
                            f'ADD COLUMN "{column.name}" {column_type}'
                        )
                    )


# Verify database connection
def test_connection():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return True
