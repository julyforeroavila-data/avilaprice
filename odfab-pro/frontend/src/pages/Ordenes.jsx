import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { ordenesAPI } from '../api/client'

const ESTADOS = ['ABIERTA', 'EN_PROCESO', 'ENTREGADA']
const ESTADO_COLOR = { ABIERTA: '#00D4FF', EN_PROCESO: '#FFD700', ENTREGADA: '#00FF88', CANCELADA: '#FF4444' }
const fCOP = v => '$' + Math.round(v).toLocaleString('es-CO')

export default function Ordenes() {
  const qc = useQueryClient()
  const [filtro, setFiltro] = useState('')
  const [sel, setSel] = useState(null)

  const { data: ordenes = [], isLoading } = useQuery({
    queryKey: ['ordenes', filtro],
    queryFn: () => ordenesAPI.listar(filtro).then(r => r.data),
  })

  const cambiarEstado = useMutation({
    mutationFn: ({ num, estado }) => ordenesAPI.cambiarEstado(num, estado),
    onSuccess: () => { qc.invalidateQueries(['ordenes']); toast.success('Estado actualizado') },
  })

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 360px', height: 'calc(100vh - 88px)' }}>

      {/* Lista */}
      <div style={{ overflowY: 'auto', padding: 20 }}>
        <div style={{ display: 'flex', gap: 8, marginBottom: 14, alignItems: 'center' }}>
          <input placeholder="Buscar OF, cliente, proyecto..." style={{ flex: 1, background: '#111827', border: '1px solid #1E2840', borderRadius: 7, padding: '8px 12px', color: '#E8E8E8', fontSize: 13, outline: 'none' }} />
          <div style={{ display: 'flex', gap: 5 }}>
            {['', ...ESTADOS].map(e => (
              <button key={e} onClick={() => setFiltro(e)}
                style={{ padding: '6px 12px', borderRadius: 7, border: '1px solid', cursor: 'pointer', fontSize: 11, fontWeight: 600, background: filtro === e ? (ESTADO_COLOR[e] || '#FF6B1A') + '22' : 'transparent', borderColor: filtro === e ? (ESTADO_COLOR[e] || '#FF6B1A') : '#1E2840', color: filtro === e ? (ESTADO_COLOR[e] || '#FF6B1A') : '#8892A4' }}>
                {e || 'Todas'}
              </button>
            ))}
          </div>
        </div>

        {isLoading && <div style={{ textAlign: 'center', padding: 40, color: '#8892A4' }}>Cargando...</div>}

        {ordenes.map(of => (
          <div key={of.id} onClick={() => setSel(of)}
            style={{ background: sel?.id === of.id ? '#FF6B1A0D' : '#111827', border: `1px solid ${sel?.id === of.id ? '#FF6B1A44' : '#1E2840'}`, borderRadius: 10, padding: 14, marginBottom: 8, cursor: 'pointer', display: 'flex', justifyContent: 'space-between', alignItems: 'center', transition: 'all .1s' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                <span style={{ fontFamily: 'monospace', fontSize: 13, fontWeight: 700, color: '#00D4FF' }}>OF-{of.numero_of}</span>
                <span style={{ fontSize: 13, fontWeight: 500 }}>{of.proyecto || '—'}</span>
                <span style={{ fontSize: 10, padding: '2px 7px', borderRadius: 4, background: (ESTADO_COLOR[of.estado] || '#8892A4') + '22', color: ESTADO_COLOR[of.estado] || '#8892A4', border: `1px solid ${(ESTADO_COLOR[of.estado] || '#8892A4')}33` }}>
                  {of.estado}
                </span>
              </div>
              <div style={{ fontSize: 11, color: '#8892A4' }}>
                {of.responsable} · {of.fecha_inicio || '—'}
              </div>
            </div>
            <div style={{ textAlign: 'right' }}>
              <div style={{ fontFamily: 'monospace', fontSize: 15, fontWeight: 700, color: '#FF6B1A' }}>{fCOP(of.total)}</div>
            </div>
          </div>
        ))}

        {!isLoading && !ordenes.length && (
          <div style={{ textAlign: 'center', padding: 48, color: '#8892A4' }}>
            <div style={{ fontSize: 36, marginBottom: 10 }}>📋</div>
            <div>Sin órdenes {filtro ? `con estado "${filtro}"` : ''}</div>
          </div>
        )}
      </div>

      {/* Detalle */}
      <div style={{ borderLeft: '1px solid #1E2840', background: '#111827', overflowY: 'auto', padding: 20 }}>
        {!sel ? (
          <div style={{ textAlign: 'center', padding: 48, color: '#8892A4' }}>
            <div style={{ fontSize: 36, marginBottom: 10 }}>👈</div>
            <div>Selecciona una OF</div>
          </div>
        ) : (
          <>
            <div style={{ marginBottom: 16 }}>
              <div style={{ fontFamily: 'monospace', fontSize: 20, fontWeight: 700, color: '#FF6B1A', marginBottom: 4 }}>OF-{sel.numero_of}</div>
              <div style={{ fontSize: 12, color: '#8892A4' }}>{sel.proyecto || '—'} · {sel.fecha_inicio}</div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8, marginBottom: 14 }}>
              {[['Total', fCOP(sel.total), '#FF6B1A'], ['Estado', sel.estado, ESTADO_COLOR[sel.estado]]].map(([l, v, c]) => (
                <div key={l} style={{ background: '#0A0E1A', border: '1px solid #1E2840', borderRadius: 8, padding: 10, textAlign: 'center' }}>
                  <div style={{ fontSize: 10, color: '#8892A4', marginBottom: 3, textTransform: 'uppercase', letterSpacing: '.06em' }}>{l}</div>
                  <div style={{ fontFamily: 'monospace', fontSize: 15, fontWeight: 700, color: c }}>{v}</div>
                </div>
              ))}
            </div>

            <div style={{ marginBottom: 14 }}>
              <div style={{ fontSize: 10, color: '#8892A4', textTransform: 'uppercase', letterSpacing: '.07em', marginBottom: 8 }}>Responsable</div>
              <div style={{ fontSize: 13 }}>{sel.responsable || '—'}</div>
            </div>

            <div style={{ marginBottom: 14 }}>
              <div style={{ fontSize: 10, color: '#8892A4', textTransform: 'uppercase', letterSpacing: '.07em', marginBottom: 8 }}>Cambiar estado</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                {ESTADOS.map(e => (
                  <button key={e} onClick={() => cambiarEstado.mutate({ num: sel.numero_of, estado: e })}
                    style={{ padding: '9px 14px', borderRadius: 7, border: `1px solid ${sel.estado === e ? ESTADO_COLOR[e] : '#1E2840'}`, background: sel.estado === e ? ESTADO_COLOR[e] + '22' : 'transparent', color: sel.estado === e ? ESTADO_COLOR[e] : '#8892A4', cursor: 'pointer', fontSize: 13, fontWeight: sel.estado === e ? 600 : 400, textAlign: 'left', display: 'flex', alignItems: 'center', gap: 8 }}>
                    {sel.estado === e ? '●' : '○'} {e}
                  </button>
                ))}
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
