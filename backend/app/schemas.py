"""Modelos de entrada da API. O FastAPI valida os dados automaticamente."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from . import rules

Tipo = Literal[tuple(rules.TIPOS)]
Canal = Literal[tuple(rules.CANAIS)]
Regiao = Literal[tuple(rules.REGIOES)]
Especialidade = Literal[tuple(rules.ESPECIALIDADES)]


class Entrada(BaseModel):
    # Remove espaços das pontas antes de validar o tamanho mínimo
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class NovaOcorrencia(Entrada):
    edificio: str = Field(min_length=2, max_length=120)
    endereco: str = Field(min_length=3, max_length=200)
    regiao: Regiao
    elevador_id: str = Field(min_length=1, max_length=40)
    modelo: str = Field(min_length=1, max_length=60)
    tipo: Tipo
    descricao: str = Field(min_length=5, max_length=1000)
    canal: Canal


class Atribuicao(Entrada):
    tecnico_id: int = Field(gt=0)


class Conclusao(Entrada):
    diagnostico: str = Field(min_length=5, max_length=1000)
    solucao: str = Field(min_length=5, max_length=1000)


class NovoTecnico(Entrada):
    nome: str = Field(min_length=3, max_length=100)
    especialidade: Especialidade
    regiao: Regiao
