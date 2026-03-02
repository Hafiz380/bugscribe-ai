import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useAuth } from '../context/AuthContext.jsx'

export default function Register(){
  const { register } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  async function onSubmit(e){
    e.preventDefault()
    setLoading(true)
    try {
      await register(email, password)
      toast.success('Account created')
      navigate('/dashboard', { replace: true })
    } catch (e) {
      toast.error(e?.response?.data?.detail || 'Registration failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen grid place-items-center px-4">
      <div className="card w-full max-w-md p-8 fade-in">
        <div className="text-center mb-6">
          <div className="font-heading text-2xl text-accent typing-cursor">Create an account</div>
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
          <button className="btn w-full" disabled={loading}>
            {loading ? 'Creating…' : 'Register'}
          </button>
        </form>
        <div className="text-center text-sm mt-4 text-muted">
          Already have an account? <Link to="/login" className="text-accent hover:underline">Login</Link>
        </div>
      </div>
    </div>
  )
}
