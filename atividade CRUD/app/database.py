"""Configuração do SQLite e dependência de sessão."""

from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = "sqlite:///./cidadela.db"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)


def create_db_and_tables() -> None:
    """Cria as tabelas declaradas nos modelos."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Abre uma sessão por requisição e a fecha ao final."""
    with Session(engine) as session:
        yield session
