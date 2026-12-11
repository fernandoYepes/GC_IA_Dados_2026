"""Modelos persistidos e schemas de entrada/saída."""

from typing import Optional

from pydantic import field_validator
from sqlmodel import Field, Relationship, SQLModel


class CasaBase(SQLModel):
    nome: str = Field(min_length=1, max_length=100)
    lema: Optional[str] = Field(default=None, max_length=255)
    regiao: Optional[str] = Field(default=None, max_length=100)

    @field_validator("nome")
    @classmethod
    def nome_nao_pode_ser_vazio(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("O nome da casa não pode ser vazio.")
        return value


class Casa(CasaBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str = Field(min_length=1, max_length=100, unique=True, index=True)
    personagens: list["Personagem"] = Relationship(back_populates="casa_rel")


class CasaCreate(CasaBase):
    pass


class CasaRead(CasaBase):
    id: int


class PersonagemBase(SQLModel):
    nome: str = Field(min_length=1, max_length=120)
    casa: str = Field(min_length=1, max_length=100)
    titulo: Optional[str] = Field(default=None, max_length=120)
    idade: Optional[int] = Field(default=None, ge=0)
    vivo: bool = True

    @field_validator("nome", "casa")
    @classmethod
    def texto_obrigatorio_nao_pode_ser_vazio(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Este campo não pode ser vazio.")
        return value


class Personagem(PersonagemBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    casa_id: int = Field(foreign_key="casa.id", index=True)
    casa_rel: Optional[Casa] = Relationship(back_populates="personagens")


class PersonagemCreate(PersonagemBase):
    pass


class PersonagemUpdate(PersonagemBase):
    """Dados completos para substituir um personagem existente (PUT)."""


class PersonagemRead(PersonagemBase):
    id: int
    casa_id: int


class CasaDetail(CasaRead):
    personagens: list[PersonagemRead] = Field(default_factory=list)
