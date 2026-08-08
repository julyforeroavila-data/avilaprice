import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import Cotizador from './pages/Cotizador'
import Clientes from './pages/Clientes'
import Ordenes from './pages/Ordenes'
import Dashboard from './pages/Dashboard'

const qc = new QueryClient()

const NAV = [
  { to: '/',          label: 'Cotizador',  icon: '⚡' },
  { to: '/ordenes',   label: 'Órdenes',    icon: '📋' },
  { to: '/clientes',  label: 'Clientes',   icon: '👥' },
  { to: '/dashboard', label: 'Dashboard',  icon: '📊' },
]

const navStyle = ({ isActive }) => ({
  display: 'flex', alignItems: 'center', gap: 6,
  padding: '7px 14px', borderRadius: 8, textDecoration: 'none',
  fontSize: 13, fontWeight: 500, transition: 'all .15s',
  background: isActive ? '#FF6B1A' : 'transparent',
  color: isActive ? '#fff' : '#8892A4',
})

export default function App() {
  return (
    <QueryClientProvider client={qc}>
      <BrowserRouter>
        <div style={{ minHeight: '100vh', background: '#0A0E1A', color: '#E8E8E8', fontFamily: 'Inter, system-ui, sans-serif' }}>

          {/* TOPBAR */}
          <div style={{ background: '#111827', borderBottom: '1px solid #1E2840', padding: '0 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: 52 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <div style={{ width: 28, height: 28, background: 'linear-gradient(135deg,#FF6B1A,#FF9A3C)', borderRadius: 7, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 14 }}>⚡</div>
              <span style={{ fontWeight: 700, fontSize: 15 }}>ODFAB <span style={{ color: '#FF6B1A' }}>Pro</span></span>
              <span style={{ fontSize: 11, color: '#8892A4' }}>· Avila & Avila Ingenieros</span>
            </div>
            <nav style={{ display: 'flex', gap: 4 }}>
              {NAV.map(n => (
                <NavLink key={n.to} to={n.to} end={n.to === '/'} style={navStyle}>
                  <span>{n.icon}</span>{n.label}
                </NavLink>
              ))}
            </nav>
          </div>

          {/* CONTENT */}
          <Routes>
            <Route path="/"          element={<Cotizador />} />
            <Route path="/ordenes"   element={<Ordenes />} />
            <Route path="/clientes"  element={<Clientes />} />
            <Route path="/dashboard" element={<Dashboard />} />
          </Routes>
        </div>
        <Toaster position="bottom-center" toastOptions={{ style: { background: '#111827', color: '#E8E8E8', border: '1px solid #1E2840' } }} />
      </BrowserRouter>
    </QueryClientProvider>
  )
}
