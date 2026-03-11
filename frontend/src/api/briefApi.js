import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const generateBrief = (payload) => api.post('/brief/generate', payload)
export const previewBrief  = (payload) => api.post('/brief/preview', payload)
export const fetchHistory  = (limit = 20) => api.get(`/brief/history?limit=${limit}`)
export const fetchBrief    = (id) => api.get(`/brief/history/${id}`)

export const getSettings    = () => api.get('/settings/')
export const updateSchedule = (payload) => api.put('/settings/schedule', payload)
