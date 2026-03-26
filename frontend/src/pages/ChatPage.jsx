import React, { useState, useEffect, useRef } from 'react'
import { askQuestion } from '../services/api'
import { Send, Loader2, BookOpen, FileText, ExternalLink } from 'lucide-react'

export default function ChatPage() {
  const [question, setQuestion] = useState('')
  const [conversations, setConversations] = useState([])
  const [loading, setLoading] = useState(false)
  const chatEndRef = useRef(null)

  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [conversations])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!question.trim() || loading) return
    const userMsg = { role: 'user', content: question }
    setConversations(prev => [...prev, userMsg]); setQuestion(''); setLoading(true)
    try {
      const result = await askQuestion(question)
      setConversations(prev => [...prev, { role: 'assistant', data: result }])
    } catch (err) {
      setConversations(prev => [...prev, { role: 'assistant', error: err.response?.data?.detail || 'Failed to get answer.' }])
    } finally { setLoading(false) }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      <div className="mb-4"><h1 className="text-3xl font-bold mb-2">Ask Your Docs</h1><p className="text-gray-400">Get answers from your engineering documentation</p></div>
      <div className="flex-1 overflow-auto space-y-4 mb-4">
        {conversations.length === 0 && (
          <div className="text-center py-16">
            <BookOpen className="w-16 h-16 text-gray-700 mx-auto mb-4" />
            <p className="text-xl font-medium text-gray-500 mb-2">Ask anything about your documents</p>
            <div className="flex flex-wrap gap-2 justify-center max-w-lg mx-auto">
              {['How does the deployment process work?', 'What is the system architecture?', 'Explain the API authentication flow'].map(q => (
                <button key={q} onClick={() => setQuestion(q)} className="px-3 py-1.5 text-sm bg-gray-800/50 border border-gray-700/50 rounded-lg text-gray-400 hover:text-gray-200 hover:bg-gray-800 transition-all">{q}</button>
              ))}
            </div>
          </div>
        )}
        {conversations.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-2xl ${msg.role === 'user' ? 'bg-brand-600 rounded-2xl rounded-tr-md px-5 py-3' : 'glass-card p-5 w-full'}`}>
              {msg.role === 'user' ? <p>{msg.content}</p>
              : msg.error ? <p className="text-red-400">{msg.error}</p>
              : (
                <div className="space-y-3">
                  <p className="text-gray-200 leading-relaxed">{msg.data.answer}</p>
                  {msg.data.sources?.length > 0 && (
                    <div className="border-t border-gray-800 pt-3 mt-3">
                      <p className="text-xs text-gray-500 mb-2">Sources</p>
                      <div className="flex flex-wrap gap-2">
                        {msg.data.sources.map((s, si) => (
                          <span key={si} className="inline-flex items-center gap-1 px-2 py-1 bg-gray-800 rounded-lg text-xs text-brand-400">
                            <FileText className="w-3 h-3" /> {s.document}
                            <span className="text-gray-600">#{s.chunk_index}</span>
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                  <div className="flex gap-3 text-xs text-gray-600">
                    <span className={`${msg.data.confidence > 0.5 ? 'text-green-500' : 'text-yellow-500'}`}>{(msg.data.confidence * 100).toFixed(0)}% confidence</span>
                    <span>{msg.data.sources?.length} sources</span>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start"><div className="glass-card px-5 py-4 flex items-center gap-3">
            <Loader2 className="w-5 h-5 animate-spin text-brand-400" /><span className="text-gray-400">Searching knowledge base...</span>
          </div></div>
        )}
        <div ref={chatEndRef} />
      </div>
      <form onSubmit={handleSubmit} className="glass-card p-4 flex gap-3">
        <input id="chat-input" value={question} onChange={e => setQuestion(e.target.value)} placeholder="Ask a question about your documentation..." className="input-field flex-1" />
        <button type="submit" disabled={!question.trim() || loading} className="btn-primary px-4"><Send className="w-5 h-5" /></button>
      </form>
    </div>
  )
}
