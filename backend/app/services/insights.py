"""Indicadores do dashboard e geração de insights para a liderança."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from .. import rules
from ..utils import de_iso, normalizar
from . import occurrences


def _plural(quantidade: int, singular: str, plural: str) -> str:
    return f"{quantidade} {singular if quantidade == 1 else plural}"


def _percentual(parte: int, total: int) -> float | None:
    return round(parte * 100 / total, 1) if total else None


def calcular_kpis(lista: list[dict]) -> dict:
    concluidas = [o for o in lista if o["status"] == "Concluída"]
    ativas = [o for o in lista if o["status"] != "Concluída"]

    # MTTR: média entre abertura e conclusão. Preventivas ficam de fora
    # porque são agendadas e distorceriam o tempo de resposta a falhas.
    duracoes = [
        (de_iso(o["concluida_em"]) - de_iso(o["aberta_em"])).total_seconds() / 60
        for o in concluidas
        if o["tipo"] != rules.TIPO_PREVENTIVO
    ]
    dentro_do_sla = sum(not o["sla_estourado"] for o in concluidas)

    return {
        "total": len(lista),
        "ativas": len(ativas),
        "concluidas": len(concluidas),
        "criticas_ativas": sum(o["prioridade"] == "Crítica" for o in ativas),
        "sla_estourados_ativos": sum(o["sla_estourado"] for o in ativas),
        "mttr_minutos": round(sum(duracoes) / len(duracoes)) if duracoes else None,
        "taxa_resolucao": _percentual(len(concluidas), len(lista)),
        "cumprimento_sla": _percentual(dentro_do_sla, len(concluidas)),
    }


def distribuicao(lista: list[dict], campo: str, categorias: list[str]) -> list[dict]:
    contagem = Counter(o[campo] for o in lista)
    return [{"nome": nome, "total": contagem[nome]} for nome in categorias]


def ranking_elevadores(lista: list[dict], momento: datetime, limite: int = 6) -> list[dict]:
    """Elevadores com mais falhas, priorizando a recorrência recente."""
    inicio = momento - timedelta(days=rules.JANELA_RECORRENCIA_DIAS)
    grupos = defaultdict(list)
    for o in lista:
        if o["tipo"] != rules.TIPO_PREVENTIVO:
            chave = (normalizar(o["edificio"]), normalizar(o["elevador_id"]))
            grupos[chave].append(o)

    ranking = []
    for falhas in grupos.values():
        ultima = max(falhas, key=lambda o: o["aberta_em"])
        ranking.append({
            "edificio": ultima["edificio"],
            "elevador_id": ultima["elevador_id"],
            "modelo": ultima["modelo"],
            "regiao": ultima["regiao"],
            "total_falhas": len(falhas),
            "falhas_recentes": sum(de_iso(o["aberta_em"]) >= inicio for o in falhas),
            "tipo_mais_frequente": Counter(o["tipo"] for o in falhas).most_common(1)[0][0],
            "ultima_falha": ultima["aberta_em"],
        })
    ranking.sort(
        key=lambda r: (r["falhas_recentes"], r["total_falhas"], r["ultima_falha"]),
        reverse=True,
    )
    return ranking[:limite]


def gerar_insights(lista, tecnicos, ranking, kpis, momento) -> list[dict]:
    """Regras que transformam os dados em alertas acionáveis."""
    insights = []

    def adicionar(nivel, titulo, mensagem, acao):
        insights.append({"nivel": nivel, "titulo": titulo, "mensagem": mensagem, "acao": acao})

    ativas = [o for o in lista if o["status"] != "Concluída"]
    abertas = [o for o in ativas if o["status"] == "Aberta"]
    disponiveis = [t for t in tecnicos if t["status"] == "Disponível"]

    # 1. Chamados críticos aguardando técnico
    sem_tecnico = [o for o in abertas if o["prioridade"] == "Crítica"]
    if sem_tecnico:
        locais = ", ".join(f"{o['codigo']} ({o['edificio']})" for o in sem_tecnico[:3])
        adicionar(
            "critico",
            _plural(len(sem_tecnico), "chamado crítico sem técnico", "chamados críticos sem técnico"),
            f"Aguardando despacho: {locais}.",
            "Despachar imediatamente pelo Painel de Despacho.",
        )

    # 2. Sobrecarga de chamados críticos por região
    criticas_por_regiao = Counter(o["regiao"] for o in ativas if o["prioridade"] == "Crítica")
    for regiao, quantidade in criticas_por_regiao.most_common():
        if quantidade >= 2:
            livres = sum(t["regiao"] == regiao for t in disponiveis)
            adicionar(
                "critico",
                f"Sobrecarga na região {regiao}",
                f"{quantidade} chamados críticos ativos e "
                f"{_plural(livres, 'técnico disponível', 'técnicos disponíveis')} na região.",
                "Remanejar técnicos de regiões vizinhas.",
            )

    # 3. Elevadores com mais de 2 falhas recentes (manutenção preditiva)
    for item in ranking:
        if item["falhas_recentes"] > 2:
            adicionar(
                "atencao",
                f"Recorrência: {item['elevador_id']} em {item['edificio']}",
                f"{item['falhas_recentes']} falhas nos últimos {rules.JANELA_RECORRENCIA_DIAS} dias "
                f"(mais frequente: {item['tipo_mais_frequente']}).",
                "Programar inspeção preditiva e investigar a causa raiz.",
            )

    # 4. SLA vencido
    if kpis["sla_estourados_ativos"]:
        adicionar(
            "atencao",
            _plural(kpis["sla_estourados_ativos"], "chamado com SLA vencido", "chamados com SLA vencido"),
            "Há chamados ativos que já passaram do prazo recomendado.",
            "Priorizar esses chamados e comunicar os clientes.",
        )

    # 5. Capacidade da equipe
    if abertas and not disponiveis:
        adicionar(
            "critico",
            "Equipe sem disponibilidade",
            f"{_plural(len(abertas), 'chamado aberto', 'chamados abertos')} e nenhum técnico livre.",
            "Acionar plantão ou remanejar chamados de baixa prioridade.",
        )

    # 6. Tipo de falha predominante no período
    inicio = momento - timedelta(days=rules.JANELA_RECORRENCIA_DIAS)
    recentes = Counter(
        o["tipo"] for o in lista
        if o["tipo"] != rules.TIPO_PREVENTIVO and de_iso(o["aberta_em"]) >= inicio
    )
    if recentes:
        tipo, quantidade = recentes.most_common(1)[0]
        total = sum(recentes.values())
        adicionar(
            "info",
            f"Falha predominante: {tipo}",
            f"{quantidade} de {total} falhas nos últimos {rules.JANELA_RECORRENCIA_DIAS} dias "
            f"({_percentual(quantidade, total):.0f}%).",
            "Considerar este tipo no plano de manutenção preventiva.",
        )

    # 7. Cumprimento de SLA abaixo da meta
    if kpis["cumprimento_sla"] is not None and kpis["cumprimento_sla"] < 85:
        adicionar(
            "atencao",
            "Cumprimento de SLA abaixo da meta",
            f"{kpis['cumprimento_sla']:.0f}% dos chamados concluídos respeitaram o prazo (meta: 85%).",
            "Revisar distribuição regional e tempo de deslocamento.",
        )

    if not ativas:
        adicionar("ok", "Operação normalizada", "Não há chamados ativos.", "Manter o plano preventivo.")

    ordem = {"critico": 0, "atencao": 1, "info": 2, "ok": 3}
    return sorted(insights, key=lambda i: ordem[i["nivel"]])


def montar_dashboard(conexao, momento: datetime) -> dict:
    lista = occurrences.listar(conexao)
    tecnicos = [dict(linha) for linha in conexao.execute("SELECT * FROM tecnicos")]
    kpis = calcular_kpis(lista)
    # Os insights analisam todos os elevadores; a tela mostra só os primeiros
    ranking_completo = ranking_elevadores(lista, momento, limite=len(lista))
    return {
        "kpis": kpis,
        "por_tipo": distribuicao(lista, "tipo", rules.TIPOS),
        "por_prioridade": distribuicao(lista, "prioridade", rules.PRIORIDADES),
        "ranking": ranking_completo[:6],
        "insights": gerar_insights(lista, tecnicos, ranking_completo, kpis, momento),
        "gerado_em": momento.isoformat(),
    }
