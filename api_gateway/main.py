import os
import httpx
from fastapi import FastAPI, Request, Response

USUARIOS_URL = os.getenv("USUARIOS_URL", "http://usuarios:8000")
INVENTARIO_URL = os.getenv("INVENTARIO_URL", "http://inventario:8000")
CHAMADOS_URL = os.getenv("CHAMADOS_URL", "http://chamados:8000")
TIMEOUT_SEGUNDOS = float(os.getenv("GATEWAY_TIMEOUT_SEGUNDOS", "5.0"))

app = FastAPI(title="API Gateway - Helpdesk")

ROTAS_SERVICOS = {
    "auth": USUARIOS_URL,
    "usuarios": USUARIOS_URL,
    "inventario": INVENTARIO_URL,
    "itens": INVENTARIO_URL,
    "ativos": INVENTARIO_URL,
    "chamados": CHAMADOS_URL,
}


@app.api_route("/{caminho:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def encaminhar(caminho: str, request: Request):
    caminho_limpo = caminho.lstrip("/")
    prefixo = caminho_limpo.split("/", 1)[0] if caminho_limpo else ""
    destino_base = ROTAS_SERVICOS.get(prefixo)

    if not destino_base:
        return Response(
            content='{"detail":"Rota não encontrada no API Gateway."}',
            status_code=404,
            media_type="application/json",
        )

    url_destino = f"{destino_base}/{caminho_limpo}"
    if request.url.query:
        url_destino = f"{url_destino}?{request.url.query}"

    cabecalhos = {
        k: v
        for k, v in request.headers.items()
        if k.lower() not in {"host", "content-length"}
    }
    corpo = await request.body()

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SEGUNDOS) as cliente:
            resposta = await cliente.request(
                method=request.method,
                url=url_destino,
                headers=cabecalhos,
                content=corpo,
            )
    except (httpx.TimeoutException, httpx.RequestError):
        return Response(
            content='{"detail":"Serviço de destino indisponível no momento."}',
            status_code=503,
            media_type="application/json",
        )

    cabecalhos_resposta = {
        k: v
        for k, v in resposta.headers.items()
        if k.lower() not in {"content-encoding", "transfer-encoding", "connection", "content-length"}
    }

    return Response(
        content=resposta.content,
        status_code=resposta.status_code,
        headers=cabecalhos_resposta,
        media_type=resposta.headers.get("content-type"),
    )