"""Rotas HTTP de técnicos de campo."""
from fastapi import APIRouter

from ..database import transacao
from ..schemas import NovoTecnico

router = APIRouter(prefix="/api/tecnicos", tags=["Técnicos"])

SELECT_TECNICOS = """
SELECT t.*, o.id AS ocorrencia_id, o.edificio AS ocorrencia_edificio
  FROM tecnicos t
  LEFT JOIN ocorrencias o
    ON o.tecnico_id = t.id AND o.status IN ('Em Despacho', 'Em Atendimento')
"""


@router.get("")
def listar():
    with transacao() as conexao:
        linhas = conexao.execute(f"{SELECT_TECNICOS} ORDER BY t.nome")
        return [dict(linha) for linha in linhas]


@router.post("", status_code=201)
def cadastrar(dados: NovoTecnico):
    with transacao(escrita=True) as conexao:
        cursor = conexao.execute(
            "INSERT INTO tecnicos (nome, especialidade, regiao) VALUES (?, ?, ?)",
            (dados.nome, dados.especialidade, dados.regiao),
        )
        linha = conexao.execute(
            f"{SELECT_TECNICOS} WHERE t.id = ?", (cursor.lastrowid,)
        ).fetchone()
        return dict(linha)
