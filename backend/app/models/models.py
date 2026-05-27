import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship

from app.db.database import Base


class PerfilEnum(str, enum.Enum):
    ADMIN = "ADMIN"
    PROFESSOR = "PROFESSOR"
    ALUNO = "ALUNO"


class MaterialNomeEnum(str, enum.Enum):
    ARMARIO = "Armário"
    PILHAO = "Pilhão"
    CHAVE = "Chave"
    CONTROLE = "Controle"


class MaterialStatusEnum(str, enum.Enum):
    DISPONIVEL = "DISPONIVEL"
    INDISPONIVEL = "INDISPONIVEL"


class SolicitacaoStatusEnum(str, enum.Enum):
    PENDENTE = "PENDENTE"
    APROVADO = "APROVADO"
    REPROVADO = "REPROVADO"
    RETIRADO = "RETIRADO"
    DEVOLVIDO = "DEVOLVIDO"


turma_alunos = Table(
    "turma_alunos",
    Base.metadata,
    Column("turma_id", Integer, ForeignKey("turmas.id"), primary_key=True),
    Column("aluno_id", Integer, ForeignKey("alunos.id"), primary_key=True),
)


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    perfil = Column(Enum(PerfilEnum), nullable=False)

    aluno = relationship("Aluno", back_populates="usuario", uselist=False)
    professor = relationship("Professor", back_populates="usuario", uselist=False)
    solicitacoes = relationship("Solicitacao", back_populates="usuario")


class Aluno(Base):
    __tablename__ = "alunos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), unique=True, nullable=False)

    usuario = relationship("Usuario", back_populates="aluno")
    turmas = relationship("Turma", secondary=turma_alunos, back_populates="alunos")


class Professor(Base):
    __tablename__ = "professores"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), unique=True, nullable=False)

    usuario = relationship("Usuario", back_populates="professor")
    turmas = relationship("Turma", back_populates="professor")


class Sala(Base):
    __tablename__ = "salas"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), unique=True, nullable=False)

    turmas = relationship("Turma", back_populates="sala")


class Curso(Base):
    __tablename__ = "cursos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), unique=True, nullable=False)

    turmas = relationship("Turma", back_populates="curso")


class Material(Base):
    __tablename__ = "materiais"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(Enum(MaterialNomeEnum), nullable=False)
    status = Column(Enum(MaterialStatusEnum), nullable=False, default=MaterialStatusEnum.DISPONIVEL)

    solicitacoes = relationship("Solicitacao", back_populates="material")


class Turma(Base):
    __tablename__ = "turmas"

    id = Column(Integer, primary_key=True, index=True)
    curso_id = Column(Integer, ForeignKey("cursos.id"), nullable=False)
    professor_id = Column(Integer, ForeignKey("professores.id"), nullable=False)
    sala_id = Column(Integer, ForeignKey("salas.id"), nullable=False)

    curso = relationship("Curso", back_populates="turmas")
    professor = relationship("Professor", back_populates="turmas")
    sala = relationship("Sala", back_populates="turmas")
    alunos = relationship("Aluno", secondary=turma_alunos, back_populates="turmas")


class Solicitacao(Base):
    __tablename__ = "solicitacoes"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    material_id = Column(Integer, ForeignKey("materiais.id"), nullable=False)
    status = Column(Enum(SolicitacaoStatusEnum), nullable=False, default=SolicitacaoStatusEnum.PENDENTE)
    codigo_liberacao = Column(String(6), nullable=True)
    data_solicitacao = Column(DateTime, nullable=False, default=datetime.utcnow)
    data_devolucao = Column(DateTime, nullable=True)

    usuario = relationship("Usuario", back_populates="solicitacoes")
    material = relationship("Material", back_populates="solicitacoes")
