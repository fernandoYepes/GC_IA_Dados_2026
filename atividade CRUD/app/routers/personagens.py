"""Endpoints CRUD de personagens."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.database import get_session
from app.models import Casa, Personagem, PersonagemCreate, PersonagemRead, PersonagemUpdate

router = APIRouter(prefix="/personagens", tags=["Personagens"])
SessionDep = Annotated[Session, Depends(get_session)]


def _obter_ou_criar_casa(session: Session, nome: str) -> Casa:
    casa = session.exec(select(Casa).where(func.lower(Casa.nome) == nome.lower())).first()
    if casa is not None:
        return casa

    casa = Casa(nome=nome)
    session.add(casa)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        casa = session.exec(select(Casa).where(func.lower(Casa.nome) == nome.lower())).first()
        if casa is None:
            raise
        return casa
    session.refresh(casa)
    return casa


@router.post("", response_model=PersonagemRead, status_code=status.HTTP_201_CREATED)
def criar_personagem(dados: PersonagemCreate, session: SessionDep) -> Personagem:
    casa = _obter_ou_criar_casa(session, dados.casa)
    personagem = Personagem.model_validate(dados, update={"casa_id": casa.id})
    session.add(personagem)
    session.commit()
    session.refresh(personagem)
    return personagem


@router.get("", response_model=list[PersonagemRead])
def listar_personagens(
    session: SessionDep,
    casa: str | None = Query(default=None, min_length=1),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
) -> list[Personagem]:
    statement = select(Personagem)
    if casa is not None:
        statement = statement.where(func.lower(Personagem.casa) == casa.strip().lower())
    return list(session.exec(statement.offset(offset).limit(limit)).all())


@router.get("/{personagem_id}", response_model=PersonagemRead)
def buscar_personagem(personagem_id: int, session: SessionDep) -> Personagem:
    personagem = session.get(Personagem, personagem_id)
    if personagem is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Personagem não encontrado.")
    return personagem


@router.put("/{personagem_id}", response_model=PersonagemRead)
def atualizar_personagem(
    personagem_id: int,
    dados: PersonagemUpdate,
    session: SessionDep,
) -> Personagem:
    personagem = session.get(Personagem, personagem_id)
    if personagem is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Personagem não encontrado.")

    casa = _obter_ou_criar_casa(session, dados.casa)
    personagem.sqlmodel_update(dados.model_dump(), update={"casa_id": casa.id})
    session.add(personagem)
    session.commit()
    session.refresh(personagem)
    return personagem


@router.delete("/{personagem_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_personagem(personagem_id: int, session: SessionDep) -> Response:
    personagem = session.get(Personagem, personagem_id)
    if personagem is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Personagem não encontrado.")
    session.delete(personagem)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
