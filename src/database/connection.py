import os
import sys
from contextlib import contextmanager
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from src.models import Base

def get_default_db_dir() -> str:
    """Returns the directory path where the database file should reside."""
    if getattr(sys, 'frozen', False):
        # Running as compiled PyInstaller executable
        local_app_data = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
        app_dir = os.path.join(local_app_data, "TiffinHisab")
    else:
        # Development mode
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        app_dir = os.path.join(base_dir, "data")
    
    os.makedirs(app_dir, exist_ok=True)
    return app_dir

def get_default_db_path() -> str:
    return os.path.join(get_default_db_dir(), "tiffin_hisab.db")

_engine = None
_SessionFactory = None
_current_db_path = None

def get_engine(db_path: str = None):
    global _engine, _SessionFactory, _current_db_path
    
    if db_path is None:
        db_path = get_default_db_path()
        
    if _engine is not None and _current_db_path == db_path:
        return _engine

    _current_db_path = db_path
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    engine_url = f"sqlite:///{db_path}"
    _engine = create_engine(engine_url, echo=False, connect_args={"check_same_thread": False})

    # Enable SQLite foreign key enforcement
    @event.listens_for(_engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    _SessionFactory = sessionmaker(bind=_engine, expire_on_commit=False)
    return _engine

def init_db(db_path: str = None):
    engine = get_engine(db_path)
    Base.metadata.create_all(engine)

def get_session() -> Session:
    global _SessionFactory
    if _SessionFactory is None:
        get_engine()
    return _SessionFactory()

@contextmanager
def db_session():
    session = get_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def reset_db_connection(new_db_path: str = None):
    global _engine, _SessionFactory
    if _engine:
        _engine.dispose()
    _engine = None
    _SessionFactory = None
    return init_db(new_db_path)
