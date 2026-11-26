import httpx

from config import HTTP_TIMEOUT_SEGUNDOS, INVENTARIO_URL, USUARIOS_URL
from erros import NaoEncontrado, RegraDeNegocio, SemPermissao, ServicoIndisponivel


def _cabecalhos(authorization: str | None) -> dict[str, str]:
    headers: dict[str, str] = {}
    if authorization:
        headers["Authorization"] = authorization
    return headers


def _pedir_json(method: str, url: str, authorization: str | None, nome_servico: str) -> dict:
    try:
        with httpx.Client(timeout=HTTP_TIMEOUT_SEGUNDOS) as cliente:
            resposta = cliente.request(method, url, headers=_cabecalhos(authorization))
    except httpx.TimeoutException as exc:
        raise ServicoIndisponivel(f"Tempo esgotado ao comunicar com {nome_servico}.") from exc
    except httpx.RequestError as exc:
        raise ServicoIndisponivel(f"{nome_servico} indisponível no momento.") from exc

    if resposta.status_code == 401:
        raise SemPermissao("Token inválido ou ausente.")
    if resposta.status_code == 403:
        raise SemPermissao("Sem permissão no serviço remoto.")
    if resposta.status_code == 404:
        raise NaoEncontrado(f"Recurso não encontrado em {nome_servico}.")
    if resposta.status_code >= 500:
        raise ServicoIndisponivel(f"{nome_servico} retornou erro interno ({resposta.status_code}).")
    if resposta.status_code >= 400:
        raise RegraDeNegocio(resposta.text or f"Falha na validação em {nome_servico}.")

    return resposta.json()


def obter_usuario_atual(authorization: str | None) -> dict:
    return _pedir_json("GET", f"{USUARIOS_URL}/auth/eu", authorization, "serviço de usuários")


def obter_usuario_por_id(usuario_id: int, authorization: str | None) -> dict:
    return _pedir_json("GET", f"{USUARIOS_URL}/usuarios/{usuario_id}", authorization, "serviço de usuários")


def validar_item_inventario(item_id: int, authorization: str | None) -> dict:
    return _pedir_json("GET", f"{INVENTARIO_URL}/itens/{item_id}", authorization, "serviço de inventário")