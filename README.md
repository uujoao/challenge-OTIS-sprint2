# Central Vertical — Gestão Inteligente de Ocorrências em Elevadores

MVP acadêmico do **Challenge 2026 FIAP + OTIS**: registro, triagem automática, despacho de
técnicos e dashboard gerencial. React + Vite (JavaScript) no frontend; FastAPI + SQLite no backend.

## 1. Estrutura de diretórios

```
challenge-otis/
├── README.md
├── .gitignore
├── backend/
│   ├── .env.example
│   ├── .python-version
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # API, CORS e inicialização
│   │   ├── config.py            # variáveis de ambiente
│   │   ├── database.py          # SQLite, tabelas e transações
│   │   ├── rules.py             # prioridade e SLA
│   │   ├── schemas.py           # validação das entradas
│   │   ├── seed.py              # dados de demonstração
│   │   ├── utils.py
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── dashboard.py
│   │   │   ├── occurrences.py
│   │   │   └── technicians.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── insights.py      # KPIs, ranking e insights
│   │       └── occurrences.py   # fluxo de atendimento
│   └── tests/
│       ├── __init__.py
│       └── test_api.py
└── frontend/
    ├── .env.example
    ├── index.html
    ├── package.json
    ├── package-lock.json
    ├── vercel.json
    ├── vite.config.js
    ├── public/favicon.svg
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── api/client.js
        ├── hooks/         (useApi, useNow, useOptions)
        ├── utils/format.js
        ├── components/    (Layout, formulários, modais, cartões, gráficos)
        ├── pages/         (OccurrencesPage, DispatchPage, DashboardPage)
        └── styles/        (base, layout, components, pages)
```

## 2. Rodando localmente

Pré-requisitos: **Python 3.11+** e **Node.js 20.19+ ou 22.12+**. Use dois terminais.

### Terminal 1 — backend

Windows (PowerShell):

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

Linux / macOS:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API em http://localhost:8000 e documentação interativa em http://localhost:8000/docs.

### Terminal 2 — frontend

```bash
cd frontend
npm install
npm run dev
```

Abra http://localhost:5173.

### Sobre o `npm create vite@latest`

O projeto Vite **já está criado** em `frontend/`; basta o `npm install`. Se precisar mostrar como
criar um do zero, faça em **outra pasta** (para não sobrescrever o projeto):

```bash
npm create vite@latest meu-frontend -- --template react
cd meu-frontend
npm install
npm install react-router-dom lucide-react
```

### Testes do backend

Com o ambiente virtual ativado, dentro de `backend/`:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

### Recriar os dados de demonstração

Pare o backend, apague `backend/data/otis.db` e inicie de novo. Os horários do seed são relativos ao
momento da criação, então vale recriar o banco antes de uma apresentação.

## 3. Regras de negócio (`backend/app/rules.py`)

| Tipo                  | Prioridade base | SLA (até a conclusão) |
|-----------------------|-----------------|-----------------------|
| Passageiro Preso      | Crítica         | 30 min                |
| Queda de Energia      | Alta            | 2 h                   |
| Falha Técnica         | Alta            | 4 h                   |
| Ruído/Vibração        | Média           | 24 h                  |
| Manutenção Preventiva | Baixa           | 72 h                  |

Agravantes (não se aplicam à preventiva):

- Descrição cita risco (fumaça, fogo, pessoa ferida, alagamento etc.): vira **Crítica**.
- Edifício de saúde (hospital, clínica, UPA etc.): sobe um nível.
- Elevador com 2 ou mais falhas anteriores em 30 dias: sobe um nível.

Quando a prioridade sobe, o SLA é reduzido (Crítica 30 min, Alta 4 h, Média 24 h).
A justificativa fica gravada e aparece nos detalhes da ocorrência.
A análise de texto é por palavras-chave, uma simplificação própria de MVP.

**Fluxo:** Aberta → Em Despacho → Em Atendimento → Concluída. O despacho pode ser cancelado
antes do início do atendimento. Um técnico só recebe um chamado por vez.

**KPIs:** MTTR = média entre abertura e conclusão (sem preventivas).
Taxa de resolução = concluídas ÷ total.

## 4. Endpoints

| Método | Rota                                       | Função                         |
|--------|--------------------------------------------|--------------------------------|
| GET    | `/api/health`                              | Verificação de saúde           |
| GET    | `/api/opcoes`                              | Listas e regras                |
| GET    | `/api/ocorrencias`                         | Lista (`status`, `prioridade`, `busca`, `ordenar`) |
| POST   | `/api/ocorrencias`                         | Abre e classifica              |
| GET    | `/api/ocorrencias/{id}`                    | Detalhes                       |
| POST   | `/api/ocorrencias/{id}/atribuir`           | Despacha técnico               |
| POST   | `/api/ocorrencias/{id}/cancelar-despacho`  | Libera o técnico               |
| POST   | `/api/ocorrencias/{id}/iniciar`            | Inicia atendimento             |
| POST   | `/api/ocorrencias/{id}/concluir`           | Registra diagnóstico e solução |
| GET/POST | `/api/tecnicos`                          | Lista e cadastra técnicos      |
| GET    | `/api/dashboard`                           | KPIs, gráficos, ranking, insights |

## 5. Deploy (Railway + Vercel)

Ordem: GitHub → Railway (backend) → Vercel (frontend) → liberar o CORS.

### 5.1 Enviar para o GitHub

Crie um repositório **vazio** no GitHub e, na pasta `challenge-otis`:

```bash
git init
git add .
git commit -m "MVP Challenge OTIS"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/challenge-otis.git
git push -u origin main
```

### 5.2 Backend na Railway

1. Em https://railway.com, entre com o GitHub.
2. **New Project → Empty Project**. Adicione um **Empty Service** chamado `backend`.
3. No serviço, aba **Settings**:
   - **Root Directory:** `/backend`
   - **Source → Connect Repo:** seu repositório, branch `main`
   - **Custom Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Healthcheck Path:** `/api/health`
4. Crie o volume (para o SQLite não ser apagado a cada deploy): `Ctrl+K` (ou botão direito no
   quadro do projeto) → **Volume** → conecte ao `backend` → **Mount path:** `/app/data`.
   O sistema detecta o volume sozinho.
5. Clique em **Deploy** para aplicar as mudanças e aguarde ficar verde.
6. **Settings → Networking → Generate Domain**.
7. Abra `https://SEU-BACKEND.up.railway.app/api/health`. Deve aparecer `{"status":"ok"}`.

Use apenas **1 réplica** (SQLite é um arquivo local).

### 5.3 Frontend na Vercel

1. Em https://vercel.com, entre com o GitHub.
2. **Add New → Project** e importe o repositório.
3. **Root Directory:** `frontend`. O preset deve ser **Vite** (build `npm run build`, saída `dist`).
4. Em **Environment Variables**: nome `VITE_API_URL`, valor `https://SEU-BACKEND.up.railway.app`
   (sem barra no final).
5. **Deploy** e copie o domínio de produção (ex.: `https://challenge-otis.vercel.app`).

### 5.4 Liberar o CORS

1. Railway → serviço `backend` → **Variables → New Variable**.
2. `CORS_ORIGINS` = `https://challenge-otis.vercel.app` (o seu domínio de produção).
3. Aplique o deploy. Para incluir também o ambiente local, separe por vírgula:
   `https://challenge-otis.vercel.app,http://localhost:5173`

Abra o site da Vercel e teste: criar ocorrência → despachar → iniciar → concluir.

### 5.5 Problemas comuns

| Sintoma | Solução |
|---|---|
| Tela cita `localhost:8000` em produção | Cadastre `VITE_API_URL` na Vercel e faça **Redeploy** (o valor entra no build). |
| API no ar, mas o site não conecta (erro de CORS no console) | `CORS_ORIGINS` deve ser igual ao endereço do site. URLs de preview da Vercel são diferentes da de produção. |
| Railway: "No start command found" ou falha no build | Confira Root Directory `/backend` e o Start Command. |
| Domínio da Railway responde "Application failed to respond" | O comando precisa de `--host 0.0.0.0 --port $PORT`. |
| Dados somem após novo deploy | O volume não está conectado em `/app/data`. |
| Quero dados de demonstração novos em produção | Defina `DATABASE_PATH=/app/data/demo2.db` (nome novo) e faça o deploy. |

### 5.6 Custos (consultado em 25/11/2026)

A Railway oferece teste de US$ 5 por 30 dias sem cartão; quando acaba, os serviços param. Há um
plano Free com US$ 1 de crédito mensal (serviços entram em repouso quando ociosos, então o primeiro
acesso pode demorar) e o Hobby por US$ 5/mês. Confira em https://railway.com/pricing antes da
apresentação.

## 6. Limitações do MVP

- **Não há login nem controle de acesso:** quem tiver o endereço consegue criar e alterar chamados.
  Use somente dados fictícios.
- "Tempo real" é feito por atualização automática a cada 10–15 segundos.
- "Sensor IoT" é um canal de origem selecionável; não há integração com sensores físicos.
