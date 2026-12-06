import { createContext, useContext, useState } from 'react'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [session, setSession] = useState(() => {
    try { return JSON.parse(localStorage.getItem('session')) } catch { return null }
  })
  const save = (s) => {
    setSession(s)
    if (s) localStorage.setItem('session', JSON.stringify(s))
    else localStorage.removeItem('session')
  }
  return (
    <AuthContext.Provider value={{ user: session?.user, token: session?.access_token, login: save, logout: () => save(null) }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
