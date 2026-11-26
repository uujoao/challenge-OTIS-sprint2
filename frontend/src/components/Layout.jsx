import { NavLink } from 'react-router-dom'
import { ArrowUpDown, ClipboardList, LayoutDashboard, Truck } from 'lucide-react'

const LINKS = [
  { to: '/', label: 'Ocorrências', icon: ClipboardList },
  { to: '/despacho', label: 'Despacho', icon: Truck },
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
]

export default function Layout({ children }) {
  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark"><ArrowUpDown size={22} aria-hidden="true" /></span>
          <div>
            <strong>Central Vertical</strong>
            <small>Gestão de ocorrências</small>
          </div>
        </div>
        <nav aria-label="Módulos">
          {LINKS.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} end className="nav-link">
              <Icon size={19} aria-hidden="true" />
              {label}
            </NavLink>
          ))}
        </nav>
        <footer>
          Challenge 2026 · FIAP + OTIS
          <br />
          Protótipo acadêmico
        </footer>
      </aside>
      <main className="content">{children}</main>
    </div>
  )
}
