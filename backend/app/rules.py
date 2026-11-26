"""Regras de negócio: classificação automática de prioridade e SLA.

Este é o "cérebro" da triagem. Para ajustar a política de atendimento,
basta alterar as tabelas abaixo.
"""
import re

from .utils import normalizar

TIPOS = [
    "Passageiro Preso",
    "Falha Técnica",
    "Queda de Energia",
    "Ruído/Vibração",
    "Manutenção Preventiva",
]
CANAIS = ["Sensor IoT", "Telefone/Emergência", "App Cliente"]
REGIOES = ["Centro", "Zona Norte", "Zona Sul", "Zona Leste", "Zona Oeste"]
STATUS = ["Aberta", "Em Despacho", "Em Atendimento", "Concluída"]
PRIORIDADES = ["Crítica", "Alta", "Média", "Baixa"]  # da mais urgente para a menos
ESPECIALIDADES = [
    "Resgate e Emergências",
    "Eletrônica e Controle",
    "Elétrica e Energia",
    "Mecânica e Tração",
    "Portas e Cabine",
    "Manutenção Preventiva",
]

TIPO_PREVENTIVO = "Manutenção Preventiva"

# tipo -> (prioridade base, prazo de SLA em minutos)
REGRAS_POR_TIPO = {
    "Passageiro Preso": ("Crítica", 30),
    "Queda de Energia": ("Alta", 120),
    "Falha Técnica": ("Alta", 240),
    "Ruído/Vibração": ("Média", 1440),
    "Manutenção Preventiva": ("Baixa", 4320),
}

# Prazo máximo permitido para cada prioridade (usado quando a prioridade sobe)
SLA_MAXIMO_POR_PRIORIDADE = {"Crítica": 30, "Alta": 240, "Média": 1440, "Baixa": 4320}

# Termos na descrição que indicam risco à vida ou à segurança (sem acentos)
TERMOS_DE_RISCO = [
    r"fumaca", r"(?<!corta-)(?<!corta )fogo", r"incendio", r"chamas",
    r"cheiro de queimado", r"faiscas?", r"ferid[oa]s?", r"machucad[oa]s?",
    r"desmai\w*", r"passando mal", r"alagad[oa]", r"alagamento", r"queda livre",
    r"pessoas? presas?", r"passageiros? presos?", r"pres[oa]s? no elevador",
]
NEGACOES = re.compile(r"\b(sem|nao|nenhum|nenhuma|nem)\b")

LOCAIS_SENSIVEIS = re.compile(
    r"\b(hospital|clinica|upa|maternidade|pronto socorro|casa de repouso)\b"
)

# Um elevador é considerado reincidente quando já teve esta quantidade de falhas
JANELA_RECORRENCIA_DIAS = 30
FALHAS_ANTERIORES_PARA_REINCIDENCIA = 2


def encontrar_termo_de_risco(descricao: str) -> str | None:
    """Retorna o primeiro termo de risco citado e não negado ("sem fumaça" é ignorado)."""
    # A análise é feita frase por frase para a negação não "vazar" entre elas
    for frase in re.split(r"[.;,!?\n]|\bmas\b", normalizar(descricao)):
        for padrao in TERMOS_DE_RISCO:
            achado = re.search(rf"\b{padrao}\b", frase)
            if achado and not NEGACOES.search(frase[max(0, achado.start() - 25): achado.start()]):
                return achado.group(0)
    return None


def _subir_um_nivel(prioridade: str) -> str:
    return PRIORIDADES[max(0, PRIORIDADES.index(prioridade) - 1)]


def classificar(tipo: str, descricao: str, edificio: str, falhas_anteriores: int = 0) -> dict:
    """Calcula prioridade, SLA e a explicação da decisão.

    1. Parte da prioridade base do tipo (Passageiro Preso é sempre Crítica).
    2. Em chamados corretivos, agrava por risco citado, local sensível e reincidência.
    """
    prioridade, sla = REGRAS_POR_TIPO[tipo]
    motivos = [f'Tipo "{tipo}" tem prioridade base {prioridade}']

    if tipo != TIPO_PREVENTIVO:
        if termo := encontrar_termo_de_risco(descricao):
            prioridade = "Crítica"
            motivos.append(f'descrição indica risco à segurança ("{termo}")')

        if prioridade != "Crítica" and LOCAIS_SENSIVEIS.search(normalizar(edificio)):
            prioridade = _subir_um_nivel(prioridade)
            motivos.append(f"local sensível (saúde): elevada para {prioridade}")

        if prioridade != "Crítica" and falhas_anteriores >= FALHAS_ANTERIORES_PARA_REINCIDENCIA:
            prioridade = _subir_um_nivel(prioridade)
            motivos.append(
                f"elevador reincidente ({falhas_anteriores} falhas em "
                f"{JANELA_RECORRENCIA_DIAS} dias): elevada para {prioridade}"
            )

    return {
        "prioridade": prioridade,
        "sla_minutos": min(sla, SLA_MAXIMO_POR_PRIORIDADE[prioridade]),
        "justificativa": "; ".join(motivos) + ".",
    }
