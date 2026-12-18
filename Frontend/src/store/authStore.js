import { create } from 'zustand'

export const useAuthStore = create((set) => ({
  user: JSON.parse(localStorage.getItem('dme_user') || 'null'),
  token: localStorage.getItem('dme_access_token'),
  isAuthenticated: Boolean(localStorage.getItem('dme_access_token')),
  setSession: (token, refreshToken, user) => {
    localStorage.setItem('dme_access_token', token)
    localStorage.setItem('dme_refresh_token', refreshToken)
    localStorage.setItem('dme_user', JSON.stringify(user || null))
    set({ token, user: user || null, isAuthenticated: true })
  },
  setUser: (user) => {
    localStorage.setItem('dme_user', JSON.stringify(user))
    set({ user })
  },
  logout: () => {
    localStorage.removeItem('dme_access_token')
    localStorage.removeItem('dme_refresh_token')
    localStorage.removeItem('dme_user')
    set({ token: null, user: null, isAuthenticated: false })
  },
}))
