"""Database connection. SQLite needs no install; set MERIDIAN_DATABASE_URL to use PostgreSQL."""
from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import DateTime, create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.types import TypeDecorator


class Base(DeclarativeBase):
    pass


class UtcDateTime(TypeDecorator):
    """Always UTC, always time-zone aware in Python. SQLite forgets time zones, so we add UTC back on the way out."""
    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("this datetime has no time zone; use datetime.now(UTC)")
        value = value.astimezone(UTC)
        return value.replace(tzinfo=None) if dialect.name == "sqlite" else value

    def process_result_value(self, value, dialect):
        return value.replace(tzinfo=UTC) if value is not None and value.tzinfo is None else value


def utcnow() -> datetime:
    return datetime.now(UTC)


class Database:
    def __init__(self, url: str):
        self.is_sqlite = url.startswith("sqlite")
        options = {"connect_args": {"check_same_thread": False, "timeout": 15}} if self.is_sqlite else \
                  {"pool_size": 10, "max_overflow": 10, "pool_pre_ping": True,      # a dead line says nothing at all, so we need our own time limits
                   "connect_args": {"connect_timeout": 3, "tcp_user_timeout": 5000}}
        self.engine = create_engine(url, **options)
        if self.is_sqlite:
            self._teach_sqlite_manners()
        reader = self.engine.execution_options(**({"only_reads": True} if self.is_sqlite else {"postgresql_readonly": True}))
        self._writes = sessionmaker(self.engine, expire_on_commit=False)
        self._reads = sessionmaker(reader, expire_on_commit=False)

    def begin(self):
        """`with db.begin() as s:` is one transaction. It commits at the end, or undoes everything on an error."""
        return self._writes.begin()

    def read(self):
        """Same, but promises to change nothing. Readers then never wait for writers (and could use a replica one day)."""
        return self._reads.begin()

    def create_tables(self) -> None:
        from . import models  # noqa: F401  (importing registers the tables)
        with self.engine.begin() as con:
            if not self.is_sqlite:  # several copies of this server may start at the same moment: one after the other, please
                con.exec_driver_sql("SELECT pg_advisory_xact_lock(20260101)")
            Base.metadata.create_all(con)

    def _teach_sqlite_manners(self) -> None:
        @event.listens_for(self.engine, "connect")
        def on_connect(con, _):
            con.isolation_level = None  # we send BEGIN ourselves, below
            con.execute("PRAGMA foreign_keys = ON")
            con.execute("PRAGMA journal_mode = WAL")
            con.execute("PRAGMA synchronous = NORMAL")

        @event.listens_for(self.engine, "begin")
        def on_begin(con):
            # A writer queues for the write lock now, instead of failing half-way through. A reader needs no lock.
            con.exec_driver_sql("BEGIN" if con.get_execution_options().get("only_reads") else "BEGIN IMMEDIATE")
