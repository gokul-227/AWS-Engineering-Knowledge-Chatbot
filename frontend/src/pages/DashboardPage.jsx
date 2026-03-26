import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { listDocuments, getChatHistory } from '../services/api'
import { BookOpen, MessageSquare, Upload, FileText, Search, Clock } from 'lucide-react'

export default function DashboardPage() {
  const [docs, setDocs] = useState([]); const [chats, setChats] = useState([]); const [loading, setLoading] = useState(true)
  useEffect(() => {
    Promise.all([listDocuments(), getChatHistory()])
      .then(([d, c]) => { setDocs(d.documents || []); setChats(c.chats || []) })
      .catch(() => {}).finally(() => setLoading(false))
  }, [])

  const totalChunks = docs.reduce((s, d) => s + (d.chunk_count || 0), 0)
  const stats = [
    { label: 'Documents', value: docs.length, icon: FileText, color: 'from-brand-500 to-emerald-500' },
    { label: 'Indexed Chunks', value: totalChunks, icon: BookOpen, color: 'from-blue-500 to-cyan-500' },
    { label: 'Conversations', value: chats.length, icon: MessageSquare, color: 'from-purple-500 to-pink-500' },
    { label: 'Avg Confidence', value: chats.length ? `${(chats.reduce((s, c) => s + (c.confidence || 0), 0) / chats.length * 100).toFixed(0)}%` : '—', icon: Search, color: 'from-orange-500 to-amber-500' },
  ]

  return (
    <div>
      <div className="mb-8"><h1 className="text-3xl font-bold mb-2">Knowledge Base</h1><p className="text-gray-400">Your engineering documentation hub</p></div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="glass-card p-6">
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${color} flex items-center justify-center mb-4`}><Icon className="w-5 h-5 text-white" /></div>
            <p className="text-2xl font-bold">{loading ? '—' : value}</p><p className="text-sm text-gray-400">{label}</p>
          </div>
        ))}
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4"><h2 className="text-lg font-semibold">Documents</h2><Link to="/upload" className="text-sm text-brand-400 hover:text-brand-300">Upload →</Link></div>
          {docs.length === 0 ? <div className="text-center py-8"><FileText className="w-12 h-12 text-gray-700 mx-auto mb-3" /><p className="text-gray-500">No documents yet</p></div>
          : <div className="space-y-3">{docs.slice(0, 5).map(d => (
            <div key={d.document_id} className="flex items-center justify-between p-3 bg-gray-800/30 rounded-xl">
              <div className="flex items-center gap-3"><FileText className="w-5 h-5 text-brand-400" /><div><p className="text-sm font-medium">{d.name}</p><p className="text-xs text-gray-500">{d.chunk_count} chunks · {d.file_type?.toUpperCase()}</p></div></div>
            </div>
          ))}</div>}
        </div>
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4"><h2 className="text-lg font-semibold">Recent Chats</h2><Link to="/chat" className="text-sm text-brand-400 hover:text-brand-300">Chat →</Link></div>
          {chats.length === 0 ? <div className="text-center py-8"><Clock className="w-12 h-12 text-gray-700 mx-auto mb-3" /><p className="text-gray-500">No conversations yet</p></div>
          : <div className="space-y-3">{chats.slice(0, 5).map(c => (
            <div key={c.chat_id} className="p-3 bg-gray-800/30 rounded-xl">
              <p className="text-sm font-medium mb-1">{c.question}</p>
              <p className="text-xs text-gray-500 line-clamp-1">{c.answer}</p>
              <div className="flex gap-2 mt-1 text-xs text-gray-600"><span>{c.sources?.length} sources</span><span className="text-brand-400">{(c.confidence * 100).toFixed(0)}% confidence</span></div>
            </div>
          ))}</div>}
        </div>
      </div>
    </div>
  )
}
