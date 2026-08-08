// ── Clientes.jsx ─────────────────────────────────
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { clientesAPI } from '../api/client'

const S = {
  input:  { background: '#0F1420', border: '1px solid #1E2840', borderRadius: 7, padding: '8px 10px', color: '#E8E8E8', fontSize: 12, outline: 'none', width: '100%' },
  select: { background: '#0F1420', border: '1px solid #1E2840', borderRadius: 7, padding: '8px 10px', color: '#E8E8E8', fontSize: 12, outline: 'none', width: '100%' },
  label:  { fontSize: 10, color: '#8892A4', textTransform: 'uppercase', letterSpacing: '.07em', marginBottom: 4, display: 'block' },
}

const AVATAR_COLORS = ['#FF6B1A','#00D4FF','#A78BFA','#00FF88','#FFD700']
const getColor = n => AVATAR_COLORS[(n?.charCodeAt(0) || 0) % AVATAR_COLORS.length]
const getIni   = n => (n || '').split(' ').slice(0, 2).map(w => w[0] || '').join('').toUpperCase()

const EMPTY_FORM = { codigo: '', nombre: '', atencion: '', telefono: '', direccion: '', ciudad: 'BOGOTÁ', material: '', calibre: '', notas: '' }

export function Clientes() {
  const qc = useQueryClient()
  const [q, setQ] = useState('')
  const [sel, setSel] = useState(null)
  const [modal, setModal] = useState(false)
  const [form, setForm] = useState(EMPTY_FORM)

  const { data: clientes = [], isLoading } = useQuery({
    queryKey: ['clientes', q],
    queryFn: () => clientesAPI.listar(q).then(r => r.data),
  })

  const crear = useMutation({
    mutationFn: d => clientesAPI.crear(d),
    onSuccess: () => { qc.invalidateQueries(['clientes']); setModal(false); toast.success('Cliente guardado ✓') },
    onError: e => toast.error(e.response?.data?.detail || 'Error guardando'),
  })

  const setF = (k, v) => setForm(f => ({ ...f, [k]: v }))

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', height: 'calc(100vh - 88px)' }}>

      {/* Lista */}
      <div style={{ overflowY: 'auto', padding: 20 }}>
        <div style={{ display: 'flex', gap: 8, marginBottom: 14 }}>
          <input value={q} onChange={e => setQ(e.target.value)} placeholder="Buscar cliente, código, contacto..."
            style={{ flex: 1, background: '#111827', border: '1px solid #1E2840', borderRadius: 7, padding: '8px 12px', color: '#E8E8E8', fontSize: 13, outline: 'none' }} />
          <button onClick={() => { setForm(EMPTY_FORM); setModal(true) }}
            style={{ padding: '8px 16px', background: 'linear-gradient(135deg,#FF6B1A,#FF9A3C)', border: 'none', borderRadius: 7, color: '#fff', fontWeight: 600, fontSize: 12, cursor: 'pointer', whiteSpace: 'nowrap' }}>
            + Nuevo cliente
          </button>
        </div>

        {isLoading && <div style={{ textAlign: 'center', padding: 32, color: '#8892A4' }}>Cargando 266 clientes...</div>}

        {clientes.map(c => {
          const color = getColor(c.nombre)
          return (
            <div key={c.id} onClick={() => setSel(c)}
              style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', background: sel?.id === c.id ? '#FF6B1A0D' : '#111827', border: `1px solid ${sel?.id === c.id ? '#FF6B1A44' : '#1E2840'}`, borderRadius: 9, marginBottom: 6, cursor: 'pointer' }}>
              <div style={{ width: 34, height: 34, borderRadius: 8, background: color + '22', color, border: `1px solid ${color}44`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 12, flexShrink: 0 }}>
                {getIni(c.nombre)}
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ fontSize: 13, fontWeight: 500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', display: 'flex', alignItems: 'center', gap: 6 }}>
                  {c.nombre}
                  {c.es_nuevo && <span style={{ fontSize: 9, padding: '1px 6px', borderRadius: 4, background: '#A78BFA22', color: '#A78BFA', border: '1px solid #A78BFA33' }}>NUEVO</span>}
                </div>
                <div style={{ fontSize: 11, color: '#8892A4', marginTop: 2 }}>
                  {c.codigo} · {c.ciudad || '—'} {c.atencion ? `· ${c.atencion}` : ''}
                </div>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 3 }}>
                {c.material && <span style={{ fontSize: 10, padding: '2px 7px', borderRadius: 4, background: '#FF6B1A22', color: '#FF6B1A', border: '1px solid #FF6B1A33' }}>{c.material}</span>}
              </div>
            </div>
          )
        })}
      </div>

      {/* Detalle */}
      <div style={{ borderLeft: '1px solid #1E2840', background: '#111827', overflowY: 'auto', padding: 20 }}>
        {!sel ? (
          <div style={{ textAlign: 'center', padding: 48, color: '#8892A4' }}>
            <div style={{ fontSize: 36, marginBottom: 10 }}>👈</div>
            <div>Selecciona un cliente</div>
          </div>
        ) : (
          <>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 16 }}>
              <div style={{ width: 42, height: 42, borderRadius: 10, background: getColor(sel.nombre) + '22', color: getColor(sel.nombre), border: `1px solid ${getColor(sel.nombre)}44`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 15 }}>{getIni(sel.nombre)}</div>
              <div>
                <div style={{ fontWeight: 700, fontSize: 14 }}>{sel.nombre}</div>
                <div style={{ fontFamily: 'monospace', fontSize: 11, color: '#8892A4' }}>Código: {sel.codigo}</div>
              </div>
            </div>
            {[['👤 Contacto', sel.atencion], ['📞 Teléfono', sel.telefono], ['📍 Dirección', sel.direccion], ['🏙 Ciudad', sel.ciudad], ['🔩 Material', sel.material], ['📐 Calibre', sel.calibre]].filter(([, v]) => v).map(([l, v]) => (
              <div key={l} style={{ fontSize: 12, marginBottom: 8, padding: '6px 0', borderBottom: '1px solid #1E2840' }}>
                <span style={{ color: '#8892A4' }}>{l}: </span><span>{v}</span>
              </div>
            ))}
            {sel.notas && <div style={{ marginTop: 10, padding: '8px 10px', background: '#0A0E1A', borderRadius: 7, fontSize: 11, color: '#8892A4' }}>💬 {sel.notas}</div>}
            <button onClick={() => { setForm({ ...sel, codigo: String(sel.codigo) }); setModal(true) }}
              style={{ width: '100%', marginTop: 16, padding: 10, background: 'transparent', border: '1px solid #1E2840', borderRadius: 8, color: '#E8E8E8', cursor: 'pointer', fontSize: 13 }}>
              ✏️ Editar cliente
            </button>
          </>
        )}
      </div>

      {/* Modal nuevo cliente */}
      {modal && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,.7)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 50 }} onClick={() => setModal(false)}>
          <div onClick={e => e.stopPropagation()} style={{ background: '#111827', border: '1px solid #1E2840', borderRadius: 14, padding: 24, width: 480, maxHeight: '85vh', overflowY: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 18 }}>
              <div style={{ fontSize: 15, fontWeight: 700 }}>Nuevo cliente</div>
              <button onClick={() => setModal(false)} style={{ background: 'none', border: 'none', color: '#8892A4', cursor: 'pointer', fontSize: 18 }}>✕</button>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginBottom: 12 }}>
              {[['codigo', 'Código *', 'number'], ['ciudad', 'Ciudad', 'text']].map(([k, l, t]) => (
                <div key={k}><label style={S.label}>{l}</label><input type={t} style={S.input} value={form[k]} onChange={e => setF(k, e.target.value)} /></div>
              ))}
            </div>
            <div style={{ marginBottom: 10 }}><label style={S.label}>Nombre empresa *</label><input style={S.input} value={form.nombre} onChange={e => setF('nombre', e.target.value.toUpperCase())} /></div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginBottom: 10 }}>
              <div><label style={S.label}>Atención / Contacto</label><input style={S.input} value={form.atencion} onChange={e => setF('atencion', e.target.value)} /></div>
              <div><label style={S.label}>Teléfono</label><input style={S.input} value={form.telefono} onChange={e => setF('telefono', e.target.value)} /></div>
            </div>
            <div style={{ marginBottom: 10 }}><label style={S.label}>Dirección</label><input style={S.input} value={form.direccion} onChange={e => setF('direccion', e.target.value)} /></div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginBottom: 10 }}>
              <div><label style={S.label}>Material habitual</label>
                <select style={S.select} value={form.material} onChange={e => setF('material', e.target.value)}>
                  <option value="">Sin especificar</option>
                  {['CR','HR','A36','INOX 304','INOX 316','ALUMINIO 5052','GALVANIZADO'].map(m => <option key={m}>{m}</option>)}
                </select>
              </div>
              <div><label style={S.label}>Calibre</label>
                <select style={S.select} value={form.calibre} onChange={e => setF('calibre', e.target.value)}>
                  <option value="">—</option>
                  {['26','24','22','20','18','16','14','12','1/8"','3/16"','1/4"'].map(c => <option key={c}>{c}</option>)}
                </select>
              </div>
            </div>
            <div style={{ marginBottom: 16 }}><label style={S.label}>Notas internas</label><textarea style={{ ...S.input, height: 60, resize: 'vertical' }} value={form.notas} onChange={e => setF('notas', e.target.value)} /></div>
            <button onClick={() => crear.mutate({ ...form, codigo: parseInt(form.codigo) })}
              style={{ width: '100%', padding: 11, background: 'linear-gradient(135deg,#FF6B1A,#FF9A3C)', border: 'none', borderRadius: 8, color: '#fff', fontWeight: 700, fontSize: 13, cursor: 'pointer' }}>
              💾 Guardar cliente
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default Clientes
