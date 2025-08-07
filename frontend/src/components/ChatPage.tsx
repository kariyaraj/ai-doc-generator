import { useEffect, useRef, useState } from 'react';
import { chatStart, chatNext } from '../api';

interface Msg { sender: 'user' | 'assistant'; text: string }

export default function ChatPage({ templateId, onDone }: { templateId: string; onDone: (url: string) => void }) {
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState('');
  const [session, setSession] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    (async () => {
      const data = await chatStart(templateId);
      setSession(data.session_id);
      setMessages([{ sender: 'assistant', text: data.assistant }]);
    })();
  }, [templateId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  async function send() {
    if (!input.trim() || !session) return;
    const userMsg = input.trim();
    setMessages((m) => [...m, { sender: 'user', text: userMsg }]);
    setInput('');
    const data = await chatNext(session, userMsg);
    setMessages((m) => [...m, { sender: 'assistant', text: data.assistant }]);
    if (data.done) onDone(data.download_url!);
  }

  return (
    <div style={{ maxWidth: 640, margin: '2rem auto', background: '#ffffffee', padding: '1rem', borderRadius: 8 }}>
      <div style={{ maxHeight: 400, overflowY: 'auto', marginBottom: '1rem' }}>
        {messages.map((m, i) => (
          <div key={i} style={{ textAlign: m.sender === 'user' ? 'right' : 'left' }}>
            <span style={{ display: 'inline-block', padding: '8px 12px', margin: '4px 0', borderRadius: 12, background: m.sender === 'user' ? '#0066ff' : '#eee', color: m.sender === 'user' ? '#fff' : '#000' }}>{m.text}</span>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
      <div style={{ display: 'flex', gap: 8 }}>
        <input style={{ flex: 1, padding: '8px 10px' }} value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && send()} />
        <button onClick={send}>Send</button>
      </div>
    </div>
  );
} 