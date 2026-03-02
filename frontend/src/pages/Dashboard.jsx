import React, { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { getReports, deleteReport } from '../api/client'
import SeverityBadge from '../components/SeverityBadge.jsx'

export default function Dashboard(){
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  async function load(){
    try {
      const list = await getReports()
      setReports(list)
    } catch (e) {
      toast.error(e?.response?.data?.detail || 'Failed to load reports')
    } finally {
      setLoading(false)
    }
  }

  useEffect(()=>{ load() },[])

  const stats = useMemo(() => {
    const total = reports.length
    const now = new Date()
    const thisMonth = reports.filter(r => new Date(r.created_at).getMonth() === now.getMonth() && new Date(r.created_at).getFullYear() === now.getFullYear()).length
    const critical = reports.filter(r => r.severity === 'Critical').length
    return { total, thisMonth, critical, bounty: '$' + (critical * 3000 + (total-critical) * 300) }
  }, [reports])

  async function onDelete(id){
    try {
      await deleteReport(id)
      setReports(prev => prev.filter(r => r.id !== id))
      toast.success('Report deleted')
    } catch (e){
      toast.error('Delete failed')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="font-heading text-2xl typing-cursor">Welcome back</div>
        <button onClick={()=>navigate('/generate')} className="btn btn-gradient px-4 py-2">Generate New Report 🚀</button>
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card p-4"><div className="text-muted text-sm">Total Reports</div><div className="text-2xl font-bold">{stats.total}</div></div>
        <div className="card p-4"><div className="text-muted text-sm">This Month</div><div className="text-2xl font-bold">{stats.thisMonth}</div></div>
        <div className="card p-4"><div className="text-muted text-sm">Critical Findings</div><div className="text-2xl font-bold">{stats.critical}</div></div>
        <div className="card p-4"><div className="text-muted text-sm">Estimated Bounty</div><div className="text-2xl font-bold">{stats.bounty}</div></div>
      </div>
      <div className="card p-4">
        <div className="flex items-center justify-between mb-3">
          <div className="font-heading">Recent Reports</div>
          <Link to="/history" className="text-accent text-sm">View all</Link>
        </div>
        {loading ? <div className="text-muted">Loading…</div> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-muted">
                <tr className="text-left">
                  <th className="py-2">Title</th>
                  <th className="py-2">Severity</th>
                  <th className="py-2">Date</th>
                  <th className="py-2">Actions</th>
                </tr>
              </thead>
              <tbody>
                {reports.slice(0,5).map(r => (
                  <tr key={r.id} className="border-t border-border">
                    <td className="py-2">{r.title}</td>
                    <td className="py-2"><SeverityBadge level={r.severity} /></td>
                    <td className="py-2">{new Date(r.created_at).toLocaleString()}</td>
                    <td className="py-2 space-x-2">
                      <Link to={`/reports/${r.id}`} className="text-accent">View</Link>
                      <button onClick={()=>onDelete(r.id)} className="text-danger">Delete</button>
                    </td>
                  </tr>
                ))}
                {reports.length === 0 && !loading && (
                  <tr><td className="py-4 text-muted" colSpan="4">No reports yet</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
