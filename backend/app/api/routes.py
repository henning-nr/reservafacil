import random
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin, require_user
from app.core.security import create_access_token, get_password_hash, verify_password
from app.db.database import get_db
from app.models.models import (
    Aluno,
    Curso,
    Material,
    MaterialStatusEnum,
    PerfilEnum,
    Professor,
    Sala,
    Solicitacao,
    SolicitacaoStatusEnum,
    Turma,
    Usuario,
)
from app.schemas.schemas import (
    AlunoRead,
    CodigoRetiradaInput,
    CursoBase,
    CursoRead,
    LoginInput,
    MaterialBase,
    MaterialRead,
    ProfessorRead,
    SalaBase,
    SalaRead,
    SolicitacaoCreate,
    SolicitacaoRead,
    Token,
    TurmaBase,
    TurmaRead,
    UsuarioCreate,
    UsuarioRead,
)

router = APIRouter()


@router.post("/auth/register", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def register(payload: UsuarioCreate, db: Session = Depends(get_db)):
    existing = db.query(Usuario).filter(Usuario.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email já cadastrado")

    user = Usuario(
        nome=payload.nome,
        email=payload.email,
        senha_hash=get_password_hash(payload.senha),
        perfil=payload.perfil,
    )
    db.add(user)
    db.flush()

    if payload.perfil == PerfilEnum.ALUNO:
        db.add(Aluno(usuario_id=user.id))
    elif payload.perfil == PerfilEnum.PROFESSOR:
        db.add(Professor(usuario_id=user.id))

    db.commit()
    db.refresh(user)
    return user


@router.post("/auth/login", response_model=Token)
def login(payload: LoginInput, db: Session = Depends(get_db)):
    user = db.query(Usuario).filter(Usuario.email == payload.email).first()
    if not user or not verify_password(payload.senha, user.senha_hash):
        raise HTTPException(status_code=401, detail="Credenciais inválidas")
    token = create_access_token({"sub": str(user.id), "perfil": user.perfil.value})
    return {"access_token": token, "token_type": "bearer", "user": user}


@router.get("/alunos", response_model=list[AlunoRead])
def list_alunos(db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    return db.query(Aluno).all()


@router.get("/professores", response_model=list[ProfessorRead])
def list_professores(db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    return db.query(Professor).all()


@router.post("/salas", response_model=SalaRead, status_code=status.HTTP_201_CREATED)
def create_sala(payload: SalaBase, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    sala = Sala(nome=payload.nome)
    db.add(sala)
    db.commit()
    db.refresh(sala)
    return sala


@router.get("/salas", response_model=list[SalaRead])
def list_salas(db: Session = Depends(get_db), __: Usuario = Depends(get_current_user)):
    return db.query(Sala).all()


@router.post("/cursos", response_model=CursoRead, status_code=status.HTTP_201_CREATED)
def create_curso(payload: CursoBase, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    curso = Curso(nome=payload.nome)
    db.add(curso)
    db.commit()
    db.refresh(curso)
    return curso


@router.get("/cursos", response_model=list[CursoRead])
def list_cursos(db: Session = Depends(get_db), __: Usuario = Depends(get_current_user)):
    return db.query(Curso).all()


@router.post("/materiais", response_model=MaterialRead, status_code=status.HTTP_201_CREATED)
def create_material(payload: MaterialBase, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    material = Material(nome=payload.nome, status=payload.status)
    db.add(material)
    db.commit()
    db.refresh(material)
    return material


@router.get("/materiais", response_model=list[MaterialRead])
def list_materiais(db: Session = Depends(get_db), __: Usuario = Depends(get_current_user)):
    return db.query(Material).all()


@router.put("/materiais/{material_id}", response_model=MaterialRead)
def update_material(material_id: int, payload: MaterialBase, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Material não encontrado")
    material.nome = payload.nome
    material.status = payload.status
    db.commit()
    db.refresh(material)
    return material


@router.delete("/materiais/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_material(material_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Material não encontrado")
    db.delete(material)
    db.commit()


@router.post("/turmas", response_model=TurmaRead, status_code=status.HTTP_201_CREATED)
def create_turma(payload: TurmaBase, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    curso = db.query(Curso).filter(Curso.id == payload.curso_id).first()
    professor = db.query(Professor).filter(Professor.id == payload.professor_id).first()
    sala = db.query(Sala).filter(Sala.id == payload.sala_id).first()
    if not curso or not professor or not sala:
        raise HTTPException(status_code=400, detail="Curso, professor ou sala inválidos")

    turma = Turma(curso_id=payload.curso_id, professor_id=payload.professor_id, sala_id=payload.sala_id)
    if payload.aluno_ids:
        alunos = db.query(Aluno).filter(Aluno.id.in_(payload.aluno_ids)).all()
        turma.alunos = alunos

    db.add(turma)
    db.commit()
    db.refresh(turma)
    return turma


@router.get("/turmas", response_model=list[TurmaRead])
def list_turmas(db: Session = Depends(get_db), __: Usuario = Depends(get_current_user)):
    return db.query(Turma).all()


@router.get("/turmas/minha", response_model=list[TurmaRead])
def minha_turma(db: Session = Depends(get_db), user: Usuario = Depends(require_user)):
    if user.perfil == PerfilEnum.PROFESSOR and user.professor:
        return db.query(Turma).filter(Turma.professor_id == user.professor.id).all()
    if user.perfil == PerfilEnum.ALUNO and user.aluno:
        return user.aluno.turmas
    return []


@router.post("/solicitacoes", response_model=SolicitacaoRead, status_code=status.HTTP_201_CREATED)
def solicitar_material(payload: SolicitacaoCreate, db: Session = Depends(get_db), user: Usuario = Depends(require_user)):
    material = db.query(Material).filter(Material.id == payload.material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Material não encontrado")
    if material.status != MaterialStatusEnum.DISPONIVEL:
        raise HTTPException(status_code=400, detail="Material indisponível")

    solicitacao = Solicitacao(usuario_id=user.id, material_id=payload.material_id)
    db.add(solicitacao)
    db.commit()
    db.refresh(solicitacao)
    return solicitacao


@router.get("/solicitacoes/minhas", response_model=list[SolicitacaoRead])
def minhas_solicitacoes(db: Session = Depends(get_db), user: Usuario = Depends(require_user)):
    return db.query(Solicitacao).filter(Solicitacao.usuario_id == user.id).order_by(Solicitacao.id.desc()).all()


@router.get("/solicitacoes/pendentes", response_model=list[SolicitacaoRead])
def listar_pendentes(db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    return db.query(Solicitacao).filter(Solicitacao.status == SolicitacaoStatusEnum.PENDENTE).order_by(Solicitacao.id.desc()).all()


@router.get("/solicitacoes", response_model=list[SolicitacaoRead])
def listar_todas(db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    return db.query(Solicitacao).order_by(Solicitacao.id.desc()).all()


@router.post("/solicitacoes/{solicitacao_id}/aprovar", response_model=SolicitacaoRead)
def aprovar_solicitacao(solicitacao_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    solicitacao = db.query(Solicitacao).filter(Solicitacao.id == solicitacao_id).first()
    if not solicitacao:
        raise HTTPException(status_code=404, detail="Solicitação não encontrada")
    if solicitacao.status != SolicitacaoStatusEnum.PENDENTE:
        raise HTTPException(status_code=400, detail="Solicitação já processada")

    solicitacao.status = SolicitacaoStatusEnum.APROVADO
    solicitacao.codigo_liberacao = f"{random.randint(0, 999999):06d}"
    db.commit()
    db.refresh(solicitacao)
    return solicitacao


@router.post("/solicitacoes/{solicitacao_id}/reprovar", response_model=SolicitacaoRead)
def reprovar_solicitacao(solicitacao_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_admin)):
    solicitacao = db.query(Solicitacao).filter(Solicitacao.id == solicitacao_id).first()
    if not solicitacao:
        raise HTTPException(status_code=404, detail="Solicitação não encontrada")
    if solicitacao.status != SolicitacaoStatusEnum.PENDENTE:
        raise HTTPException(status_code=400, detail="Solicitação já processada")

    solicitacao.status = SolicitacaoStatusEnum.REPROVADO
    db.commit()
    db.refresh(solicitacao)
    return solicitacao


@router.post("/solicitacoes/{solicitacao_id}/retirar", response_model=SolicitacaoRead)
def retirar_material(
    solicitacao_id: int,
    payload: CodigoRetiradaInput,
    db: Session = Depends(get_db),
    user: Usuario = Depends(require_user),
):
    solicitacao = (
        db.query(Solicitacao)
        .filter(Solicitacao.id == solicitacao_id, Solicitacao.usuario_id == user.id)
        .first()
    )
    if not solicitacao:
        raise HTTPException(status_code=404, detail="Solicitação não encontrada")
    if solicitacao.status != SolicitacaoStatusEnum.APROVADO:
        raise HTTPException(status_code=400, detail="Solicitação não aprovada")
    if solicitacao.codigo_liberacao != payload.codigo_liberacao:
        raise HTTPException(status_code=400, detail="Código inválido")

    solicitacao.status = SolicitacaoStatusEnum.RETIRADO
    solicitacao.material.status = MaterialStatusEnum.INDISPONIVEL
    db.commit()
    db.refresh(solicitacao)
    return solicitacao


@router.post("/solicitacoes/{solicitacao_id}/devolver", response_model=SolicitacaoRead)
def devolver_material(solicitacao_id: int, db: Session = Depends(get_db), user: Usuario = Depends(require_user)):
    solicitacao = (
        db.query(Solicitacao)
        .filter(Solicitacao.id == solicitacao_id, Solicitacao.usuario_id == user.id)
        .first()
    )
    if not solicitacao:
        raise HTTPException(status_code=404, detail="Solicitação não encontrada")
    if solicitacao.status != SolicitacaoStatusEnum.RETIRADO:
        raise HTTPException(status_code=400, detail="Solicitação não está em retirada")

    solicitacao.status = SolicitacaoStatusEnum.DEVOLVIDO
    solicitacao.data_devolucao = datetime.utcnow()
    solicitacao.material.status = MaterialStatusEnum.DISPONIVEL
    db.commit()
    db.refresh(solicitacao)
    return solicitacao
