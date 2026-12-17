from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.database.base import Base
from app.database.session import session_scope


def test_metadata_and_session_work_on_sqlite() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)

    with session_scope(engine) as session:
        assert isinstance(session, Session)
        assert session.scalar(select(1)) == 1
