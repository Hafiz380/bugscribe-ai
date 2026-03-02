import React from 'react'

function colorForSeverity(sev){
  if (sev === 'Critical') return '#ff4757'
  if (sev === 'High') return '#ff9147'
  if (sev === 'Medium') return '#ffc947'
  return '#a8ff3e'
}

export default function CVSSWidget({ cvss }){
  const score = cvss?.score ?? 0
  const sev = cvss?.severity ?? 'Low'
  const vector = cvss?.vector ?? ''
  const est = cvss?.estimated_bounty ?? ''
  const circumference = 2 * Math.PI * 60
  const progress = Math.min(10, Math.max(0, score)) / 10
  const dash = circumference * progress
  const color = colorForSeverity(sev)
  const metrics = cvss?.metrics || {}
  return (
    <div className="card p-6">
      <div className="flex flex-col sm:flex-row items-center gap-6">
        <svg width="160" height="160" viewBox="0 0 160 160">
          <circle cx="80" cy="80" r="60" stroke="#162030" strokeWidth="16" fill="none" />
          <circle cx="80" cy="80" r="60" stroke={color} strokeWidth="16" fill="none"
                  strokeDasharray={`${dash} ${circumference}`} strokeLinecap="round"
                  transform="rotate(-90 80 80)" />
          <text x="80" y="80" textAnchor="middle" dominantBaseline="central"
                fontFamily="JetBrains Mono, monospace" fontSize="28" fill="#c8d8e8">{score?.toFixed?.(1)}</text>
        </svg>
        <div className="flex-1">
          <div className="font-heading text-xl typing-cursor mb-1">{sev}</div>
          <div className="font-code text-muted break-all">{vector}</div>
          <div className="mt-2 text-success font-semibold">Estimated bounty: {est}</div>
        </div>
      </div>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-6 text-sm">
        <div className="card p-3"><div className="text-muted">Attack Vector</div><div>{metrics.attack_vector}</div></div>
        <div className="card p-3"><div className="text-muted">Complexity</div><div>{metrics.attack_complexity}</div></div>
        <div className="card p-3"><div className="text-muted">Privileges</div><div>{metrics.privileges_required}</div></div>
        <div className="card p-3"><div className="text-muted">User Int</div><div>{metrics.user_interaction}</div></div>
        <div className="card p-3"><div className="text-muted">Scope</div><div>{metrics.scope}</div></div>
        <div className="card p-3"><div className="text-muted">Confidentiality</div><div>{metrics.confidentiality}</div></div>
        <div className="card p-3"><div className="text-muted">Integrity</div><div>{metrics.integrity}</div></div>
        <div className="card p-3"><div className="text-muted">Availability</div><div>{metrics.availability}</div></div>
      </div>
    </div>
  )
}
