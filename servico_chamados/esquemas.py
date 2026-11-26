from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

StatusChamado = Literal["aberto", "em_andamento", "resolvido", "fechado"]
PrioridadeChamado = Literal["baixa", "media", "alta", "urgente"]


class ChamadoCriar(BaseModel):
    model_config = ConfigDict(extra="forbid")
    titulo: str = Field(min_length=3, max_length=150)
    descricao: str = Field(min_length=3, max_length=4000)
    prioridade: PrioridadeChamado = "media"
    item_inventario_id: int | None = None


class ChamadoAtualizar(BaseModel):
    model_config = ConfigDict(extra="forbid")
    titulo: str | None = Field(default=None, min_length=3, max_length=150)
    descricao: str | None = Field(default=None, min_length=3, max_length=4000)
    status: StatusChamado | None = None
    prioridade: PrioridadeChamado | None = None
    tecnico_id: int | None = None
    item_inventario_id: int | None = None


class ChamadoSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str
    descricao: str
    status: str
    prioridade: str
    solicitante_id: int
    tecnico_id: int | None
    item_inventario_id: int | None
    criado_em: datetime