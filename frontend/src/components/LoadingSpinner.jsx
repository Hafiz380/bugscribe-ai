import React from 'react'

export default function LoadingSpinner({ label }){
  return (
    <div className="flex items-center gap-2 text-muted">
      <div className="loading-dots"><span></span><span></span><span></span></div>
      <span className="text-sm">{label || 'Loading'}</span>
    </div>
  )
}
