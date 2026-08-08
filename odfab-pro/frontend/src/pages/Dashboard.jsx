import { useQuery } from '@tanstack/react-query'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import { ordenesAPI, clientesAPI, cotizacionesAPI } from '../api/client'

const fCOP = v => '$' + Math.round(v || 0).toLocaleString('es-CO')
const COLORS = ['#FF6B1A', '#00D4FF', '#A78BFA', '#00FF88', '#FFD700', '#FF4488']

const KPI = ({ label, value, sub, color = '#FF6B1A' }) => (
  <div style={{ background: '#111827', border: '1px solid #1E2840', borderRadius: 10, padding: 14, textAlign: 'center' }}>
    <div style={{ fontSize: 24, fontWeight: 700, color, fontFamily: 'monospace' }}>{value}</div>
    <div style={{ fontSize: 11, color: '#E8E8E8', marginTop: 2, fontWeight: 500 }}>{label}</div>
    {sub && <div style={{ fontSize: 10, color: '#8892A4', marginTop: 2 }}>{sub}</div>}
  </div>
)

export default function Dashboard() {
  const { data: ordenes = [] } = useQuery({ queryKey: ['ordenes-dash'], queryFn: () => ordenesAPI.listar().then(r => r.data) })
  const { data: cotizaciones = [] } = useQuery({ queryKey: ['cotiz-dash'], queryFn: () => cotizacionesAPI.listar().then(r => r.data) })
  const { data: clientes = [] } = useQuery({ queryKey: ['clientes-dash'], queryFn: () => clientesAPI.listar().then(r => r.data) })

  const totalOFs      = ordenes.length
  const abiertas      = ordenes.filter(o => o.estado === 'ABIERTA').length
  const enProceso     = ordenes.filter(o => o.estado === 'EN_PROCESO').length
  const totalFacturado= ordenes.reduce((s, o) => s + (o.total || 0), 0)
  const totalClientes = clientes.length

  // Datos para gráfico de estados
  const estadoData = [
    { name: 'Abiertas', value: abiertas },
    { name: 'En proceso', value: enProceso },
    { name: 'Entregadas', value: ordenes.filter(o => o.estado === 'ENTREGADA').length },
  ].filter(d => d.value > 0)

  // Últimas OFs
  const ultimasOFs = [...ordenes].slice(0, 8)

  return (
    <div style={{ padding: 20, overflowY: 'auto', height: 'calc(100vh - 88px)' }}>

      <div style={{ marginBottom: 20 }}>
        <div style={{ fontSize: 15, fontWeight: 700, marginBottom: 4 }}>Dashboard operativo</div>
        <div style={{ fontSize: 12, color: '#8892A4' }}>Datos en tiempo real desde PostgreSQL · Conecta Power BI a la misma base de datos</div>
      </div>

      {/* KPIs */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 10, marginBottom: 20 }}>
        <KPI label="Total OFs" value={totalOFs} color="#FF6B1A" />
        <KPI label="Abiertas" value={abiertas} color="#00D4FF" />
        <KPI label="En proceso" value={enProceso} color="#FFD700" />
        <KPI label="Total cotizado" value={fCOP(totalFacturado)} sub="histórico" color="#00FF88" />
        <KPI label="Clientes" value={totalClientes} color="#A78BFA" />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16, marginBottom: 16 }}>

        {/* Últimas OFs */}
        <div style={{ background: '#111827', border: '1px solid #1E2840', borderRadius: 12, padding: 16 }}>
          <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 12, color: '#E8E8E8' }}>Últimas órdenes</div>
          {ultimasOFs.length === 0 && <div style={{ color: '#8892A4', fontSize: 12, textAlign: 'center', padding: 24 }}>Sin órdenes aún</div>}
          {ultimasOFs.map(of => (
            <div key={of.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '7px 0', borderBottom: '1px solid #1E2840', fontSize: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <span style={{ fontFamily: 'monospace', color: '#00D4FF', fontWeight: 700 }}>OF-{of.numero_of}</span>
                <span style={{ color: '#8892A4' }}>{of.proyecto || '—'}</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <span style={{ fontFamily: 'monospace', color: '#FF6B1A', fontWeight: 600 }}>{fCOP(of.total)}</span>
                <span style={{ fontSize: 10, padding: '2px 7px', borderRadius: 4, background: of.estado === 'ABIERTA' ? '#00D4FF22' : of.estado === 'EN_PROCESO' ? '#FFD70022' : '#00FF8822', color: of.estado === 'ABIERTA' ? '#00D4FF' : of.estado === 'EN_PROCESO' ? '#FFD700' : '#00FF88' }}>
                  {of.estado}
                </span>
              </div>
            </div>
          ))}
        </div>

        {/* Pie estados */}
        <div style={{ background: '#111827', border: '1px solid #1E2840', borderRadius: 12, padding: 16 }}>
          <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 12 }}>OFs por estado</div>
          {estadoData.length > 0 ? (
            <>
              <ResponsiveContainer width="100%" height={160}>
                <PieChart>
                  <Pie data={estadoData} cx="50%" cy="50%" innerRadius={45} outerRadius={70} dataKey="value">
                    {estadoData.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
                  </Pie>
                  <Tooltip formatter={v => [v, 'OFs']} contentStyle={{ background: '#111827', border: '1px solid #1E2840', borderRadius: 8, fontSize: 11 }} />
                </PieChart>
              </ResponsiveContainer>
              {estadoData.map((d, i) => (
                <div key={d.name} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: '#8892A4', marginTop: 4 }}>
                  <span><span style={{ color: COLORS[i] }}>●</span> {d.name}</span>
                  <span style={{ fontFamily: 'monospace', color: '#E8E8E8' }}>{d.value}</span>
                </div>
              ))}
            </>
          ) : <div style={{ color: '#8892A4', fontSize: 12, textAlign: 'center', padding: 40 }}>Sin datos aún</div>}
        </div>
      </div>

      {/* Power BI info */}
      <div style={{ background: '#0A1628', border: '1px solid #00D4FF33', borderRadius: 12, padding: 14, display: 'flex', alignItems: 'center', gap: 12 }}>
        <div style={{ fontSize: 28, flexShrink: 0 }}>📊</div>
        <div>
          <div style={{ fontSize: 13, fontWeight: 600, color: '#00D4FF', marginBottom: 3 }}>Conecta Power BI Desktop a esta base de datos</div>
          <div style={{ fontSize: 12, color: '#8892A4' }}>
            En Power BI: <span style={{ fontFamily: 'monospace', color: '#E8E8E8' }}>Obtener datos → PostgreSQL</span> → ingresa las credenciales de Supabase/Railway → selecciona las tablas <span style={{ fontFamily: 'monospace', color: '#FF6B1A' }}>clientes, ordenes_fabricacion, cotizaciones</span> → construye tus reportes con datos en tiempo real.
          </div>
        </div>
      </div>
    </div>
  )
}
