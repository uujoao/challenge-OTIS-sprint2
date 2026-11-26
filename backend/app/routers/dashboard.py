"""Rotas do dashboard gerencial e dados de apoio aos formulários."""
from fastapi import APIRouter

from .. import rules
from ..database import transacao
from ..services.insights import montar_dashboard
from ..utils import agora

router = APIRouter(prefix="/api", tags=["Dashboard"])


@router.get("/dashboard")
def dashboard():
    with transacao() as conexao:
        return montar_dashboard(conexao, agora())


@router.get("/opcoes")
def opcoes():
    """Listas usadas nos formulários e filtros (fonte única: o backend)."""
    return {
        "tipos": rules.TIPOS,
        "canais": rules.CANAIS,
        "regioes": rules.REGIOES,
        "status": rules.STATUS,
        "prioridades": rules.PRIORIDADES,
        "especialidades": rules.ESPECIALIDADES,
        "regras": {
            tipo: {"prioridade": prioridade, "sla_minutos": sla}
            for tipo, (prioridade, sla) in rules.REGRAS_POR_TIPO.items()
        },
    }
