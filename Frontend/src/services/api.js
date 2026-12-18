import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',
  timeout: 30_000,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('dme_access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401) {
      const refreshToken = localStorage.getItem('dme_refresh_token')
      if (refreshToken && !originalRequest._retry) {
        originalRequest._retry = true
        try {
          const refreshResponse = await axios.post(
            `${import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'}/api/v1/auth/refresh?refresh_token=${encodeURIComponent(refreshToken)}`,
          )
          localStorage.setItem('dme_access_token', refreshResponse.data.access_token)
          localStorage.setItem('dme_refresh_token', refreshResponse.data.refresh_token)
          originalRequest.headers.Authorization = `Bearer ${refreshResponse.data.access_token}`
          return api(originalRequest)
        } catch {
          localStorage.removeItem('dme_access_token')
          localStorage.removeItem('dme_refresh_token')
          localStorage.removeItem('dme_user')
        }
      } else {
        localStorage.removeItem('dme_access_token')
        localStorage.removeItem('dme_refresh_token')
        localStorage.removeItem('dme_user')
      }
      if (!window.location.pathname.startsWith('/login')) {
        window.dispatchEvent(new CustomEvent('dme:session-expired'))
      }
    }
    return Promise.reject(error)
  },
)

export default api

