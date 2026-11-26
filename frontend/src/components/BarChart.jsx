import { slug } from '../utils/format.js'

/** Gráfico de barras horizontais em CSS. */
export default function BarChart({ title, data, colorByPriority = false }) {
  const max = Math.max(1, ...data.map((item) => item.total))
  const sum = data.reduce((total, item) => total + item.total, 0)

  return (
    <section className="panel">
      <header className="panel-header"><h2>{title}</h2></header>
      <ul className="bars">
        {data.map((item) => (
          <li key={item.nome}>
            <span className="bar-label">{item.nome}</span>
            <span className="bar-track" aria-hidden="true">
              <span
                className={`bar-fill ${colorByPriority ? `priority-${slug(item.nome)}` : ''}`}
                style={{ width: `${(item.total / max) * 100}%` }}
              />
            </span>
            <span className="bar-value">
              {item.total}
              <small>{sum ? Math.round((item.total / sum) * 100) : 0}%</small>
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}
