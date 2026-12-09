import React, { useState } from 'react'
import { semanticSearch } from '../services/api'
import { Search, Loader2, FileText } from 'lucide-react'

export default function SearchPage() {
  const [query, setQuery] = useState(''); const [results, setResults] = useState([]); const [loading, setLoading] = useState(false); const [searched, setSearched] = useState(false)

  const handleSearch = async (e) => {
    e.preventDefault(); if (!query.trim()) return; setLoading(true); setSearched(true)
    try { const res = await semanticSearch(query); setResults(res.results || []) }
    catch { setResults([]) } finally { setLoading(false) }
  }

  return (
    <div>
      <div className="mb-8"><h1 className="text-3xl font-bold mb-2">Semantic Search</h1><p className="text-gray-400">Find relevant content across all documents</p></div>
      <form onSubmit={handleSearch} className="glass-card p-4 flex gap-3 mb-6">
        <input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search your knowledge base..." className="input-field flex-1" />
        <button type="submit" disabled={loading} className="btn-primary flex items-center gap-2">
          {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />} Search
        </button>
      </form>
      {searched && results.length === 0 && !loading && (
        <div className="text-center py-12"><Search className="w-12 h-12 text-gray-700 mx-auto mb-3" /><p className="text-gray-500">No results found</p></div>
      )}
      <div className="space-y-4">
        {results.map((r, i) => (
          <div key={i} className="glass-card p-5">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2"><FileText className="w-4 h-4 text-brand-400" /><span className="text-sm font-medium text-brand-400">{r.document}</span><span className="text-xs text-gray-600">Chunk #{r.chunk_index}</span></div>
              <span className="text-xs px-2 py-0.5 rounded-full bg-brand-500/20 text-brand-400">{(r.score * 100).toFixed(1)}% match</span>
            </div>
            <p className="text-sm text-gray-300 leading-relaxed">{r.text}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
