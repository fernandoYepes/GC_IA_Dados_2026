"""Endpoints de cadastro e consulta de casas."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.database import get_session
from app.models import Casa, CasaCreate, CasaDetail, CasaRead, Personagem, PersonagemRead

router = APIRouter(prefix="/casas", tags=["Casas"])
SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", response_model=CasaRead, status_code=status.HTTP_201_CREATED)
def criar_casa(dados: CasaCreate, session: SessionDep) -> Casa:
    existente = session.exec(
        select(Casa).where(func.lower(Casa.nome) == dados.nome.lower())
    ).first()
    if existente is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Já existe uma casa com esse nome.")

    casa = Casa.model_validate(dados)
    session.add(casa)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma casa com esse nome.",
        ) from exc
    session.refresh(casa)
    return casa


@router.get("", response_model=list[CasaRead])
def listar_casas(
    session: SessionDep,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
) -> list[Casa]:
    return list(session.exec(select(Casa).offset(offset).limit(limit)).all())


@router.get("/{casa_id}", response_model=CasaDetail)
def buscar_casa(casa_id: int, session: SessionDep) -> CasaDetail:
    casa = session.get(Casa, casa_id)
    if casa is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Casa não encontrada.")

    personagens = session.exec(select(Personagem).where(Personagem.casa_id == casa_id)).all()
    return CasaDetail(
        id=casa.id,
        nome=casa.nome,
        lema=casa.lema,
        regiao=casa.regiao,
        personagens=[PersonagemRead.model_validate(personagem) for personagem in personagens],
    )
