from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

import servico
from database import get_db
from esquemas import ChamadoAtualizar, ChamadoCriar, ChamadoSaida, StatusChamado

router = APIRouter(prefix="/chamados", tags=["Chamados"])


@router.post("", response_model=ChamadoSaida, status_code=201)
def criar_chamado(
    dados: ChamadoCriar,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    return servico.criar(db, dados, authorization)


@router.get("", response_model=list[ChamadoSaida])
def listar_chamados(
    status: StatusChamado | None = None,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    return servico.listar(db, status, authorization)


@router.get("/{chamado_id}", response_model=ChamadoSaida)
def obter_chamado(
    chamado_id: int,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    return servico.obter(db, chamado_id, authorization)


@router.patch("/{chamado_id}", response_model=ChamadoSaida)
def atualizar_chamado(
    chamado_id: int,
    dados: ChamadoAtualizar,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    return servico.atualizar(db, chamado_id, dados, authorization)