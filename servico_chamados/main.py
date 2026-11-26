from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from database import Base, engine
import modelos  # noqa: F401
from erros import NaoEncontrado, RegraDeNegocio, SemPermissao, ServicoIndisponivel
from rotas import router as chamados_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Serviço de Chamados", lifespan=lifespan)
app.include_router(chamados_router)


@app.exception_handler(NaoEncontrado)
async def tratar_nao_encontrado(request: Request, exc: NaoEncontrado):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(RegraDeNegocio)
async def tratar_regra(request: Request, exc: RegraDeNegocio):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(SemPermissao)
async def tratar_sem_permissao(request: Request, exc: SemPermissao):
    return JSONResponse(status_code=403, content={"detail": str(exc)})


@app.exception_handler(ServicoIndisponivel)
async def tratar_indisponivel(request: Request, exc: ServicoIndisponivel):
    return JSONResponse(status_code=503, content={"detail": str(exc)})