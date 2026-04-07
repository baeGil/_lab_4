import React, { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { Send, Bot, User, Activity, CheckCircle, Wrench, Settings, BrainCircuit } from 'lucide-react'
import './App.css'

interface Message {
  id: string
  role: 'human' | 'agent'
  content: string
}

interface TraceEvent {
  id: string
  time: string
  type: 'status' | 'trace' | 'message' | 'done' | 'error'
  status?: string
  node?: string
  tool_name?: string
  args?: Record<string, any>
  result?: string
  content?: string
}

function App() {
  const [messages, setMessages] = useState<Message[]>([])
  const [inputMessage, setInputMessage] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const [traces, setTraces] = useState<TraceEvent[]>([])
  
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const tracesEndRef = useRef<HTMLDivElement>(null)
  
  const threadId = useRef(`thread_${Math.random().toString(36).substring(7)}`)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
    tracesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, traces])

  const sendPrompt = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!inputMessage.trim() || isTyping) return

    const userMsg = inputMessage
    setInputMessage('')
    
    // Thêm User Message
    const newMsg: Message = { id: Date.now().toString(), role: 'human', content: userMsg }
    setMessages(prev => [...prev, newMsg])
    
    // Add user action to trace
    setTraces(prev => [...prev, {
      id: Date.now().toString(),
      time: new Date().toLocaleTimeString(),
      type: 'trace',
      node: 'user',
      content: userMsg
    }])

    setIsTyping(true)

    try {
      const response = await fetch('http://localhost:8000/chat/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMsg, thread_id: threadId.current })
      })

      if (!response.body) throw new Error("No response body")

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      
      let done = false
      
      while (!done) {
        const { value, done: doneReading } = await reader.read()
        done = doneReading
        
        if (value) {
          const chunk = decoder.decode(value, { stream: true })
          const lines = chunk.split('\n')
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const dataStr = line.replace('data: ', '')
              try {
                const data = JSON.parse(dataStr)
                handleTraceEvent(data)
              } catch (e) {
                console.error("Lỗi parse JSON SSE", e)
              }
            }
          }
        }
      }
    } catch (error) {
      console.error(error)
      setMessages(prev => [...prev, { 
        id: Date.now().toString(), 
        role: 'agent', 
        content: `**Lỗi Kết Nối:** Không thể kết nối tới Travel Agent.` 
      }])
    } finally {
      setIsTyping(false)
    }
  }

  const handleTraceEvent = (data: any) => {
    const time = new Date().toLocaleTimeString()
    
    // Phân tích event từ backend (đã định dạng qua api.py)
    if (data.status === 'thinking') {
       setTraces(prev => [...prev, {
        id: Date.now().toString() + Math.random(),
        time,
        type: 'status',
        node: 'agent',
        status: 'Đang phân tích yêu cầu...'
      }])
    }
    else if (data.type === 'tool_call') {
      setTraces(prev => [...prev, {
        id: Date.now().toString() + Math.random(),
        time,
        type: 'trace',
        node: 'tool_call',
        tool_name: data.tool_name,
        args: data.args
      }])
    }
    else if (data.type === 'tool_result') {
      setTraces(prev => [...prev, {
        id: Date.now().toString() + Math.random(),
        time,
        type: 'trace',
        node: 'tool_result',
        tool_name: data.tool_name,
        result: data.result
      }])
    }
    else if (data.content) {
      // Phản hồi text trực tiếp
      setMessages(prev => [...prev, {
        id: Date.now().toString() + Math.random(),
        role: 'agent',
        content: data.content
      }])
      setTraces(prev => [...prev, {
        id: Date.now().toString() + Math.random(),
        time,
        type: 'trace',
        node: 'agent_reply',
        status: 'Đã phản hồi'
      }])
    }
  }

  const renderTraceNodeIcon = (node?: string) => {
    switch(node) {
      case 'user': return <User />
      case 'tool_call': return <Wrench />
      case 'tool_result': return <CheckCircle />
      case 'agent_reply': return <Bot />
      default: return <Activity />
    }
  }

  return (
    <div className="app-container">
      {/* CỘT 1: CHAT UI */}
      <div className="chat-panel">
        <div className="chat-header">
          <h1><Bot size={24} /> Travel Agent</h1>
        </div>
        
        <div className="chat-messages">
          {messages.length === 0 && (
            <div style={{ textAlign: 'center', opacity: 0.5, marginTop: '40%' }}>
              <Bot size={48} style={{ marginBottom: 16 }} />
              <h2>Chào bạn, mình là Travel Agent</h2>
              <p>Hãy cho mình biết bạn muốn đi đâu nhé.</p>
            </div>
          )}
          {messages.map((msg) => (
            <div key={msg.id} className={`message-wrapper ${msg.role}`}>
              <div className="message-bubble">
                {msg.role === 'agent' ? (
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                ) : (
                  msg.content
                )}
              </div>
            </div>
          ))}
          {isTyping && (
             <div className="message-wrapper agent">
               <div className="message-bubble">
                 <div className="typing-indicator">
                   <div className="typing-dot"></div>
                   <div className="typing-dot"></div>
                   <div className="typing-dot"></div>
                 </div>
               </div>
             </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form className="chat-input-container" onSubmit={sendPrompt}>
         <div className="chat-input-wrapper">
           <input
             type="text"
             value={inputMessage}
             onChange={(e) => setInputMessage(e.target.value)}
             placeholder="Nhập lịch trình bạn muốn đi (vd: tìm vé máy bay từ HN đi Phú Quốc)..."
             disabled={isTyping}
           />
           <button type="submit" disabled={isTyping || !inputMessage.trim()}>
             <Send size={18} />
           </button>
         </div>
        </form>
      </div>

      {/* CỘT 2: TRACE UI */}
      <div className="trace-panel">
        <div className="trace-header">
          <h2><BrainCircuit size={20} /> Reasoning & Log Trace</h2>
        </div>
        
        <div className="trace-content">
          <div className="trace-diagram">
            {traces.map((trace, index) => {
              const isLast = index === traces.length - 1
              const isActive = isTyping && trace.node === 'agent'
              const nodeClass = `trace-node ${isActive ? 'active' : ''} ${trace.node === 'tool_result' ? 'completed' : ''} ${trace.node === 'tool_call' ? 'tool_call' : ''}`

              return (
                <div key={trace.id} className={nodeClass}>
                  <div className="node-icon-wrapper">
                    <div className="node-icon">
                      {renderTraceNodeIcon(trace.node)}
                    </div>
                  </div>
                  <div className="node-content">
                    <div className="node-title">
                      <span>
                        {trace.node === 'user' && 'Nhận yêu cầu User'}
                        {trace.node === 'agent' && 'Agent Processing'}
                        {trace.node === 'tool_call' && `Gọi Plugin: ${trace.tool_name}`}
                        {trace.node === 'tool_result' && 'Lấy dữ liệu Tool thành công'}
                        {trace.node === 'agent_reply' && 'Hoàn tất phản hồi'}
                      </span>
                      <span className="node-time">{trace.time}</span>
                    </div>
                    
                    {trace.content && <div style={{fontSize: '0.8rem', marginTop: 4, opacity: 0.8}}>{trace.content}</div>}
                    {trace.status && <div style={{fontSize: '0.8rem', marginTop: 4, opacity: 0.8}}>{trace.status}</div>}
                    
                    {trace.args && (
                      <div className="node-details">
                        {JSON.stringify(trace.args, null, 2)}
                      </div>
                    )}
                  </div>
                </div>
              )
            })}
            <div ref={tracesEndRef} />
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
