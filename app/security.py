import os
import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials


basic_auth = HTTPBasic()


def verificar_autenticacao_basica(
    credentials: Annotated[HTTPBasicCredentials, Depends(basic_auth)],
) -> None:
    usuario_configurado = os.getenv("API_USERNAME", "admin")
    senha_configurada = os.getenv("API_PASSWORD", "admin")

    usuario_valido = secrets.compare_digest(
        credentials.username,
        usuario_configurado,
    )
    senha_valida = secrets.compare_digest(
        credentials.password,
        senha_configurada,
    )

    if not (usuario_valido and senha_valida):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha inválidos",
            headers={"WWW-Authenticate": "Basic"},
        )
