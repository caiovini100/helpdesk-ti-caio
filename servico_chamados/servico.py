from sqlalchemy.orm import Session

import clientes_http
import repositorio
from erros import NaoEncontrado, RegraDeNegocio, SemPermissao
from esquemas import ChamadoAtualizar, ChamadoCriar
from modelos import Chamado


def criar(db: Session, dados: ChamadoCriar, authorization: str | None) -> Chamado:
    usuario = clientes_http.obter_usuario_atual(authorization)
    if dados.item_inventario_id is not None:
        clientes_http.validar_item_inventario(dados.item_inventario_id, authorization)

    chamado = Chamado(
        titulo=dados.titulo,
        descricao=dados.descricao,
        prioridade=dados.prioridade,
        solicitante_id=int(usuario["id"]),
        item_inventario_id=dados.item_inventario_id,
    )
    return repositorio.criar(db, chamado)


def listar(db: Session, status: str | None, authorization: str | None) -> list[Chamado]:
    usuario = clientes_http.obter_usuario_atual(authorization)
    chamados = repositorio.listar(db, status)
    if usuario.get("perfil") == "solicitante":
        uid = int(usuario["id"])
        return [c for c in chamados if c.solicitante_id == uid]
    return chamados


def obter(db: Session, chamado_id: int, authorization: str | None) -> Chamado:
    usuario = clientes_http.obter_usuario_atual(authorization)
    chamado = repositorio.obter(db, chamado_id)
    if chamado is None:
        raise NaoEncontrado(f"Chamado {chamado_id} não encontrado.")
    if usuario.get("perfil") == "solicitante" and chamado.solicitante_id != int(usuario["id"]):
        raise SemPermissao("Você não tem permissão para ver este chamado.")
    return chamado


def atualizar(db: Session, chamado_id: int, dados: ChamadoAtualizar, authorization: str | None) -> Chamado:
    usuario = clientes_http.obter_usuario_atual(authorization)
    chamado = obter(db, chamado_id, authorization)

    if dados.tecnico_id is not None:
        tecnico = clientes_http.obter_usuario_por_id(dados.tecnico_id, authorization)
        if tecnico.get("perfil") not in ("tecnico", "admin"):
            raise RegraDeNegocio("O usuário informado não possui perfil técnico.")
        chamado.tecnico_id = dados.tecnico_id

    if dados.item_inventario_id is not None:
        clientes_http.validar_item_inventario(dados.item_inventario_id, authorization)
        chamado.item_inventario_id = dados.item_inventario_id

    if dados.titulo is not None:
        chamado.titulo = dados.titulo
    if dados.descricao is not None:
        chamado.descricao = dados.descricao
    if dados.status is not None:
        if usuario.get("perfil") == "solicitante" and dados.status not in ("aberto", "fechado"):
            raise SemPermissao("Solicitante não pode alterar o status para esse estado.")
        chamado.status = dados.status
    if dados.prioridade is not None:
        chamado.prioridade = dados.prioridade

    return repositorio.salvar(db, chamado)