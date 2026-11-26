from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from config import JWT_ALGORITMO, JWT_EMISSOR, JWT_SEGREDO

esquema = HTTPBearer(auto_error=False)

NAO_AUTENTICADO = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Faça login para continuar.",
    headers={"WWW-Authenticate": "Bearer"},
)


def ler_token(token: str) -> dict:
    try:
        dados = jwt.decode(
            token,
            JWT_SEGREDO,
            algorithms=[JWT_ALGORITMO],
            issuer=JWT_EMISSOR,
            options={"require": ["exp", "iat", "sub", "iss"]},
        )
        int(dados["sub"])
        return dados
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise ValueError("Token inválido ou expirado") from exc


def usuario_atual(credenciais: HTTPAuthorizationCredentials | None = Depends(esquema)) -> dict:
    if credenciais is None or credenciais.scheme.lower() != "bearer":
        raise NAO_AUTENTICADO
    try:
        return ler_token(credenciais.credentials)
    except ValueError:
        raise NAO_AUTENTICADO


def exigir_perfil(*perfis: str):
    def verificar(payload: dict = Depends(usuario_atual)) -> dict:
        if payload.get("perfil") not in perfis:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para esta ação.",
            )
        return payload
    return verificar