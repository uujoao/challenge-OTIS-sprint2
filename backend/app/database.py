"""Conexão com o SQLite e criação das tabelas."""
import sqlite3
from contextlib import contextmanager

from . import config
from .utils import normalizar

SCHEMA = """
CREATE TABLE IF NOT EXISTS tecnicos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nome          TEXT NOT NULL,
    especialidade TEXT NOT NULL,
    regiao        TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'Disponível'
                  CHECK (status IN ('Disponível', 'Em Deslocamento', 'Em Atendimento'))
);

CREATE TABLE IF NOT EXISTS ocorrencias (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    edificio        TEXT NOT NULL,
    endereco        TEXT NOT NULL,
    regiao          TEXT NOT NULL,
    elevador_id     TEXT NOT NULL,
    modelo          TEXT NOT NULL,
    tipo            TEXT NOT NULL,
    descricao       TEXT NOT NULL,
    canal           TEXT NOT NULL,
    prioridade      TEXT NOT NULL,
    sla_minutos     INTEGER NOT NULL,
    sla_prazo       TEXT NOT NULL,
    justificativa   TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'Aberta'
                    CHECK (status IN ('Aberta', 'Em Despacho', 'Em Atendimento', 'Concluída')),
    tecnico_id      INTEGER REFERENCES tecnicos (id),
    aberta_em       TEXT NOT NULL,
    despachada_em   TEXT,
    atendimento_em  TEXT,
    concluida_em    TEXT,
    diagnostico     TEXT,
    solucao         TEXT
);

CREATE INDEX IF NOT EXISTS idx_ocorrencias_status ON ocorrencias (status);

-- Garante no banco que um técnico nunca tenha dois chamados ativos ao mesmo tempo
CREATE UNIQUE INDEX IF NOT EXISTS idx_um_chamado_ativo_por_tecnico
    ON ocorrencias (tecnico_id)
    WHERE status IN ('Em Despacho', 'Em Atendimento');
"""


def _abrir() -> sqlite3.Connection:
    # isolation_level=None: nós mesmos controlamos BEGIN/COMMIT
    conexao = sqlite3.connect(config.DATABASE_PATH, timeout=10, isolation_level=None)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    conexao.create_function("normalizar", 1, normalizar, deterministic=True)
    return conexao


@contextmanager
def transacao(escrita: bool = False):
    """Abre uma transação. Se der erro, nada é salvo.

    Com escrita=True o banco é travado para escrita logo no início, evitando que
    duas requisições simultâneas atribuam o mesmo técnico.
    """
    conexao = _abrir()
    try:
        conexao.execute("BEGIN IMMEDIATE" if escrita else "BEGIN")
        yield conexao
        conexao.execute("COMMIT")
    except Exception:
        if conexao.in_transaction:
            conexao.execute("ROLLBACK")
        raise
    finally:
        conexao.close()


def criar_tabelas() -> None:
    config.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conexao = _abrir()
    try:
        conexao.executescript(SCHEMA)
    finally:
        conexao.close()
