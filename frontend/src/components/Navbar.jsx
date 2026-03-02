import React from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

export default function Navbar(){
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  return (
    <header className="border-b border-border bg-surface/60 backdrop-blur sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <Link to="/dashboard" className="flex items-center gap-2">
          <span className="text-accent font-heading font-bold text-xl">BugScribe</span>
          <span className="text-muted">AI</span>
        </Link>
        <nav className="hidden sm:flex gap-6">
          <NavLink to="/dashboard" className={({isActive}) => isActive ? 'text-accent' : 'text-text hover:text-accent'}>Dashboard</NavLink>
          <NavLink to="/generate" className={({isActive}) => isActive ? 'text-accent' : 'text-text hover:text-accent'}>Generate</NavLink>
          <NavLink to="/history" className={({isActive}) => isActive ? 'text-accent' : 'text-text hover:text-accent'}>History</NavLink>
        </nav>
        <div className="flex items-center gap-3">
          <span className="hidden sm:block text-muted text-sm">{user?.email}</span>
          <button onClick={() => { logout(); navigate('/login') }} className="btn btn-danger px-3 py-2">Logout</button>
        </div>
      </div>
    </header>
  )
}
