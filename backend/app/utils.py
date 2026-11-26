"""Funções auxiliares de datas e textos."""
import unicodedata
from datetime import datetime, timezone


def agora() -> datetime:
    """Data e hora atual em UTC, sem microssegundos."""
    return datetime.now(timezone.utc).replace(microsecond=0)


def para_iso(data: datetime) -> str:
    return data.isoformat(timespec="seconds")


def de_iso(texto: str) -> datetime:
    return datetime.fromisoformat(texto)


def normalizar(texto: str | None) -> str:
    """Remove acentos, padroniza maiúsculas e espaços (usado em buscas e regras)."""
    decomposto = unicodedata.normalize("NFKD", texto or "")
    sem_acentos = "".join(c for c in decomposto if not unicodedata.combining(c))
    return " ".join(sem_acentos.casefold().split())
