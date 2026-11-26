"""Ponto de entrada da API. Rodar com: uvicorn app.main:app --reload"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .database import criar_tabelas
from .routers import dashboard, occurrences, technicians
from .seed import popular_se_vazio


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    # Executado uma vez quando o servidor sobe
    criar_tabelas()
    if config.SEED_DEMO_DATA:
        popular_se_vazio()
    yield


app = FastAPI(
    title="Gestão de Ocorrências em Elevadores",
    description="MVP do Challenge 2026 FIAP + OTIS",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(occurrences.router)
app.include_router(technicians.router)
app.include_router(dashboard.router)


@app.get("/", tags=["Status"])
def raiz():
    return {"servico": app.title, "documentacao": "/docs", "saude": "/api/health"}


@app.get("/api/health", tags=["Status"])
def saude():
    return {"status": "ok"}
