import React, { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useAuth } from '../context/AuthContext.jsx'

export default function Login(){
  const { login } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const from = location.state?.from?.pathname || '/dashboard'

  async function onSubmit(e){
    e.preventDefault()
    setLoading(true)
    try {
      await login(email, password)
      toast.success('Logged in')
      navigate(from, { replace: true })
    } catch (e) {
      toast.error(e?.response?.data?.detail || 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen grid place-items-center px-4">
      <div className="card w-full max-w-md p-8 fade-in">
        <div className="text-center mb-6">
          <div className="font-heading text-2xl text-accent typing-cursor">BugScribe AI</div>
          <div className="text-muted text-sm">Sign in to continue</div>
        </div>
        <form onSubmit={onSubmit} className="space-y-4">
          <div>
            <label className="block text-sm mb-1 text-muted">Email</label>
            <input className="input w-full" type="email" value={email} onChange={e=>setEmail(e.target.value)} required />
          </div>
          <div>
            <label className="block text-sm mb-1 text-muted">Password</label>
            <input className="input w-full" type="password" value={password} onChange={e=>setPassword(e.target.value)} required />
          </div>
          <button className="btn w-full hover:shadow-[0_0_20px_rgba(0,229,255,0.2)]" disabled={loading}>
            {loading ? 'Signing in…' : 'Login'}
          </button>
        </form>
        <div className="text-center text-sm mt-4 text-muted">
          Don't have an account? <Link to="/register" className="text-accent hover:underline">Register</Link>
        </div>
      </div>
    </div>
  )
}
