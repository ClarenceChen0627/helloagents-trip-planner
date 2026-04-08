import axios from 'axios'
import type {
  BasicResponse,
  TripFormData,
  TripPlan,
  TripPlanListResponse,
  TripPlanResponse,
} from '@/types'

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const DEVICE_ID_KEY = 'tripPlannerDeviceId'

function createFallbackDeviceId(): string {
  return `device-${Date.now()}-${Math.random().toString(16).slice(2)}`
}

export function getDeviceId(): string {
  const existingId = localStorage.getItem(DEVICE_ID_KEY)
  if (existingId) {
    return existingId
  }

  const nextId =
    typeof crypto !== 'undefined' && 'randomUUID' in crypto
      ? crypto.randomUUID()
      : createFallbackDeviceId()

  localStorage.setItem(DEVICE_ID_KEY, nextId)
  return nextId
}

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000,
  headers: {
    'Content-Type': 'application/json',
  },
})

apiClient.interceptors.request.use(
  (config) => {
    config.headers = config.headers ?? {}
    config.headers['X-Device-Id'] = getDeviceId()
    console.log('Sending request', config.method?.toUpperCase(), config.url)
    return config
  },
  (error) => {
    console.error('Request error:', error)
    return Promise.reject(error)
  }
)

apiClient.interceptors.response.use(
  (response) => {
    console.log('Received response', response.status, response.config.url)
    return response
  },
  (error) => {
    console.error('Response error:', error.response?.status, error.message)
    return Promise.reject(error)
  }
)

function extractError(error: any, fallback: string): Error {
  return new Error(error.response?.data?.detail || error.message || fallback)
}

export async function generateTripPlan(formData: TripFormData): Promise<TripPlanResponse> {
  try {
    const response = await apiClient.post<TripPlanResponse>('/api/trip/plan', formData)
    return response.data
  } catch (error: any) {
    throw extractError(error, 'Failed to generate trip plan')
  }
}

export async function listTripPlans(): Promise<TripPlanListResponse> {
  try {
    const response = await apiClient.get<TripPlanListResponse>('/api/trip/plans')
    return response.data
  } catch (error: any) {
    throw extractError(error, 'Failed to fetch trip plans')
  }
}

export async function getTripPlan(planId: string): Promise<TripPlanResponse> {
  try {
    const response = await apiClient.get<TripPlanResponse>(`/api/trip/plans/${planId}`)
    return response.data
  } catch (error: any) {
    throw extractError(error, 'Failed to fetch trip plan')
  }
}

export async function updateTripPlan(planId: string, plan: TripPlan): Promise<TripPlanResponse> {
  try {
    const response = await apiClient.put<TripPlanResponse>(`/api/trip/plans/${planId}`, plan)
    return response.data
  } catch (error: any) {
    throw extractError(error, 'Failed to update trip plan')
  }
}

export async function deleteTripPlan(planId: string): Promise<BasicResponse> {
  try {
    const response = await apiClient.delete<BasicResponse>(`/api/trip/plans/${planId}`)
    return response.data
  } catch (error: any) {
    throw extractError(error, 'Failed to delete trip plan')
  }
}

export async function healthCheck(): Promise<any> {
  try {
    const response = await apiClient.get('/health')
    return response.data
  } catch (error: any) {
    throw extractError(error, 'Health check failed')
  }
}

export default apiClient
