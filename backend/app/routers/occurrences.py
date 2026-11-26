"""Rotas HTTP de ocorrências."""
from typing import Literal

from fastapi import APIRouter

from .. import rules
from ..database import transacao
from ..schemas import Atribuicao, Conclusao, NovaOcorrencia
from ..services import occurrences as servico

router = APIRouter(prefix="/api/ocorrencias", tags=["Ocorrências"])


@router.get("")
def listar(
    status: Literal[tuple(rules.STATUS)] | None = None,
    prioridade: Literal[tuple(rules.PRIORIDADES)] | None = None,
    busca: str | None = None,
    ordenar: Literal["recentes", "prioridade"] = "recentes",
):
    with transacao() as conexao:
        return servico.listar(conexao, status, prioridade, busca, ordenar)


@router.post("", status_code=201)
def abrir(dados: NovaOcorrencia):
    with transacao(escrita=True) as conexao:
        novo_id = servico.criar(conexao, dados.model_dump())
        return servico.buscar(conexao, novo_id)


@router.get("/{ocorrencia_id}")
def detalhar(ocorrencia_id: int):
    with transacao() as conexao:
        return servico.buscar(conexao, ocorrencia_id)


@router.post("/{ocorrencia_id}/atribuir")
def atribuir(ocorrencia_id: int, dados: Atribuicao):
    with transacao(escrita=True) as conexao:
        return servico.atribuir(conexao, ocorrencia_id, dados.tecnico_id)


@router.post("/{ocorrencia_id}/cancelar-despacho")
def cancelar_despacho(ocorrencia_id: int):
    with transacao(escrita=True) as conexao:
        return servico.cancelar_despacho(conexao, ocorrencia_id)


@router.post("/{ocorrencia_id}/iniciar")
def iniciar(ocorrencia_id: int):
    with transacao(escrita=True) as conexao:
        return servico.iniciar_atendimento(conexao, ocorrencia_id)


@router.post("/{ocorrencia_id}/concluir")
def concluir(ocorrencia_id: int, dados: Conclusao):
    with transacao(escrita=True) as conexao:
        return servico.concluir(conexao, ocorrencia_id, dados.diagnostico, dados.solucao)
