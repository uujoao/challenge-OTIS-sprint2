"""Configurações lidas de variáveis de ambiente (funciona local e em produção)."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _caminho_banco() -> Path:
    """Define onde o SQLite será salvo.

    Prioridade: DATABASE_PATH > volume da Railway > pasta local backend/data.
    """
    if caminho := os.getenv("DATABASE_PATH"):
        caminho = Path(caminho)
        return caminho if caminho.is_absolute() else BASE_DIR / caminho
    if volume := os.getenv("RAILWAY_VOLUME_MOUNT_PATH"):
        return Path(volume) / "otis.db"
    return BASE_DIR / "data" / "otis.db"


DATABASE_PATH = _caminho_banco()

CORS_ORIGINS = [
    origem.strip().rstrip("/")
    for origem in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origem.strip()
]

SEED_DEMO_DATA = os.getenv("SEED_DEMO_DATA", "true").lower() != "false"
