import React, { useMemo, useState } from 'react'
import toast from 'react-hot-toast'
import { generateReport } from '../api/client'
import CVSSWidget from '../components/CVSSWidget.jsx'

export default function Generate(){
  const [target, setTarget] = useState('')
  const [platform, setPlatform] = useState('hackerone')
  const [raw, setRaw] = useState('')
  const [notes, setNotes] = useState('')
  const [loading, setLoading] = useState(false)
  const [analysisStep, setAnalysisStep] = useState(0)
  const [result, setResult] = useState(null)

  const tips = useMemo(()=>[
    'Include full HTTP requests and responses when possible',
    'Redact secrets but keep structure intact',
    'Describe real business impact',
    'Add precise endpoints and parameters'
  ],[])

  async function onGenerate(){
    setLoading(true)
    setAnalysisStep(1)
    try {
      await new Promise(r=>setTimeout(r, 500))
      setAnalysisStep(2)
      await new Promise(r=>setTimeout(r, 500))
      setAnalysisStep(3)
      const data = await generateReport({
        raw_input: raw,
        target_domain: target,
        platform: platform === 'hackerone' ? 'hackerone' : platform === 'bugcrowd' ? 'bugcrowd' : 'generic',
        user_notes: notes
      })
      setAnalysisStep(4)
      setResult(data)
      toast.success('Report generated')
    } catch (e){
      toast.error(e?.response?.data?.detail || 'Generation failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="grid md:grid-cols-2 gap-6">
      <div className="space-y-4">
        <div className="card p-4">
          <div className="font-heading mb-2">Target Domain</div>
          <input className="input w-full" placeholder="example.com" value={target} onChange={e=>setTarget(e.target.value)} />
        </div>
        <div className="card p-4">
          <div className="font-heading mb-2">Platform</div>
          <div className="flex gap-2">
            {['hackerone','bugcrowd','generic'].map(p => (
              <button key={p} onClick={()=>setPlatform(p)} className={`px-4 py-2 rounded-lg border ${platform===p ? 'border-accent text-accent' : 'border-border text-muted'}`}>{p.toUpperCase()}</button>
            ))}
          </div>
        </div>
        <div className="card p-4">
          <div className="font-heading mb-2">Raw Input</div>
          <textarea className="input w-full" rows="15" placeholder={`Paste your HTTP request, vulnerability description, or raw findings here...

Example:
GET /api/users/123 HTTP/1.1
Host: example.com
Authorization: Bearer eyJ...

Response shows data of other users.`} value={raw} onChange={e=>setRaw(e.target.value)} />
        </div>
        <div className="card p-4">
          <div className="font-heading mb-2">Additional Notes</div>
          <textarea className="input w-full" rows="5" value={notes} onChange={e=>setNotes(e.target.value)} />
        </div>
        <button onClick={onGenerate} disabled={loading || !raw || !target} className="btn btn-gradient w-full py-3">
          {loading ? 'Generating…' : 'Generate Report 🚀'}
        </button>
      </div>
      <div className="space-y-4">
        {!result && (
          <div className="card p-6">
            <div className="font-heading text-lg mb-2">Pro Tips for Better Reports</div>
            <ul className="list-disc pl-5 text-muted space-y-1">
              {tips.map(t => <li key={t}>{t}</li>)}
            </ul>
            <div className="mt-4 text-sm text-muted">
              Supported types: SQL Injection, XSS, SSRF, IDOR, RCE, CSRF, XXE, Open Redirect, Auth Bypass, Path Traversal, LFI, RFI, Business Logic, Information Disclosure, Broken Access Control
            </div>
          </div>
        )}

        {loading && (
          <div className="card p-6 space-y-3">
            <div className="text-muted">Analyzing vulnerability… {analysisStep>=1 && <span className="text-success">OK</span>}</div>
            <div className="text-muted">Calculating CVSS… {analysisStep>=2 && <span className="text-success">OK</span>}</div>
            <div className="text-muted">Generating report… {analysisStep>=3 && <span className="text-success">OK</span>}</div>
          </div>
        )}

        {result && (
          <div className="space-y-4">
            <div className="card p-4">
              <div className="font-heading text-xl">{result.title || result.ai_output?.title}</div>
              <div className="text-muted">Type: {result?.classification?.type}</div>
            </div>
            <CVSSWidget cvss={result.cvss || {}} />
            <div className="grid sm:grid-cols-3 gap-3">
              <div className="card p-3"><div className="text-muted text-sm">Severity</div><div>{result?.cvss?.severity}</div></div>
              <div className="card p-3"><div className="text-muted text-sm">Estimated bounty</div><div>{result?.cvss?.estimated_bounty}</div></div>
              <div className="card p-3"><div className="text-muted text-sm">Platform</div><div>{platform.toUpperCase()}</div></div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
