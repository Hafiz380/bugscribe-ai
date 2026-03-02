import React from 'react'

const map = {
  Critical: { bg: 'bg-danger/20', text: 'text-danger', border: 'border-danger/40' },
  High: { bg: 'bg-orange-500/20', text: 'text-orange-400', border: 'border-orange-500/40' },
  Medium: { bg: 'bg-yellow-400/20', text: 'text-yellow-300', border: 'border-yellow-400/40' },
  Low: { bg: 'bg-green-400/20', text: 'text-green-300', border: 'border-green-400/40' },
  Info: { bg: 'bg-blue-400/20', text: 'text-blue-300', border: 'border-blue-400/40' }
}

export default function SeverityBadge({ level }){
  const s = map[level] || map.Info
  return <span className={`px-2 py-1 rounded-full border ${s.bg} ${s.text} ${s.border} text-xs font-semibold`}>{level}</span>
}
