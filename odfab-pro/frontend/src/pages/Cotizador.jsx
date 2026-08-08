import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import toast from 'react-hot-toast'
import { archivosAPI, cotizacionesAPI, ordenesAPI, clientesAPI } from '../api/client'

// ── Datos de precios Colombia 2025 ───────────────
const MATS = {
  'CR': { pk: 4600 }, 'HR': { pk: 3900 }, 'A36': { pk: 4200 },
  'INOX 304': { pk: 15500 }, 'INOX 316': { pk: 21500 },
  'ALUMINIO 5052': { pk: 13200 }, 'ALUMINIO 6061': { pk: 14800 },
  'GALVANIZADO': { pk: 5200 },
}
const TRM = 4100
const fCOP = v => '$' + Math.round(v).toLocaleString('es-CO')
const fUSD = v => 'USD ' + (v / TRM).toFixed(2)

const PROC_LABELS = { corte: 'Corte', laser: 'Láser', doblez: 'Doblez', sold: 'Sold.', pintura: 'Pintura' }
const LT = { normal: { label: '5–8 días', factor: 1.0 }, rapido: { label: '3–4 días', factor: 1.18 }, urgente: { label: '1–2 días', factor: 1.45 } }
const DESC = [[1,4,0],[5,9,5],[10,24,8],[25,49,12],[50,99,15],[100,9999,20]]
const getDesc = q => (DESC.find(r => q >= r[0] && q <= r[1]) || [0,0,0])[2]

// ── Estilos base ─────────────────────────────────
const S = {
  card:   { background: '#111827', border: '1px solid #1E2840', borderRadius: 12, padding: 16 },
  label:  { fontSize: 10, color: '#8892A4', textTransform: 'uppercase', letterSpacing: '.08em', marginBottom: 6, fontWeight: 500 },
  input:  { background: '#0F1420', border: '1px solid #1E2840', borderRadius: 7, padding: '8px 10px', color: '#E8E8E8', fontSize: 13, outline: 'none', width: '100%' },
  select: { background: '#0F1420', border: '1px solid #1E2840', borderRadius: 7, padding: '8px 10px', color: '#E8E8E8', fontSize: 12, outline: 'none', width: '100%' },
  btnO:   { background: 'linear-gradient(135deg,#FF6B1A,#FF9A3C)', border: 'none', borderRadius: 8, color: '#fff', fontWeight: 700, fontSize: 13, padding: '11px 0', cursor: 'pointer', width: '100%' },
  btnG:   { background: 'transparent', border: '1px solid #1E2840', borderRadius: 8, color: '#8892A4', fontSize: 13, padding: '10px 0', cursor: 'pointer', width: '100%' },
  row:    { display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '5px 0', borderBottom: '1px solid #141B2D', fontSize: 12 },
}

// ── Item vacío ───────────────────────────────────
const newItem = (data = {}) => ({
  id: Date.now() + Math.random(),
  cant: 1, ancho: 0, largo: 0, esp: '2', mat: 'CR',
  desc: '', corte: true, laser: false, doblez: false,
  ndob: 0, sold: false, pintura: false, perimDXF: 0,
  ...data
})

export default function Cotizador() {
  const [cliente, setCliente] = useState(null)
  const [clienteQuery, setClienteQuery] = useState('')
  const [clienteOpts, setClienteOpts] = useState([])
  const [items, setItems] = useState([])
  const [lt, setLt] = useState('normal')
  const [margen, setMargen] = useState(35)
  const [iva, setIva] = useState(false)
  const [proy, setProy] = useState('')
  const [resp, setResp] = useState('MAIRA FORERO')
  const [analyzing, setAnalyzing] = useState(false)
  const [aiResult, setAiResult] = useState(null)
  const [ofNum, setOfNum] = useState(4290)

  // ── Buscar cliente ───────────────────────────
  const buscarCliente = async (q) => {
    setClienteQuery(q)
    if (q.length < 2) { setClienteOpts([]); return }
    const r = await clientesAPI.listar(q)
    setClienteOpts(r.data.slice(0, 8))
  }

  // ── Dropzone ─────────────────────────────────
  const onDrop = useCallback(async (files) => {
    const file = files[0]
    if (!file) return
    setAnalyzing(true)
    setAiResult(null)
    try {
      const r = await archivosAPI.analizar(file)
      setAiResult(r.data)
      toast.success(`${r.data.items?.length || 0} ítem(s) detectado(s)`)
    } catch (e) {
      toast.error('Error analizando: ' + (e.response?.data?.detail || e.message))
    }
    setAnalyzing(false)
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, multiple: false,
    accept: { 'application/octet-stream': ['.dxf', '.dwg', '.step', '.stp'], 'application/pdf': ['.pdf'], 'image/*': ['.jpg', '.jpeg', '.png'] }
  })

  const aplicarIA = () => {
    if (!aiResult?.items) return
    aiResult.items.forEach(it => {
      setItems(prev => [...prev, newItem({
        cant: it.cantidad || it.cant || 1,
        ancho: it.ancho_mm || it.ancho || 0,
        largo: it.largo_mm || it.largo || 0,
        esp: String(it.espesor || it.esp || '2'),
        mat: it.material || it.mat || 'CR',
        desc: it.descripcion || it.desc || '',
        corte: it.proc_corte !== false,
        laser: !!it.proc_laser,
        doblez: !!it.proc_doblez,
        ndob: it.num_dobleces || it.ndob || 0,
        sold: !!it.proc_soldadura,
        pintura: !!it.proc_pintura,
        perimDXF: it.perimetro_m || it.perimDXF || 0,
      })])
    })
    setAiResult(null)
    toast.success('Ítems aplicados — ajusta y cotiza')
  }

  // ── Cálculo local (preview) ──────────────────
  const calcLocal = () => {
    const ltf = LT[lt].factor
    const disc = getDesc(items.reduce((s, i) => s + i.cant, 0))
    let total = 0
    items.forEach(it => {
      const mat = MATS[it.mat] || { pk: 4000 }
      const e = parseFloat(it.esp) || 2
      const peso = ((it.ancho / 10) * (it.largo / 10) * (e / 10) * 7.85) / 1000
      const costoMat = peso * mat.pk
      const perim = it.perimDXF > 0 ? it.perimDXF : (2 * (it.ancho + it.largo)) / 1000
      let proc = perim * 800 * (it.laser ? 1.6 : 1)
      if (it.doblez && it.ndob > 0) proc += it.ndob * 2400
      if (it.sold) proc += costoMat * 0.15
      if (it.pintura) proc += costoMat * 0.16
      const unit = (costoMat + proc) * ltf * (1 + margen / 100)
      total += (iva ? unit * 1.19 : unit) * it.cant
    })
    const discMonto = total * (disc / 100)
    return { total: total - discMonto, disc, discMonto }
  }

  const { total, disc, discMonto } = calcLocal()

  // ── Guardar / Aprobar ────────────────────────
  const buildPayload = () => ({
    cliente_codigo: cliente?.codigo || 0,
    solicitante: cliente?.atencion || '',
    proyecto: proy,
    responsable: resp,
    margen: parseFloat(margen),
    iva,
    items: items.map((it, i) => ({
      numero: i + 1, cantidad: it.cant, ancho_mm: it.ancho,
      largo_mm: it.largo, espesor: it.esp, material: it.mat,
      descripcion: it.desc, proc_corte: it.corte, proc_laser: it.laser,
      proc_doblez: it.doblez, num_dobleces: it.ndob,
      proc_soldadura: it.sold, proc_pintura: it.pintura,
      perimetro_m: it.perimDXF,
    }))
  })

  const guardar = async () => {
    if (!items.length) { toast.error('Sin ítems'); return }
    try {
      await cotizacionesAPI.crear(buildPayload())
      toast.success('Cotización guardada ✓')
    } catch (e) { toast.error(e.response?.data?.detail || 'Error guardando') }
  }

  const aprobar = async () => {
    if (!cliente) { toast.error('Selecciona un cliente'); return }
    if (!items.length) { toast.error('Sin ítems'); return }
    try {
      const r = await cotizacionesAPI.crear({ ...buildPayload() }, 'APROBADA')
      const of = await ordenesAPI.crear(r.data.id)
      toast.success(`OF-${of.data.numero_of} generada ✓`)
      setOfNum(of.data.numero_of + 1)
      setItems([]); setCliente(null); setClienteQuery(''); setProy('')
    } catch (e) { toast.error(e.response?.data?.detail || 'Error aprobando') }
  }

  // ── Render ───────────────────────────────────
  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 300px', height: 'calc(100vh - 52px)' }}>

      {/* LEFT */}
      <div style={{ overflowY: 'auto', padding: 20, display: 'flex', flexDirection: 'column', gap: 14 }}>

        {/* 1 — Cliente */}
        <div style={S.card}>
          <div style={S.label}>1 — Cliente</div>
          <div style={{ position: 'relative' }}>
            <input style={S.input} value={clienteQuery} onChange={e => buscarCliente(e.target.value)} placeholder="Buscar por nombre o código..." />
            {clienteOpts.length > 0 && (
              <div style={{ position: 'absolute', top: '100%', left: 0, right: 0, background: '#111827', border: '1px solid #FF6B1A44', borderRadius: 8, zIndex: 10, maxHeight: 200, overflowY: 'auto' }}>
                {clienteOpts.map(c => (
                  <div key={c.id} onClick={() => { setCliente(c); setClienteQuery(c.nombre); setClienteOpts([]) }}
                    style={{ padding: '8px 12px', cursor: 'pointer', borderBottom: '1px solid #1E2840', fontSize: 12 }}>
                    <strong>{c.nombre}</strong>
                    <span style={{ color: '#8892A4', marginLeft: 8 }}>{c.codigo} · {c.ciudad}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
          {cliente && (
            <div style={{ marginTop: 8, background: '#0F1420', border: '1px solid #FF6B1A33', borderRadius: 7, padding: '8px 12px', fontSize: 12, display: 'flex', justifyContent: 'space-between' }}>
              <div>
                <strong>{cliente.nombre}</strong>
                <span style={{ color: '#8892A4', marginLeft: 8 }}>{cliente.ciudad} · {cliente.atencion}</span>
              </div>
              <button onClick={() => { setCliente(null); setClienteQuery('') }} style={{ background: 'none', border: 'none', color: '#8892A4', cursor: 'pointer' }}>✕</button>
            </div>
          )}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginTop: 10 }}>
            <div>
              <div style={S.label}>Proyecto / referencia</div>
              <input style={S.input} value={proy} onChange={e => setProy(e.target.value)} placeholder="Ej: 170-45" />
            </div>
            <div>
              <div style={S.label}>Responsable</div>
              <select style={S.select} value={resp} onChange={e => setResp(e.target.value)}>
                {['MAIRA FORERO', 'LUCIA AVILA', 'MIGUEL AVILA', 'JOSE LUIS AVILA', 'ESTEBAN JIMENEZ'].map(r => <option key={r}>{r}</option>)}
              </select>
            </div>
          </div>
        </div>

        {/* 2 — Plano */}
        <div style={S.card}>
          <div style={S.label}>2 — Subir plano</div>
          <div {...getRootProps()} style={{ border: `2px dashed ${isDragActive ? '#FF6B1A' : '#1E2840'}`, borderRadius: 10, padding: 24, textAlign: 'center', cursor: 'pointer', background: isDragActive ? '#FF6B1A08' : '#0A0E1A', transition: 'all .15s' }}>
            <input {...getInputProps()} />
            {analyzing ? (
              <div>
                <div style={{ fontSize: 24, marginBottom: 8, animation: 'spin 1s linear infinite' }}>⚙️</div>
                <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
                <div style={{ fontSize: 13, fontWeight: 600, color: '#FF6B1A' }}>Analizando con IA...</div>
                <div style={{ fontSize: 11, color: '#8892A4', marginTop: 4 }}>DXF parser local · Claude Vision para PDF/imagen</div>
              </div>
            ) : (
              <div>
                <div style={{ fontSize: 28, marginBottom: 8 }}>📂</div>
                <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 4 }}>Arrastra tu plano aquí</div>
                <div style={{ fontSize: 11, color: '#8892A4' }}>DXF · DWG · PDF · JPG · PNG · STEP</div>
              </div>
            )}
          </div>

          {aiResult && (
            <div style={{ marginTop: 10, background: '#0A1628', border: '1px solid #00D4FF33', borderRadius: 10, padding: 12 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                <div>
                  <div style={{ fontSize: 12, fontWeight: 600, color: '#00D4FF' }}>🤖 {aiResult.items?.length} ítem(s) detectados</div>
                  <div style={{ fontSize: 10, color: '#8892A4' }}>{aiResult.fuente} · {aiResult.confianza && `Confianza: ${aiResult.confianza}`}</div>
                </div>
                <div style={{ display: 'flex', gap: 6 }}>
                  <button onClick={aplicarIA} style={{ fontSize: 11, padding: '5px 12px', background: '#FF6B1A', border: 'none', borderRadius: 6, color: '#fff', cursor: 'pointer', fontWeight: 600 }}>✅ Aplicar</button>
                  <button onClick={() => setAiResult(null)} style={{ fontSize: 11, padding: '5px 10px', background: 'transparent', border: '1px solid #1E2840', borderRadius: 6, color: '#8892A4', cursor: 'pointer' }}>✕</button>
                </div>
              </div>
              {aiResult.items?.slice(0, 3).map((it, i) => (
                <div key={i} style={{ background: '#111827', borderRadius: 6, padding: '6px 10px', marginBottom: 4, fontSize: 11, display: 'flex', justifyContent: 'space-between' }}>
                  <span><strong>Ítem {i + 1}</strong> · {it.descripcion || it.desc || '—'} · <span style={{ color: '#FF6B1A' }}>{it.material || it.mat || '?'}</span></span>
                  <span style={{ color: '#8892A4' }}>{it.cantidad || 1}× · {it.ancho_mm || it.ancho || '?'}×{it.largo_mm || it.largo || '?'}mm</span>
                </div>
              ))}
              {aiResult.observaciones && <div style={{ fontSize: 10, color: '#C4B5FD', marginTop: 6, padding: '5px 8px', background: '#1A1028', borderRadius: 5 }}>💡 {aiResult.observaciones}</div>}
            </div>
          )}
        </div>

        {/* 3 — Items */}
        <div style={S.card}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
            <div style={S.label}>3 — Piezas del pedido</div>
            <button onClick={() => setItems(prev => [...prev, newItem()])}
              style={{ fontSize: 11, padding: '5px 12px', background: 'transparent', border: '1px solid #1E2840', borderRadius: 6, color: '#E8E8E8', cursor: 'pointer' }}>
              + Agregar pieza
            </button>
          </div>

          {!items.length && (
            <div style={{ textAlign: 'center', padding: '24px', color: '#8892A4', fontSize: 12 }}>
              📋 Sube un plano o agrega piezas manualmente
            </div>
          )}

          {items.map((it, idx) => (
            <div key={it.id} style={{ background: '#0A0E1A', border: '1px solid #1E2840', borderRadius: 8, padding: 10, marginBottom: 8 }}>
              <div style={{ display: 'grid', gridTemplateColumns: '24px 52px 72px 72px 64px 1fr', gap: 6, alignItems: 'center', marginBottom: 6 }}>
                <span style={{ fontSize: 10, color: '#8892A4', textAlign: 'center' }}>{idx + 1}</span>
                <input type="number" value={it.cant} min={1} style={{ ...S.input, textAlign: 'center', padding: '5px' }} onChange={e => setItems(p => p.map(x => x.id === it.id ? { ...x, cant: +e.target.value } : x))} />
                <input type="number" value={it.ancho} placeholder="Ancho" style={{ ...S.input, padding: '5px' }} onChange={e => setItems(p => p.map(x => x.id === it.id ? { ...x, ancho: +e.target.value } : x))} />
                <input type="number" value={it.largo} placeholder="Largo" style={{ ...S.input, padding: '5px' }} onChange={e => setItems(p => p.map(x => x.id === it.id ? { ...x, largo: +e.target.value } : x))} />
                <select value={it.esp} style={{ ...S.select, padding: '5px' }} onChange={e => setItems(p => p.map(x => x.id === it.id ? { ...x, esp: e.target.value } : x))}>
                  {[0.5, 0.7, 0.9, 1, 1.2, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, '1/8"', '3/16"', '1/4"'].map(e => <option key={e}>{e}</option>)}
                </select>
                <select value={it.mat} style={{ ...S.select, padding: '5px' }} onChange={e => setItems(p => p.map(x => x.id === it.id ? { ...x, mat: e.target.value } : x))}>
                  {Object.keys(MATS).map(m => <option key={m}>{m}</option>)}
                </select>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr auto auto', gap: 8, alignItems: 'center' }}>
                <input type="text" value={it.desc} placeholder="Descripción de la pieza" style={{ ...S.input, padding: '5px 8px', fontSize: 11 }} onChange={e => setItems(p => p.map(x => x.id === it.id ? { ...x, desc: e.target.value } : x))} />
                <div style={{ display: 'flex', gap: 3 }}>
                  {Object.keys(PROC_LABELS).map(proc => (
                    <button key={proc} onClick={() => setItems(p => p.map(x => x.id === it.id ? { ...x, [proc]: !x[proc] } : x))}
                      style={{ fontSize: 10, padding: '3px 6px', borderRadius: 4, border: '1px solid', cursor: 'pointer', background: it[proc] ? '#FF6B1A22' : 'transparent', borderColor: it[proc] ? '#FF6B1A44' : '#1E2840', color: it[proc] ? '#FF6B1A' : '#8892A4' }}>
                      {PROC_LABELS[proc]}
                    </button>
                  ))}
                </div>
                <button onClick={() => setItems(p => p.filter(x => x.id !== it.id))} style={{ background: 'none', border: 'none', color: '#8892A4', cursor: 'pointer', fontSize: 14 }}>✕</button>
              </div>
              {it.doblez && (
                <div style={{ marginTop: 6, display: 'flex', alignItems: 'center', gap: 8, fontSize: 11 }}>
                  <span style={{ color: '#00D4FF' }}>Nº dobleces:</span>
                  <input type="number" value={it.ndob} min={0} max={20} style={{ ...S.input, width: 60, padding: '3px 6px' }} onChange={e => setItems(p => p.map(x => x.id === it.id ? { ...x, ndob: +e.target.value } : x))} />
                </div>
              )}
              {it.perimDXF > 0 && <div style={{ fontSize: 10, color: '#00FF88', marginTop: 4 }}>✅ Perímetro DXF: {it.perimDXF.toFixed(3)} m</div>}
            </div>
          ))}
        </div>

      </div>

      {/* RIGHT — Resumen */}
      <div style={{ borderLeft: '1px solid #1E2840', background: '#111827', display: 'flex', flexDirection: 'column' }}>
        <div style={{ padding: 16, borderBottom: '1px solid #1E2840' }}>
          <div style={{ fontSize: 11, color: '#8892A4' }}>Nueva cotización</div>
          <div style={{ fontSize: 12, color: '#FF6B1A', marginTop: 2 }}>OF-{ofNum} · {cliente?.nombre?.split(' ').slice(0, 3).join(' ') || 'sin cliente'}</div>
        </div>

        <div style={{ padding: 16, borderBottom: '1px solid #1E2840' }}>
          <div style={{ fontSize: 10, color: '#8892A4', marginBottom: 4 }}>TOTAL DEL PEDIDO</div>
          <div style={{ fontSize: 28, fontWeight: 700, color: '#FF6B1A', fontFamily: 'JetBrains Mono, monospace' }}>{fCOP(total)}</div>
          <div style={{ fontSize: 11, color: '#8892A4', marginTop: 2 }}>{fUSD(total)} · {iva ? 'IVA incl.' : 'sin IVA'}</div>
        </div>

        <div style={{ padding: 16, borderBottom: '1px solid #1E2840', display: 'flex', flexDirection: 'column', gap: 12 }}>
          <div>
            <div style={S.label}>Tiempo de entrega</div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 5 }}>
              {Object.entries(LT).map(([k, v]) => (
                <div key={k} onClick={() => setLt(k)} style={{ padding: '7px 4px', borderRadius: 7, border: `1px solid ${lt === k ? '#FF6B1A' : '#1E2840'}`, background: lt === k ? '#FF6B1A11' : 'transparent', cursor: 'pointer', textAlign: 'center' }}>
                  <div style={{ fontSize: 11, fontWeight: 600, color: lt === k ? '#FF6B1A' : '#E8E8E8' }}>{v.label}</div>
                  {v.factor > 1 && <div style={{ fontSize: 10, color: '#FF5555' }}>+{Math.round((v.factor - 1) * 100)}%</div>}
                </div>
              ))}
            </div>
          </div>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', ...S.label }}>
              <span>Margen de utilidad</span><span style={{ color: '#FF6B1A' }}>{margen}%</span>
            </div>
            <input type="range" min={10} max={100} value={margen} onChange={e => setMargen(+e.target.value)} style={{ width: '100%', accentColor: '#FF6B1A' }} />
          </div>
          <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12, color: '#A8B8D0', cursor: 'pointer' }}>
            <input type="checkbox" checked={iva} onChange={e => setIva(e.target.checked)} style={{ accentColor: '#FF6B1A' }} />
            Incluir IVA 19%
          </label>
        </div>

        <div style={{ padding: 16, flex: 1, overflowY: 'auto' }}>
          <div style={S.label}>Desglose</div>
          {items.length === 0 && <div style={{ color: '#8892A4', fontSize: 12, textAlign: 'center', marginTop: 24 }}>Sin ítems aún</div>}
          {items.map((it, i) => (
            <div key={it.id} style={S.row}>
              <span style={{ color: '#8892A4' }}>Ítem {i + 1} · {it.mat} · ×{it.cant}</span>
              <span style={{ fontFamily: 'monospace', color: '#A8B8D0', fontSize: 11 }}>—</span>
            </div>
          ))}
          {disc > 0 && (
            <div style={{ ...S.row, color: '#00FF88' }}>
              <span>Dto. volumen −{disc}%</span>
              <span style={{ fontFamily: 'monospace' }}>−{fCOP(discMonto)}</span>
            </div>
          )}
          <div style={{ ...S.row, borderBottom: 'none', marginTop: 8, paddingTop: 8, borderTop: '1px solid #1E2840' }}>
            <span style={{ fontWeight: 600 }}>Total</span>
            <span style={{ fontFamily: 'monospace', color: '#FF6B1A', fontWeight: 700 }}>{fCOP(total)}</span>
          </div>
        </div>

        <div style={{ padding: 16, borderTop: '1px solid #1E2840', display: 'flex', flexDirection: 'column', gap: 8 }}>
          <button style={S.btnO} onClick={aprobar}>✅ Aprobar — generar OF</button>
          <button style={S.btnG} onClick={guardar}>💾 Guardar cotización</button>
        </div>
      </div>
    </div>
  )
}
