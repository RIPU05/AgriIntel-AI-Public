"""SQLite configuration; callers control transaction boundaries."""

import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


def make_engine(url: str | None = None):
    if url is None:
        url = os.getenv("AGRIINTEL_DATABASE_URL", "sqlite:///data/local/agriintel.sqlite3")
    if url.startswith("sqlite:///") and url != "sqlite:///:memory:":
        Path(url.removeprefix("sqlite:///" )).parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite:") else {})
    if url.startswith("sqlite:"):
        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")
    return engine


def initialize(engine):
    from . import models  # noqa: F401
    Base.metadata.create_all(engine)


def session_factory(engine):
    return sessionmaker(bind=engine, expire_on_commit=False)
