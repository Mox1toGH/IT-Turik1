import Axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const axiosConfig = {
  baseURL: API_BASE,
  withCredentials: true,
  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
}

export const AXIOS_INSTANCE = Axios.create(axiosConfig)

// Refresh and retry requests bypass the response interceptor to avoid loops.
export const AXIOS_AUTH_INSTANCE = Axios.create(axiosConfig)

export { API_BASE }
