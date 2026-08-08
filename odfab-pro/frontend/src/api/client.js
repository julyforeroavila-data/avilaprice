// src/api/client.js
// Conecta el frontend React al backend FastAPI
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_URL,
  timeout: 30000,
})

// ── Clientes ─────────────────────────────────────
export const clientesAPI = {
  listar:   (q = '') => api.get(`/api/clientes/?q=${q}`),
  obtener:  (cod)    => api.get(`/api/clientes/${cod}`),
  crear:    (data)   => api.post('/api/clientes/', data),
  editar:   (cod, d) => api.put(`/api/clientes/${cod}`, d),
  eliminar: (cod)    => api.delete(`/api/clientes/${cod}`),
  historial:(cod)    => api.get(`/api/clientes/${cod}/historial`),
}

// ── Archivos / Planos ────────────────────────────
export const archivosAPI = {
  analizar: (file) => {
    const fd = new FormData()
    fd.append('archivo', file)
    return api.post('/api/archivos/analizar', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000, // 60s para análisis IA
    })
  }
}

// ── Cotizaciones ─────────────────────────────────
export const cotizacionesAPI = {
  calcular: (data)   => api.post('/api/cotizaciones/calcular', data),
  crear:    (data)   => api.post('/api/cotizaciones/', data),
  listar:   ()       => api.get('/api/cotizaciones/'),
  obtener:  (id)     => api.get(`/api/cotizaciones/${id}`),
  aprobar:  (id)     => api.patch(`/api/cotizaciones/${id}/aprobar`),
}

// ── Órdenes de Fabricación ───────────────────────
export const ordenesAPI = {
  listar:        (estado = '') => api.get(`/api/ordenes/?estado=${estado}`),
  obtener:       (num)         => api.get(`/api/ordenes/${num}`),
  crear:         (cotId)       => api.post(`/api/ordenes/?cotizacion_id=${cotId}`),
  cambiarEstado: (num, estado) => api.patch(`/api/ordenes/${num}/estado?estado=${estado}`),
}
