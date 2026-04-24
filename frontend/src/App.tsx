import { Activity } from 'lucide-react'
import { NavLink, Outlet } from 'react-router-dom'
import './App.css'

function App() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h2>A/B Testing</h2>
        <p>Experiment Analytics</p>
        <nav>
          <NavLink to="/" end className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            Overview
          </NavLink>
          <NavLink to="/experiments" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            Experiments
          </NavLink>
          <NavLink to="/segments" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            Segments
          </NavLink>
          <NavLink to="/statistical-tests" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
            Statistical Tests
          </NavLink>
        </nav>
      </aside>

      <main className="content">
        <header className="topbar">
          <div>
            <h1>Experiment Performance Dashboard</h1>
            <p>Data-driven experimentation platform for product optimization.</p>
          </div>
          <div className="status-wrap">
            <span className="status neutral">v1.0</span>
            <span className="status success">Live API</span>
          </div>
        </header>
        <Outlet />

        <footer className="footer">
          <Activity size={14} />
          A/B Experimentation Analytics Dashboard © {new Date().getFullYear()}
        </footer>
      </main>
    </div>
  )
}

export default App
