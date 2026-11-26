import { Activity, CircleCheck, Info, RefreshCw, Siren, Timer, TriangleAlert } from 'lucide-react'
import { api } from '../api/client.js'
import BarChart from '../components/BarChart.jsx'
import { Empty, ErrorBox, Loading } from '../components/Feedback.jsx'
import PageHeader from '../components/PageHeader.jsx'
import { useApi } from '../hooks/useApi.js'
import { formatDateTime, formatDuration } from '../utils/format.js'

const INSIGHT_STYLE = {
  critico: { icon: Siren, label: 'Crítico' },
  atencao: { icon: TriangleAlert, label: 'Atenção' },
  info: { icon: Info, label: 'Informativo' },
  ok: { icon: CircleCheck, label: 'Normal' },
}

const percent = (value) => (value === null ? '—' : `${value.toLocaleString('pt-BR')}%`)

function KpiCard({ label, value, hint, icon: Icon, danger = false }) {
  return (
    <article className={danger ? 'kpi kpi-danger' : 'kpi'}>
      <header>
        <span>{label}</span>
        <Icon size={20} aria-hidden="true" />
      </header>
      <strong>{value}</strong>
      <small>{hint}</small>
    </article>
  )
}

export default function DashboardPage() {
  const { data, error, reload } = useApi(api.getDashboard, 10000)
  const kpis = data?.kpis

  return (
    <>
      <PageHeader title="Dashboard Gerencial" subtitle="Indicadores para tomada de decisão">
        {data && <span className="updated">Atualizado em {formatDateTime(data.gerado_em)}</span>}
        <button type="button" className="button button-ghost" onClick={reload}>
          <RefreshCw size={17} aria-hidden="true" /> Atualizar
        </button>
      </PageHeader>

      {error && <ErrorBox message={error} onRetry={reload} />}
      {!data ? (
        !error && <Loading />
      ) : (
        <>
          <section className="kpis" aria-label="Indicadores principais">
            <KpiCard label="Total de ocorrências" value={kpis.total} icon={Activity}
              hint={`${kpis.ativas} ativas · ${kpis.concluidas} concluídas`} />
            <KpiCard label="Críticos ativos" value={kpis.criticas_ativas} icon={Siren} danger={kpis.criticas_ativas > 0}
              hint={`Chamados ativos com SLA vencido: ${kpis.sla_estourados_ativos}`} />
            <KpiCard label="MTTR" value={formatDuration(kpis.mttr_minutos)} icon={Timer}
              hint="Média da abertura à conclusão, sem preventivas" />
            <KpiCard label="Taxa de resolução" value={percent(kpis.taxa_resolucao)} icon={CircleCheck}
              hint={`${percent(kpis.cumprimento_sla)} das concluídas dentro do SLA`} />
          </section>

          <section className="panel">
            <header className="panel-header">
              <div>
                <h2>Insights inteligentes</h2>
                <p>Gerados automaticamente a partir das regras de negócio</p>
              </div>
            </header>
            <ul className="insights">
              {data.insights.map((insight) => {
                const { icon: Icon, label } = INSIGHT_STYLE[insight.nivel]
                return (
                  <li key={insight.titulo} className={`insight insight-${insight.nivel}`}>
                    <Icon size={20} aria-label={label} />
                    <div>
                      <strong>{insight.titulo}</strong>
                      <p>{insight.mensagem}</p>
                      <small>Ação sugerida: {insight.acao}</small>
                    </div>
                  </li>
                )
              })}
            </ul>
          </section>

          <div className="charts">
            <BarChart title="Ocorrências por tipo" data={data.por_tipo} />
            <BarChart title="Ocorrências por criticidade" data={data.por_prioridade} colorByPriority />
          </div>

          <section className="panel table-wrapper">
            <header className="panel-header">
              <div>
                <h2>Elevadores com maior recorrência de falhas</h2>
                <p>Apoio à manutenção preditiva (preventivas não contam como falha)</p>
              </div>
            </header>
            {!data.ranking.length ? (
              <Empty>Ainda não há falhas registradas.</Empty>
            ) : (
              <table className="table table-static">
                <thead>
                  <tr>
                    <th>#</th><th>Edifício / Elevador</th><th>Últimos 30 dias</th><th>Total</th>
                    <th>Falha mais frequente</th><th>Última falha</th>
                  </tr>
                </thead>
                <tbody>
                  {data.ranking.map((item, index) => (
                    <tr key={`${item.edificio}-${item.elevador_id}`}>
                      <td data-label="Posição">{index + 1}º</td>
                      <td data-label="Elevador">
                        <strong>{item.edificio}</strong>
                        <small>{item.elevador_id} · {item.modelo}</small>
                      </td>
                      <td data-label="Últimos 30 dias">
                        <span className={item.falhas_recentes > 2 ? 'badge priority-critica' : 'badge badge-outline'}>
                          {item.falhas_recentes}
                        </span>
                      </td>
                      <td data-label="Total">{item.total_falhas}</td>
                      <td data-label="Mais frequente">{item.tipo_mais_frequente}</td>
                      <td data-label="Última falha">{formatDateTime(item.ultima_falha)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </section>
        </>
      )}
    </>
  )
}
