"""Dados de demonstração inseridos apenas quando o banco está vazio.

Os horários são relativos ao momento em que o banco é criado, para o dashboard
sempre abrir com dados "recentes".
"""
from datetime import timedelta

from .database import transacao
from .services import occurrences
from .utils import agora, para_iso

# (nome, especialidade, região)
TECNICOS = [
    ("Carlos Mendes", "Resgate e Emergências", "Zona Sul"),
    ("Fernanda Rocha", "Eletrônica e Controle", "Centro"),
    ("Ricardo Alves", "Elétrica e Energia", "Zona Oeste"),
    ("Juliana Santos", "Mecânica e Tração", "Zona Norte"),
    ("Marcos Oliveira", "Manutenção Preventiva", "Zona Leste"),
    ("Patrícia Lima", "Portas e Cabine", "Zona Sul"),
]

# nome curto -> (edifício, endereço, região)
LOCAIS = {
    "aurora": ("Edifício Aurora Paulista", "Av. Paulista, 1500", "Centro"),
    "acacias": ("Residencial Parque das Acácias", "Rua das Acácias, 210 - Moema", "Zona Sul"),
    "horizonte": ("Centro Empresarial Horizonte", "Av. Eng. Luís Carlos Berrini, 900", "Zona Sul"),
    "hospital": ("Hospital Santa Clara", "Rua Voluntários da Pátria, 1830 - Santana", "Zona Norte"),
    "shopping": ("Shopping Vila Leste", "Av. Aricanduva, 3200", "Zona Leste"),
    "pinheiros": ("Torre Pinheiros Corporate", "Rua dos Pinheiros, 870", "Zona Oeste"),
    "ipes": ("Condomínio Jardim dos Ipês", "Rua Tuiuti, 455 - Tatuapé", "Zona Leste"),
    "republica": ("Galeria Comercial República", "Praça da República, 76", "Centro"),
    "serra": ("Residencial Serra Verde", "Rua Dr. César, 310 - Santana", "Zona Norte"),
}

# Chamados já concluídos:
# (horas atrás, local, elevador, modelo, tipo, canal, descrição, índice do técnico,
#  min. até despacho, min. até chegada, min. até conclusão, diagnóstico, solução)
CONCLUIDOS = [
    (1080, "shopping", "ESC-01", "Escada rolante Link", "Falha Técnica", "Sensor IoT",
     "Escada rolante parou e não reinicia pelo comando local.", 1, 10, 45, 190,
     "Sensor do pente acionado por objeto preso.", "Remoção do objeto, teste de segurança e rearme."),
    (912, "hospital", "ELV-01", "Gen2", "Manutenção Preventiva", "App Cliente",
     "Revisão mensal programada do elevador de macas.", 4, 120, 600, 780,
     "Componentes dentro dos padrões.", "Lubrificação das guias e ajuste das portas."),
    (680, "pinheiros", "ELV-03", "Gen3", "Queda de Energia", "Sensor IoT",
     "Interrupção de energia no prédio, cabine parada sem ocupantes.", 2, 8, 35, 105,
     "Disjuntor do quadro de força desarmado após oscilação da rede.",
     "Rearme do disjuntor e teste do resgate automático."),
    (432, "aurora", "ELV-02", "Gen2", "Ruído/Vibração", "App Cliente",
     "Vibração percebida na cabine entre o 8º e o 12º andar.", 3, 60, 180, 420,
     "Desgaste nas corrediças da cabine.", "Substituição das corrediças e alinhamento."),
    (360, "ipes", "ELV-01", "Gen2", "Passageiro Preso", "Telefone/Emergência",
     "Moradora presa na cabine entre o 3º e o 4º andar.", 0, 2, 17, 26,
     "Falha no contato da porta de pavimento.", "Resgate seguro e troca do contato da porta."),
    (290, "horizonte", "ELV-05", "SkyRise", "Falha Técnica", "Sensor IoT",
     "Erro recorrente de nivelamento reportado pelo controlador.", 1, 15, 55, 170,
     "Sensor de posição descalibrado.", "Recalibração do sensor e atualização de parâmetros."),
    (210, "republica", "ELV-02", "Gen2", "Manutenção Preventiva", "App Cliente",
     "Inspeção trimestral solicitada pela administradora.", 4, 240, 900, 1100,
     "Cabos e freio em boas condições.", "Limpeza do poço e relatório emitido."),
    (150, "aurora", "ELV-02", "Gen2", "Falha Técnica", "Sensor IoT",
     "Porta da cabine reabrindo repetidamente no térreo.", 5, 12, 50, 160,
     "Operador de porta com correia frouxa.", "Tensionamento da correia e ajuste do operador."),
    (96, "serra", "ELV-01", "Gen2", "Passageiro Preso", "Telefone/Emergência",
     "Duas pessoas presas na cabine no 6º andar.", 3, 5, 31, 44,
     "Oscilação de energia travou o controlador.", "Resgate, reinicialização e verificação das baterias."),
    (52, "shopping", "ELV-02", "Gen3", "Ruído/Vibração", "App Cliente",
     "Ruído metálico durante a descida.", 3, 90, 300, 510,
     "Polia de desvio sem lubrificação adequada.", "Lubrificação e reaperto dos suportes."),
    (28, "hospital", "ELV-02", "Gen2", "Falha Técnica", "Sensor IoT",
     "Botoeira do 2º andar sem resposta.", 1, 10, 40, 95,
     "Placa da botoeira com mau contato.", "Substituição da placa e teste em todos os andares."),
]

# Chamados ativos:
# (minutos atrás, local, elevador, modelo, tipo, canal, descrição, status, índice do técnico)
ATIVOS = [
    (4320 - 900, "ipes", "ELV-02", "Gen2", "Manutenção Preventiva", "App Cliente",
     "Agendamento de revisão preventiva antes da assembleia do condomínio.", "Aberta", None),
    (310, "serra", "ELV-02", "Gen2", "Ruído/Vibração", "App Cliente",
     "Moradores relatam barulho ao parar no 5º andar.", "Aberta", None),
    (110, "pinheiros", "ELV-01", "Gen3", "Falha Técnica", "Sensor IoT",
     "Sensor acusa sobreaquecimento do motor de tração.", "Em Atendimento", 2),
    (75, "aurora", "ELV-02", "Gen2", "Falha Técnica", "Telefone/Emergência",
     "Elevador parado no térreo com portas abertas, sem responder a chamadas.", "Aberta", None),
    (50, "republica", "ELV-01", "Gen2", "Queda de Energia", "Sensor IoT",
     "Queda de energia na região, elevador operando no modo de emergência.", "Em Despacho", 1),
    (21, "horizonte", "ELV-04", "SkyRise", "Passageiro Preso", "Telefone/Emergência",
     "Três pessoas presas na cabine no 14º andar.", "Em Atendimento", 0),
    (7, "acacias", "ELV-01", "Gen2", "Passageiro Preso", "Telefone/Emergência",
     "Idoso preso na cabine entre o térreo e o 1º andar.", "Aberta", None),
]


def popular_se_vazio() -> bool:
    """Insere os dados de demonstração. Retorna True se algo foi inserido."""
    with transacao(escrita=True) as conexao:
        vazio = conexao.execute(
            "SELECT (SELECT COUNT(*) FROM ocorrencias) + (SELECT COUNT(*) FROM tecnicos)"
        ).fetchone()[0] == 0
        if not vazio:
            return False

        ids_tecnicos = [
            conexao.execute(
                "INSERT INTO tecnicos (nome, especialidade, regiao) VALUES (?, ?, ?)", tecnico
            ).lastrowid
            for tecnico in TECNICOS
        ]
        momento = agora()

        def abrir(abertura, local, elevador, modelo, tipo, canal, descricao):
            edificio, endereco, regiao = LOCAIS[local]
            return occurrences.criar(conexao, {
                "edificio": edificio, "endereco": endereco, "regiao": regiao,
                "elevador_id": elevador, "modelo": modelo, "tipo": tipo,
                "canal": canal, "descricao": descricao,
            }, abertura)

        # Do mais antigo para o mais novo, para a reincidência ser calculada corretamente
        for (horas, *dados, tecnico, despacho, chegada, fim, diagnostico, solucao) in CONCLUIDOS:
            abertura = momento - timedelta(hours=horas)
            ocorrencia_id = abrir(abertura, *dados)
            conexao.execute(
                """UPDATE ocorrencias
                      SET status = 'Concluída', tecnico_id = ?, despachada_em = ?,
                          atendimento_em = ?, concluida_em = ?, diagnostico = ?, solucao = ?
                    WHERE id = ?""",
                (
                    ids_tecnicos[tecnico],
                    *(para_iso(abertura + timedelta(minutes=m)) for m in (despacho, chegada, fim)),
                    diagnostico, solucao, ocorrencia_id,
                ),
            )

        for (minutos, *dados, status, tecnico) in ATIVOS:
            abertura = momento - timedelta(minutes=minutos)
            ocorrencia_id = abrir(abertura, *dados)
            if tecnico is None:
                continue
            despacho = para_iso(abertura + timedelta(minutes=3))
            chegada = (
                para_iso(abertura + timedelta(minutes=15)) if status == "Em Atendimento" else None
            )
            conexao.execute(
                """UPDATE ocorrencias SET status = ?, tecnico_id = ?, despachada_em = ?,
                          atendimento_em = ? WHERE id = ?""",
                (status, ids_tecnicos[tecnico], despacho, chegada, ocorrencia_id),
            )
            conexao.execute(
                "UPDATE tecnicos SET status = ? WHERE id = ?",
                ("Em Atendimento" if chegada else "Em Deslocamento", ids_tecnicos[tecnico]),
            )
        return True
