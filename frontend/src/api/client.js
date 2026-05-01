import axios from 'axios'

const API_BASE = 'http://localhost:8000'

const client = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
})

export const uploadSheet = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await client.post('/upload-sheet', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  
  return response.data
}

export const startSession = async (config) => {
  const response = await client.post('/session/start', config)
  return response.data
}

export const endSession = async (sessionId) => {
  const response = await client.post(`/session/${sessionId}/end`)
  return response.data
}

export const getSessionStats = async (sessionId) => {
  const response = await client.get(`/stats/${sessionId}`)
  return response.data
}

export const getSheet = async (sheetId) => {
  const response = await client.get(`/sheet/${sheetId}`)
  return response.data
}

export const createWebSocket = (sessionId) => {
  const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const wsUrl = `${wsProtocol}//${window.location.host}/ws/practice/${sessionId}`
  return new WebSocket(wsUrl)
}
