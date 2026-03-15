from contextlib import contextmanager
from typing import Any, Dict, Generator, List, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

from app.config.settings import db_config
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DatabaseConnector:

    _engine = None
    _SessionFactory = None

    @classmethod
    def _init(cls) -> None:
        if cls._engine is None:
            cls._engine = create_engine(
                db_config.url,
                pool_size=db_config.pool_size,
                pool_recycle=db_config.pool_recycle,
                pool_pre_ping=True,
                echo=False,
            )
            cls._SessionFactory = sessionmaker(bind=cls._engine, autoflush=True)
            logger.info("Database engine initialised: %s:%s/%s",
                        db_config.host, db_config.port, db_config.database)

    @classmethod
    def get_engine(cls):
        cls._init()
        return cls._engine

    @classmethod
    @contextmanager
    def get_session(cls) -> Generator[Session, None, None]:
        """Context manager that yields a SQLAlchemy Session."""
        cls._init()
        session: Session = cls._SessionFactory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @classmethod
    def execute(
        cls,
        sql: str,
        params: Optional[Dict[str, Any]] = None,
        fetch: bool = False,
    ) -> Any:
        """
        Execute a raw SQL statement.
        Use `fetch=True` to return all rows as a list of dicts.
        """
        cls._init()
        with cls._engine.connect() as conn:
            result = conn.execute(text(sql), params or {})
            if fetch:
                rows = result.mappings().all()
                return [dict(row) for row in rows]
            conn.commit()
            return result.rowcount

    @classmethod
    def execute_many(cls, sql: str, params_list: List[Dict[str, Any]]) -> int:
        """Bulk-execute an INSERT/UPDATE statement with a list of param dicts."""
        cls._init()
        total = 0
        with cls._engine.begin() as conn:
            for params in params_list:
                result = conn.execute(text(sql), params)
                total += result.rowcount
        return total
