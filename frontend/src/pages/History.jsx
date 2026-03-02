import React, { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { deleteReport, getReports } from '../api/client'
import SeverityBadge from '../components/SeverityBadge.jsx'

export default function History(){
  const [reports, setReports] = useState([])
  const [query, setQuery] = useState('')
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const pageSize = 10
  const navigate = useNavigate()

  async function load(){
    try {
      const data = await getReports()
      setReports(data.sort((a,b)=> new Date(b.created_at)-new Date(a.created_at)))
    } catch {
      toast.error('Failed to load history')
    } finally {
      setLoading(false)
    }
  }
  useEffect(()=>{ load() },[])

  const filtered = useMemo(()=> reports.filter(r => 
      r.title.toLowerCase().includes(query.toLowerCase()) ||
      r.severity.toLowerCase().includes(query.toLowerCase()) ||
      r.created_at.toLowerCase().includes(query.toLowerCase())
    ), [reports, query])

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize))
  const pageData = filtered.slice((page-1)*pageSize, page*pageSize)

  async function onDelete(id){
    if(!confirm('Delete this report?')) return
    try {
      await deleteReport(id)
      setReports(prev => prev.filter(r => r.id !== id))
      toast.success('Deleted')
    } catch {
      toast.error('Delete failed')
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="font-heading text-xl">History</div>
        <input className="input w-64" placeholder="Search…" value={query} onChange={e=>{ setQuery(e.target.value); setPage(1) }} />
      </div>
      <div className="card p-4 overflow-x-auto">
        {loading ? <div className="text-muted">Loading…</div> : (
          <table className="w-full text-sm">
            <thead className="text-muted">
              <tr className="text-left">
                <th className="py-2">#</th>
                <th className="py-2">Title</th>
                <th className="py-2">Severity</th>
                <th className="py-2">Target</th>
                <th className="py-2">Date</th>
                <th className="py-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {pageData.map((r, idx) => (
                <tr key={r.id} className="border-t border-border">
                  <td className="py-2">{(page-1)*pageSize+idx+1}</td>
                  <td className="py-2"><Link to={`/reports/${r.id}`} className="text-accent">{r.title}</Link></td>
                  <td className="py-2"><SeverityBadge level={r.severity} /></td>
                  <td className="py-2">{r.target_domain || '-'}</td>
                  <td className="py-2">{new Date(r.created_at).toLocaleString()}</td>
                  <td className="py-2 space-x-2">
                    <Link to={`/reports/${r.id}`} className="text-accent">View</Link>
                    <button onClick={()=>onDelete(r.id)} className="text-danger">Delete</button>
                  </td>
                </tr>
              ))}
              {filtered.length === 0 && !loading && (
                <tr><td className="py-4 text-muted" colSpan="6">No results</td></tr>
              )}
            </tbody>
          </table>
        )}
      </div>
      <div className="flex items-center justify-between">
        <div className="text-sm text-muted">Page {page} of {totalPages}</div>
        <div className="flex gap-2">
          <button disabled={page<=1} onClick={()=>setPage(p=>Math.max(1,p-1))} className="btn px-3 py-2 disabled:opacity-50">Prev</button>
          <button disabled={page>=totalPages} onClick={()=>setPage(p=>Math.min(totalPages,p+1))} className="btn px-3 py-2 disabled:opacity-50">Next</button>
        </div>
      </div>
    </div>
  )
}
