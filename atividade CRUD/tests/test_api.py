"""Testes da API usando um SQLite em memória isolado."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import SQLModel, Session, create_engine

from app import main as main_module
from app.database import get_session
from app.main import app


@pytest.fixture()
def client(monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(test_engine)
    # O lifespan não deve criar ou tocar no arquivo SQLite da aplicação durante os testes.
    monkeypatch.setattr(main_module, "create_db_and_tables", lambda: None)

    def get_test_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    SQLModel.metadata.drop_all(test_engine)
    test_engine.dispose()


def payload(nome="Arya Stark", casa="Stark", **extra):
    dados = {"nome": nome, "casa": casa, "titulo": "Ninguém", "idade": 18, "vivo": True}
    dados.update(extra)
    return dados


def test_criar_personagem_e_vincular_casa(client):
    response = client.post("/personagens", json=payload())
    assert response.status_code == 201
    assert response.json()["nome"] == "Arya Stark"
    assert response.json()["casa"] == "Stark"
    assert response.json()["casa_id"] == 1

    casa = client.get("/casas/1")
    assert casa.status_code == 200
    assert [p["nome"] for p in casa.json()["personagens"]] == ["Arya Stark"]


@pytest.mark.parametrize(
    "dados",
    [
        {"nome": "Arya", "casa": "Stark", "idade": -1},
        {"casa": "Stark", "idade": 18},
        {"nome": "Arya", "idade": 18},
    ],
)
def test_validacao_422(client, dados):
    assert client.post("/personagens", json=dados).status_code == 422


def test_listagem_filtro_case_insensitive_e_paginacao(client):
    client.post("/personagens", json=payload("Arya Stark", "Stark"))
    client.post("/personagens", json=payload("Robb Stark", "Stark"))
    client.post("/personagens", json=payload("Tyrion Lannister", "Lannister"))

    todos = client.get("/personagens")
    assert todos.status_code == 200
    assert len(todos.json()) == 3

    stark = client.get("/personagens", params={"casa": "sTaRk"})
    assert [p["nome"] for p in stark.json()] == ["Arya Stark", "Robb Stark"]

    pagina = client.get("/personagens", params={"offset": 1, "limit": 1})
    assert len(pagina.json()) == 1
    assert pagina.json()[0]["nome"] == "Robb Stark"


def test_buscar_personagem_200_e_404(client):
    criado = client.post("/personagens", json=payload()).json()
    assert client.get(f"/personagens/{criado['id']}").status_code == 200
    assert client.get("/personagens/999").status_code == 404


def test_atualizar_personagem_200_e_404(client):
    criado = client.post("/personagens", json=payload()).json()
    atualizado = client.put(
        f"/personagens/{criado['id']}",
        json=payload("Arya Stark", "Stark", titulo="Exploradora", idade=19),
    )
    assert atualizado.status_code == 200
    assert atualizado.json()["titulo"] == "Exploradora"
    assert atualizado.json()["idade"] == 19
    assert client.put("/personagens/999", json=payload()).status_code == 404


def test_remover_personagem_204_e_404(client):
    criado = client.post("/personagens", json=payload()).json()
    removido = client.delete(f"/personagens/{criado['id']}")
    assert removido.status_code == 204
    assert removido.content == b""
    assert client.delete(f"/personagens/{criado['id']}").status_code == 404


def test_criar_e_listar_casas_com_paginacao(client):
    stark = client.post(
        "/casas", json={"nome": "Stark", "lema": "O Inverno Está Chegando", "regiao": "Norte"}
    )
    lannister = client.post(
        "/casas", json={"nome": "Lannister", "lema": "Ouça-me Rugir", "regiao": "Terras Ocidentais"}
    )
    assert stark.status_code == 201
    assert lannister.status_code == 201
    assert len(client.get("/casas").json()) == 2
    assert len(client.get("/casas", params={"offset": 1, "limit": 1}).json()) == 1
    assert client.get("/casas/999").status_code == 404

