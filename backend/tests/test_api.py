"""Testes automatizados. Rodar dentro de backend/: python -m pytest"""
import pytest
from fastapi.testclient import TestClient

from app import config, rules
from app.main import app

NOVA = {
    "edificio": "Edifício Teste", "endereco": "Rua A, 1", "regiao": "Centro",
    "elevador_id": "ELV-99", "modelo": "Gen2", "tipo": "Falha Técnica",
    "descricao": "Elevador parado no segundo andar.", "canal": "App Cliente",
}


@pytest.fixture()
def api(tmp_path, monkeypatch):
    # Cada teste usa um banco temporário, sem tocar nos seus dados
    monkeypatch.setattr(config, "DATABASE_PATH", tmp_path / "teste.db")
    monkeypatch.setattr(config, "SEED_DEMO_DATA", True)
    with TestClient(app) as cliente:
        yield cliente


def test_seed_popula_o_banco_uma_unica_vez(api):
    ocorrencias = api.get("/api/ocorrencias").json()
    assert len(ocorrencias) >= 12
    assert len(api.get("/api/tecnicos").json()) >= 5
    assert {o["status"] for o in ocorrencias} == set(rules.STATUS)
    with TestClient(app):
        pass
    assert len(api.get("/api/ocorrencias").json()) == len(ocorrencias)


@pytest.mark.parametrize("tipo,prioridade,sla", [
    (tipo, *regra) for tipo, regra in rules.REGRAS_POR_TIPO.items()
])
def test_classificacao_por_tipo(api, tipo, prioridade, sla):
    resposta = api.post("/api/ocorrencias", json={**NOVA, "tipo": tipo})
    assert resposta.status_code == 201
    assert resposta.json()["prioridade"] == prioridade
    assert resposta.json()["sla_minutos"] == sla


def test_agravantes_de_prioridade():
    base = ("Ruído/Vibração", "Barulho na cabine", "Edifício X")
    assert rules.classificar(*base)["prioridade"] == "Média"
    assert rules.classificar(base[0], "Há fumaça no poço", base[2])["prioridade"] == "Crítica"
    assert rules.classificar(base[0], "Barulho, sem fumaça", base[2])["prioridade"] == "Média"
    assert rules.classificar(base[0], "Porta corta-fogo rangendo", base[2])["prioridade"] == "Média"
    assert rules.classificar(base[0], base[1], "Hospital Y")["prioridade"] == "Alta"
    assert rules.classificar(*base, falhas_anteriores=2)["prioridade"] == "Alta"


def test_terceira_falha_no_mesmo_elevador_eleva_prioridade_e_gera_insight(api):
    prioridades = [
        api.post("/api/ocorrencias", json=NOVA).json()["prioridade"] for _ in range(3)
    ]
    assert prioridades == ["Alta", "Alta", "Crítica"]
    titulos = [i["titulo"] for i in api.get("/api/dashboard").json()["insights"]]
    assert "Recorrência: ELV-99 em Edifício Teste" in titulos


def test_fluxo_completo_de_atendimento(api):
    ocorrencia = api.post("/api/ocorrencias", json=NOVA).json()
    base = f"/api/ocorrencias/{ocorrencia['id']}"
    tecnico = next(t for t in api.get("/api/tecnicos").json() if t["status"] == "Disponível")
    status_tecnico = lambda: next(
        t["status"] for t in api.get("/api/tecnicos").json() if t["id"] == tecnico["id"]
    )
    laudo = {"diagnostico": "Contato com defeito", "solucao": "Contato substituído"}

    assert api.post(f"{base}/iniciar").status_code == 409
    assert api.post(f"{base}/atribuir", json={"tecnico_id": tecnico["id"]}).status_code == 200
    assert status_tecnico() == "Em Deslocamento"

    # Técnico ocupado não pode receber outro chamado
    outra = api.post("/api/ocorrencias", json=NOVA).json()
    conflito = api.post(f"/api/ocorrencias/{outra['id']}/atribuir", json={"tecnico_id": tecnico["id"]})
    assert conflito.status_code == 409

    assert api.post(f"{base}/concluir", json=laudo).status_code == 409
    assert api.post(f"{base}/iniciar").json()["status"] == "Em Atendimento"
    assert status_tecnico() == "Em Atendimento"
    final = api.post(f"{base}/concluir", json=laudo).json()
    assert final["status"] == "Concluída" and final["solucao"] == laudo["solucao"]
    assert status_tecnico() == "Disponível"


def test_cancelar_despacho_libera_o_tecnico(api):
    ocorrencia = api.post("/api/ocorrencias", json=NOVA).json()
    base = f"/api/ocorrencias/{ocorrencia['id']}"
    tecnico = next(t for t in api.get("/api/tecnicos").json() if t["status"] == "Disponível")
    api.post(f"{base}/atribuir", json={"tecnico_id": tecnico["id"]})
    cancelada = api.post(f"{base}/cancelar-despacho").json()
    assert cancelada["status"] == "Aberta" and cancelada["tecnico_id"] is None
    atual = next(t for t in api.get("/api/tecnicos").json() if t["id"] == tecnico["id"])
    assert atual["status"] == "Disponível"


def test_filtros_e_busca_sem_acento(api):
    achados = api.get("/api/ocorrencias", params={"busca": "acacias"}).json()
    assert achados and all("Acácias" in o["edificio"] for o in achados)
    criticas = api.get("/api/ocorrencias", params={"prioridade": "Crítica", "status": "Aberta"}).json()
    assert criticas and all(o["prioridade"] == "Crítica" and o["status"] == "Aberta" for o in criticas)
    ordem = [rules.PRIORIDADES.index(o["prioridade"])
             for o in api.get("/api/ocorrencias", params={"ordenar": "prioridade"}).json()]
    assert ordem == sorted(ordem)


def test_validacao_e_erros(api):
    assert api.post("/api/ocorrencias", json={**NOVA, "edificio": "   "}).status_code == 422
    assert api.post("/api/ocorrencias", json={**NOVA, "tipo": "Outro"}).status_code == 422
    assert api.post("/api/ocorrencias", json={**NOVA, "prioridade": "Baixa"}).status_code == 422
    assert api.get("/api/ocorrencias/9999").status_code == 404


def test_dashboard(api):
    dados = api.get("/api/dashboard").json()
    kpis = dados["kpis"]
    assert kpis["total"] == kpis["ativas"] + kpis["concluidas"]
    assert sum(i["total"] for i in dados["por_tipo"]) == kpis["total"]
    assert sum(i["total"] for i in dados["por_prioridade"]) == kpis["total"]
    assert kpis["mttr_minutos"] > 0 and dados["insights"] and dados["ranking"]


def test_dashboard_com_banco_vazio(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", tmp_path / "vazio.db")
    monkeypatch.setattr(config, "SEED_DEMO_DATA", False)
    with TestClient(app) as cliente:
        dados = cliente.get("/api/dashboard").json()
    assert dados["kpis"]["total"] == 0 and dados["kpis"]["mttr_minutos"] is None


def test_cors(api):
    resposta = api.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert resposta.headers["access-control-allow-origin"] == "http://localhost:5173"
