import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  withCredentials: false
})

api.interceptors.request.use((config) => {
  try {
    const token = localStorage.getItem('token')
    if (token) config.headers.Authorization = `Bearer ${token}`
    if (import.meta.env.DEV) console.log('[API Request]', config.method?.toUpperCase(), config.url, config.data || '')
  } catch {}
  return config
}, (error) => Promise.reject(error))

api.interceptors.response.use((response) => {
  try {
    if (import.meta.env.DEV) console.log('[API Response]', response.config.url, response.status)
  } catch {}
  return response
}, (error) => {
  if (error?.response?.status === 401) {
    localStorage.removeItem('token')
    if (window.location.pathname !== '/login') window.location.href = '/login'
  }
  return Promise.reject(error)
})

export async function generateReport(data){ const res = await api.post('/reports/generate', data); return res.data }
export async function getReports(){ const res = await api.get('/reports/'); return res.data }
export async function getReport(id){ const res = await api.get(`/reports/${id}`); return res.data }
export async function exportPDF(id){ const res = await api.post(`/reports/${id}/export/pdf`, {}, { responseType: 'blob' }); return res.data }
export async function deleteReport(id){ const res = await api.delete(`/reports/${id}`); return res.data }
export async function login(email, password){ const res = await api.post('/auth/login', { email, password }); return res.data }
export async function register(email, password){ const res = await api.post('/auth/register', { email, password }); return res.data }
export async function getMe(){ const res = await api.get('/auth/me'); return res.data }

export default api
