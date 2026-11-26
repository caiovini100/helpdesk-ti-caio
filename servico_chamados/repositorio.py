from sqlalchemy import select
from sqlalchemy.orm import Session

from modelos import Chamado


def criar(db: Session, chamado: Chamado) -> Chamado:
    db.add(chamado)
    db.commit()
    db.refresh(chamado)
    return chamado


def obter(db: Session, chamado_id: int) -> Chamado | None:
    return db.get(Chamado, chamado_id)


def listar(db: Session, status: str | None = None) -> list[Chamado]:
    stmt = select(Chamado).order_by(Chamado.id.desc())
    if status:
        stmt = stmt.where(Chamado.status == status)
    return list(db.scalars(stmt).all())


def salvar(db: Session, chamado: Chamado) -> Chamado:
    db.add(chamado)
    db.commit()
    db.refresh(chamado)
    return chamado