from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models.models import (
    MaterialNomeEnum,
    MaterialStatusEnum,
    PerfilEnum,
    SolicitacaoStatusEnum,
)


class UsuarioBase(BaseModel):
    nome: str
    email: EmailStr
    perfil: PerfilEnum


class UsuarioCreate(UsuarioBase):
    senha: str


class UsuarioRead(UsuarioBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UsuarioRead


class LoginInput(BaseModel):
    email: EmailStr
    senha: str


class AlunoRead(BaseModel):
    id: int
    usuario: UsuarioRead

    model_config = ConfigDict(from_attributes=True)


class ProfessorRead(BaseModel):
    id: int
    usuario: UsuarioRead

    model_config = ConfigDict(from_attributes=True)


class SalaBase(BaseModel):
    nome: str


class SalaRead(SalaBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class CursoBase(BaseModel):
    nome: str


class CursoRead(CursoBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class MaterialBase(BaseModel):
    nome: MaterialNomeEnum
    status: MaterialStatusEnum = MaterialStatusEnum.DISPONIVEL


class MaterialRead(MaterialBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TurmaBase(BaseModel):
    curso_id: int
    professor_id: int
    sala_id: int
    aluno_ids: List[int] = []


class TurmaRead(BaseModel):
    id: int
    curso: CursoRead
    professor: ProfessorRead
    sala: SalaRead
    alunos: List[AlunoRead]

    model_config = ConfigDict(from_attributes=True)


class SolicitacaoCreate(BaseModel):
    material_id: int


class SolicitacaoRead(BaseModel):
    id: int
    usuario: UsuarioRead
    material: MaterialRead
    status: SolicitacaoStatusEnum
    codigo_liberacao: Optional[str] = None
    data_solicitacao: datetime
    data_devolucao: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CodigoRetiradaInput(BaseModel):
    codigo_liberacao: str
