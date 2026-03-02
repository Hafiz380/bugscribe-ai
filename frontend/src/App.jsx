import React from 'react'
import { Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { useAuth } from './context/AuthContext.jsx'
import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Generate from './pages/Generate.jsx'
import ReportView from './pages/ReportView.jsx'
import History from './pages/History.jsx'
import Layout from './components/Layout.jsx'

function PrivateRoute(){
  const { isAuthenticated, loading } = useAuth()
  const location = useLocation()
  if (loading) return <div className="h-screen grid place-items-center text-muted">Loading...</div>
  return isAuthenticated ? <Outlet /> : <Navigate to="/login" state={{ from: location }} replace />
}

export default function App(){
  const { isAuthenticated } = useAuth()
  return (
    <Routes>
      <Route path="/" element={<Navigate to={isAuthenticated ? "/dashboard" : "/login"} replace />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route element={<PrivateRoute />}>
        <Route element={<Layout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/generate" element={<Generate />} />
          <Route path="/reports/:id" element={<ReportView />} />
          <Route path="/history" element={<History />} />
        </Route>
      </Route>
    </Routes>
  )
}
