from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field

from app import alertas as al
from app import schemas as s
from app import whatsapp as wa
from app.deps import Conn, Usuario, usuario_obrigatorio

router = APIRouter(prefix="/conta", tags=["usuário"])
Logado = Annotated[Usuario, Depends(usuario_obrigatorio)]


@router.get("/exportar", response_model=dict[str, Any], summary="Todos os dados do usuário")
def exportar(conn: Conn, usuario: Logado, response: Response):
    response.headers["Cache-Control"] = "private, no-store"
    return al.exportar(conn, usuario.id)


@router.delete("", status_code=204, summary="Exclui a conta e todos os dados")
def excluir(conn: Conn, usuario: Logado):
    al.excluir_conta(conn, usuario.id)
    conn.commit()
    return Response(status_code=204)


class PedidoCodigo(BaseModel):
    numero: str = Field(min_length=10, max_length=25)


class Confirmacao(BaseModel):
    codigo: str = Field(pattern=r"^\s*\d{6}\s*$")


@router.get("/whatsapp", response_model=s.WhatsApp, summary="Número cadastrado para os alertas")
def whatsapp(conn: Conn, usuario: Logado, response: Response):
    response.headers["Cache-Control"] = "private, no-store"
    return wa.status(conn, usuario.id)


@router.post("/whatsapp", response_model=s.WhatsApp, summary="Envia o código de confirmação")
def pedir_codigo(conn: Conn, usuario: Logado, corpo: PedidoCodigo):
    resultado = wa.pedir_codigo(conn, usuario.id, corpo.numero)
    conn.commit()
    return resultado


@router.post("/whatsapp/confirmar", response_model=s.WhatsApp, summary="Confirma o número")
def confirmar(conn: Conn, usuario: Logado, corpo: Confirmacao):
    resultado = wa.confirmar(conn, usuario.id, corpo.codigo)
    conn.commit()
    return resultado


@router.delete("/whatsapp", status_code=204, summary="Remove o número")
def remover(conn: Conn, usuario: Logado):
    wa.remover(conn, usuario.id)
    conn.commit()
    return Response(status_code=204)
