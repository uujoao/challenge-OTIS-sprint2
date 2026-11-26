"""Operações sobre ocorrências: consulta, abertura e fluxo de atendimento."""
import sqlite3
from datetime import datetime, timedelta

from fastapi import HTTPException

from .. import rules
from ..utils import agora, de_iso, normalizar, para_iso

SELECT_BASE = """
SELECT o.*, t.nome AS tecnico_nome
  FROM ocorrencias o
  LEFT JOIN tecnicos t ON t.id = o.tecnico_id
"""

# CASE do SQL que transforma a prioridade em número para ordenar
ORDEM_PRIORIDADE = "CASE o.prioridade " + " ".join(
    f"WHEN '{nome}' THEN {posicao}" for posicao, nome in enumerate(rules.PRIORIDADES)
) + " END"


def serializar(linha: sqlite3.Row, momento: datetime | None = None) -> dict:
    """Converte a linha do banco em dicionário e acrescenta campos calculados."""
    dados = dict(linha)
    referencia = de_iso(dados["concluida_em"]) if dados["concluida_em"] else (momento or agora())
    dados["codigo"] = f"OC-{dados['id']:04d}"
    dados["sla_estourado"] = referencia > de_iso(dados["sla_prazo"])
    return dados


def buscar(conexao, ocorrencia_id: int) -> dict:
    linha = conexao.execute(f"{SELECT_BASE} WHERE o.id = ?", (ocorrencia_id,)).fetchone()
    if linha is None:
        raise HTTPException(404, "Ocorrência não encontrada.")
    return serializar(linha)


def listar(conexao, status=None, prioridade=None, busca=None, ordenar="recentes") -> list[dict]:
    filtros, parametros = [], []
    if status:
        filtros.append("o.status = ?")
        parametros.append(status)
    if prioridade:
        filtros.append("o.prioridade = ?")
        parametros.append(prioridade)
    if busca and busca.strip():
        # Busca por nome do edifício ignorando acentos e maiúsculas
        filtros.append("instr(normalizar(o.edificio), ?) > 0")
        parametros.append(normalizar(busca))

    sql = SELECT_BASE
    if filtros:
        sql += " WHERE " + " AND ".join(filtros)
    if ordenar == "prioridade":
        sql += f" ORDER BY {ORDEM_PRIORIDADE}, o.sla_prazo"
    else:
        sql += " ORDER BY o.aberta_em DESC, o.id DESC"

    momento = agora()
    return [serializar(linha, momento) for linha in conexao.execute(sql, parametros)]


def contar_falhas_recentes(conexao, edificio: str, elevador_id: str, momento: datetime) -> int:
    inicio = momento - timedelta(days=rules.JANELA_RECORRENCIA_DIAS)
    return conexao.execute(
        """SELECT COUNT(*) FROM ocorrencias
            WHERE normalizar(edificio) = ? AND normalizar(elevador_id) = ?
              AND tipo <> ? AND aberta_em >= ? AND aberta_em <= ?""",
        (
            normalizar(edificio),
            normalizar(elevador_id),
            rules.TIPO_PREVENTIVO,
            para_iso(inicio),
            para_iso(momento),
        ),
    ).fetchone()[0]


def criar(conexao, dados: dict, momento: datetime | None = None) -> int:
    """Registra uma ocorrência já com a prioridade e o SLA calculados."""
    momento = momento or agora()
    falhas = contar_falhas_recentes(conexao, dados["edificio"], dados["elevador_id"], momento)
    classificacao = rules.classificar(
        dados["tipo"], dados["descricao"], dados["edificio"], falhas
    )
    registro = {
        **dados,
        **classificacao,
        "sla_prazo": para_iso(momento + timedelta(minutes=classificacao["sla_minutos"])),
        "aberta_em": para_iso(momento),
    }
    colunas = ", ".join(registro)
    marcadores = ", ".join(f":{coluna}" for coluna in registro)
    cursor = conexao.execute(
        f"INSERT INTO ocorrencias ({colunas}) VALUES ({marcadores})", registro
    )
    return cursor.lastrowid


def _exigir_status(ocorrencia: dict, esperado: str, acao: str) -> None:
    if ocorrencia["status"] != esperado:
        raise HTTPException(
            409,
            f'Não é possível {acao}: o chamado está "{ocorrencia["status"]}" '
            f'(precisa estar "{esperado}").',
        )


def _mudar_status_tecnico(conexao, tecnico_id: int, status: str) -> None:
    conexao.execute("UPDATE tecnicos SET status = ? WHERE id = ?", (status, tecnico_id))


def atribuir(conexao, ocorrencia_id: int, tecnico_id: int) -> dict:
    """Aberta -> Em Despacho (técnico passa a Em Deslocamento)."""
    _exigir_status(buscar(conexao, ocorrencia_id), "Aberta", "atribuir um técnico")
    tecnico = conexao.execute("SELECT * FROM tecnicos WHERE id = ?", (tecnico_id,)).fetchone()
    if tecnico is None:
        raise HTTPException(404, "Técnico não encontrado.")
    if tecnico["status"] != "Disponível":
        raise HTTPException(409, f"{tecnico['nome']} não está disponível no momento.")

    conexao.execute(
        """UPDATE ocorrencias SET status = 'Em Despacho', tecnico_id = ?, despachada_em = ?
            WHERE id = ?""",
        (tecnico_id, para_iso(agora()), ocorrencia_id),
    )
    _mudar_status_tecnico(conexao, tecnico_id, "Em Deslocamento")
    return buscar(conexao, ocorrencia_id)


def cancelar_despacho(conexao, ocorrencia_id: int) -> dict:
    """Em Despacho -> Aberta (libera o técnico)."""
    ocorrencia = buscar(conexao, ocorrencia_id)
    _exigir_status(ocorrencia, "Em Despacho", "cancelar o despacho")
    conexao.execute(
        """UPDATE ocorrencias SET status = 'Aberta', tecnico_id = NULL, despachada_em = NULL
            WHERE id = ?""",
        (ocorrencia_id,),
    )
    _mudar_status_tecnico(conexao, ocorrencia["tecnico_id"], "Disponível")
    return buscar(conexao, ocorrencia_id)


def iniciar_atendimento(conexao, ocorrencia_id: int) -> dict:
    """Em Despacho -> Em Atendimento (técnico chegou ao local)."""
    ocorrencia = buscar(conexao, ocorrencia_id)
    _exigir_status(ocorrencia, "Em Despacho", "iniciar o atendimento")
    conexao.execute(
        "UPDATE ocorrencias SET status = 'Em Atendimento', atendimento_em = ? WHERE id = ?",
        (para_iso(agora()), ocorrencia_id),
    )
    _mudar_status_tecnico(conexao, ocorrencia["tecnico_id"], "Em Atendimento")
    return buscar(conexao, ocorrencia_id)


def concluir(conexao, ocorrencia_id: int, diagnostico: str, solucao: str) -> dict:
    """Em Atendimento -> Concluída (registra o laudo e libera o técnico)."""
    ocorrencia = buscar(conexao, ocorrencia_id)
    _exigir_status(ocorrencia, "Em Atendimento", "concluir o chamado")
    conexao.execute(
        """UPDATE ocorrencias
              SET status = 'Concluída', concluida_em = ?, diagnostico = ?, solucao = ?
            WHERE id = ?""",
        (para_iso(agora()), diagnostico, solucao, ocorrencia_id),
    )
    _mudar_status_tecnico(conexao, ocorrencia["tecnico_id"], "Disponível")
    return buscar(conexao, ocorrencia_id)
