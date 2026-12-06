import { useEffect, useRef, useState } from 'react'
import { MessageSquare, Send } from 'lucide-react'
import { getMessages, sendChatMessage } from '../api/client'

function ChatPanel() {
  const [messages, setMessages] = useState([])
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState(null)
  const listRef = useRef(null)

  // Load the stored conversation once, when the panel appears.
  useEffect(() => {
    getMessages()
      .then((stored) => setMessages(stored.map(({ role, content }) => ({ role, content }))))
      .catch((err) => setError(err.message))
  }, [])

  // Keep the newest message in view.
  useEffect(() => {
    const list = listRef.current
    if (list) list.scrollTop = list.scrollHeight
  }, [messages, sending])

  async function handleSubmit(event) {
    event.preventDefault()
    const text = draft.trim()
    if (!text || sending) return

    setMessages((current) => [...current, { role: 'user', content: text }])
    setDraft('')
    setSending(true)
    setError(null)
    try {
      const reply = await sendChatMessage(text)
      setMessages((current) => [...current, { role: 'assistant', content: reply }])
    } catch (err) {
      setError(err.message)
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="mb-4 flex items-center gap-2">
        <MessageSquare className="h-4 w-4 text-emerald-400" />
        <h2 className="text-sm font-medium text-slate-300">Diario y consultas</h2>
      </div>

      <div ref={listRef} className="mb-4 h-80 space-y-3 overflow-y-auto pr-1">
        {messages.length === 0 && !error && (
          <p className="text-sm text-slate-500">
            Cuenta lo que ha ocurrido o pregunta por los incidentes registrados.
          </p>
        )}
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <p
              className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-2 text-sm ${
                message.role === 'user'
                  ? 'bg-emerald-500 text-slate-950'
                  : 'bg-slate-800 text-slate-200'
              }`}
            >
              {message.content}
            </p>
          </div>
        ))}
        {sending && <p className="text-sm text-slate-500">Escribiendo...</p>}
      </div>

      {error && <p className="mb-3 text-sm text-red-300">{error}</p>}

      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Escribe un mensaje..."
          disabled={sending}
          className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-emerald-500 focus:outline-none disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={!draft.trim() || sending}
          className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-4 py-2 text-sm font-medium text-slate-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-40"
        >
          <Send className="h-4 w-4" />
          Enviar
        </button>
      </form>
    </div>
  )
}

export default ChatPanel
