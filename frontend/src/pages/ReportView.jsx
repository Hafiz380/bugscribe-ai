import React, { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import { getReport, exportPDF } from '../api/client'
import CVSSWidget from '../components/CVSSWidget.jsx'
import ReportEditor from '../components/ReportEditor.jsx'
import SeverityBadge from '../components/SeverityBadge.jsx'
import { saveAs } from 'file-saver'

export default function ReportView(){
  const { id } = useParams()
  const [report, setReport] = useState(null)
  const [tab, setTab] = useState('h1')
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  async function load(){
    try {
      const r = await getReport(id)
      setReport(r)
    } catch (e){
      toast.error('Failed to load report')
      navigate('/history')
    } finally {
      setLoading(false)
    }
  }
  useEffect(()=>{ load() },[id])

  async function onDownload(){
    try {
      const blob = await exportPDF(id)
      saveAs(new Blob([blob], { type: 'application/pdf' }), `report_${id}.pdf`)
      toast.success('PDF downloaded')
    } catch {
      toast.error('PDF download failed')
    }
  }

  function onCopy(text){
    navigator.clipboard.writeText(text).then(()=>toast.success('Copied to clipboard')).catch(()=>toast.error('Copy failed'))
  }

  if (loading) return <div className="text-muted">Loading…</div>
  if (!report) return null

  const tabs = [
    { k:'h1', label:'HackerOne Format', value: report.generated_report_h1 },
    { k:'bc', label:'Bugcrowd Format', value: report.generated_report_bc },
    { k:'gen', label:'Generic Format', value: report.generated_report_h1 }
  ]

  return (
    <div className="space-y-6">
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
          <div>
            <div className="font-heading text-2xl">{report.title}</div>
            <div className="text-sm text-muted">{report.target_domain}</div>
          </div>
          <div className="flex items-center gap-3">
            <SeverityBadge level={report.severity} />
            <div className="text-accent font-code">CVSS {report.cvss_score?.toFixed?.(1)} ({report.cvss_vector})</div>
          </div>
        </div>
        <div className="mt-3 flex flex-wrap gap-2">
          <button onClick={()=>onCopy(report.generated_report_h1)} className="btn px-3 py-2">Copy H1 Report</button>
          <button onClick={()=>onCopy(report.generated_report_bc)} className="btn px-3 py-2">Copy BC Report</button>
          <button onClick={onDownload} className="btn btn-gradient px-3 py-2">Download PDF</button>
          <button onClick={()=>navigate('/generate')} className="btn px-3 py-2">New Report</button>
        </div>
      </div>

      <div className="card p-4">
        <div className="flex gap-2 mb-3">
          {tabs.map(t => (
            <button key={t.k} onClick={()=>setTab(t.k)} className={`px-3 py-2 rounded-lg border ${tab===t.k ? 'border-accent text-accent' : 'border-border text-muted'}`}>{t.label}</button>
          ))}
        </div>
        <ReportEditor value={tabs.find(x=>x.k===tab)?.value} />
        <div className="text-right text-xs text-muted mt-1">Characters: {tabs.find(x=>x.k===tab)?.value?.length || 0}</div>
      </div>

      <CVSSWidget cvss={{ score: report.cvss_score, vector: report.cvss_vector, severity: report.severity }} />

      <div className="grid md:grid-cols-2 gap-4">
        <div className="card p-4">
          <div className="font-heading mb-2">Steps to Reproduce</div>
          <pre className="text-sm whitespace-pre-wrap text-text/90">{report.description || ''}</pre>
        </div>
        <div className="card p-4">
          <div className="font-heading mb-2">Impact</div>
          <pre className="text-sm whitespace-pre-wrap text-text/90">{report.description || ''}</pre>
        </div>
      </div>
    </div>
  )
}
