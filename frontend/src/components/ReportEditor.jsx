import React from 'react'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism'

export default function ReportEditor({ value }){
  return (
    <div className="card p-4">
      <SyntaxHighlighter language="markdown" style={oneDark} wrapLongLines customStyle={{ background: '#0a0f16', borderRadius: 8 }}>
        {value || ''}
      </SyntaxHighlighter>
    </div>
  )
}
