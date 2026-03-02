import React, { createContext, useContext, useEffect, useState } from 'react'
import { getMe, login as apiLogin, register as apiRegister } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }){
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(localStorage.getItem('token') || null)
  const [loading, setLoading] = useState(true)

  async function hydrate(){
    try {
      if (!token) {
        setLoading(false)
        return
      }
      const me = await getMe()
      setUser(me)
    } catch {
      localStorage.removeItem('token')
      setToken(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { hydrate() }, [])

  async function login(email, password){
    const res = await apiLogin(email, password)
    localStorage.setItem('token', res.access_token)
    setToken(res.access_token)
    await hydrate()
  }

  async function register(email, password){
    const res = await apiRegister(email, password)
    localStorage.setItem('token', res.access_token)
    setToken(res.access_token)
    await hydrate()
  }

  function logout(){
    localStorage.removeItem('token')
    setToken(null)
    setUser(null)
  }

  const value = { user, token, login, register, logout, isAuthenticated: !!user, loading }
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(){ return useContext(AuthContext) }
