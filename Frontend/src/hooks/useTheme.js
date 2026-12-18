import { useEffect, useState } from 'react'

export function useTheme() {
  const [theme, setTheme] = useState(
    () => localStorage.getItem('dme_theme') || 'light',
  )

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    localStorage.setItem('dme_theme', theme)
  }, [theme])

  return { theme, setTheme, toggle: () => setTheme((value) => (value === 'dark' ? 'light' : 'dark')) }
}
