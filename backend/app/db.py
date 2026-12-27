import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./jobpath.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def upgrade_schema():
    """Creates missing tables, and adds columns that JobPath 1 databases do not have yet."""
    Base.metadata.create_all(engine)
    with engine.begin() as con:
        for table in ("applications", "jobs"):
            have = {c["name"] for c in inspect(con).get_columns(table)}
            for col in Base.metadata.tables[table].columns:
                if col.name not in have:
                    default = " DEFAULT ''" if not col.nullable else ""
                    con.execute(text(f"ALTER TABLE {table} ADD COLUMN {engine.dialect.identifier_preparer.quote(col.name)} {col.type.compile(engine.dialect)}{default}"))
        # Jobs saved before posting times existed are fetched again.
        con.execute(text("DELETE FROM feed_fetches WHERE EXISTS (SELECT 1 FROM jobs) AND NOT EXISTS (SELECT 1 FROM jobs WHERE posted_at IS NOT NULL)"))
        con.execute(text("UPDATE applications SET source='You' WHERE source=''"))
