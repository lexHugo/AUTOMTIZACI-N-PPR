from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.infrastructure.config.settings import settings

# Base declarativa para los modelos ORM de SQLAlchemy
Base = declarative_base()

# Creación del engine de SQLAlchemy con soporte para SQLite y SQL Server
db_url = settings.database_url

if db_url.startswith("sqlite"):
    engine = create_engine(
        db_url,
        echo=settings.API_DEBUG,
        connect_args={
            "check_same_thread": False,  # Permite concurrencia de hilos en FastAPI con SQLite
            "timeout": 30,
        },
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragmas(dbapi_connection, _connection_record):
        """Configura SQLite en modo WAL para acelerar inserciones y evitar bloqueos en lectura."""
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA synchronous=NORMAL;")
        cursor.execute("PRAGMA temp_store=MEMORY;")
        cursor.execute("PRAGMA cache_size=-64000;")
        cursor.execute("PRAGMA busy_timeout=30000;")
        cursor.close()
else:
    engine = create_engine(
        db_url,
        echo=settings.API_DEBUG,
        pool_pre_ping=True,  # Verifica conexiones activas antes de usarlas
        fast_executemany=True,  # Optimización específica para SQL Server / pyodbc
    )

# Fábrica de sesiones
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """
    Generador de sesión de base de datos para inyección de dependencias.
    Asegura el cierre de la sesión al finalizar la petición HTTP.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Inicializa el Data Mart creando todas las tablas en la base de datos si aún no existen.
    """
    # Importar los modelos para que SQLAlchemy los registre en Base.metadata
    import app.infrastructure.models.datamart_models  # noqa: F401
    import app.infrastructure.models.usuario_model  # noqa: F401
    Base.metadata.create_all(bind=engine)
