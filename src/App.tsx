import { useState, type FormEvent } from 'react';

type FeatureKey = 'severity' | 'weekly-plan' | 'advice' | 'resources';
type ApiResponse = { response?: string; mock?: boolean; level?: string; safety?: boolean; error?: string };
type ChatMessage = { role: 'user' | 'assistant'; content: string };

const API = import.meta.env.VITE_API_BASE_URL || '';
const prompts: ReadonlyArray<readonly [FeatureKey, string, string]> = [
  ['severity','Check in','Get a gentle read on urgency and one helpful next step.'],
  ['weekly-plan','Study plan','Build a realistic Monday–Friday plan around your workload.'],
  ['advice','Personalized advice','Turn what’s weighing on you into a few manageable steps.'],
  ['resources','Support resources','Find sensible places to start, including campus support.']
];

export default function App() {
  const [problem,setProblem]=useState<string>(''); const [academic,setAcademic]=useState<string>(''); const [context,setContext]=useState<string>('');
  const [results,setResults]=useState<Record<FeatureKey, ApiResponse>>({} as Record<FeatureKey, ApiResponse>); const [loading,setLoading]=useState<FeatureKey | ''>(''); const [error,setError]=useState<string>('');
  const [messages,setMessages]=useState<ChatMessage[]>([]); const [chat,setChat]=useState<string>(''); const [chatBusy,setChatBusy]=useState(false);
  const [mock,setMock]=useState(false);
  async function run(action: FeatureKey): Promise<void> {
    if (!problem.trim()) { setError('Please share what has been weighing on you first.'); return; }
    setError(''); setLoading(action);
    try { const res=await fetch(`${API}/api/${action}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({problem,academic,context})});
      const data: ApiResponse=await res.json(); if(!res.ok) throw new Error(data.error||'Could not get a response. Please try again.');
      setResults(v=>({...v,[action]:data})); setMock(Boolean(data.mock));
    } catch(e: unknown) { const message=e instanceof Error?e.message:'Something went wrong. Please try again.'; setError(message==='Failed to fetch'?'CampusCare could not reach its service. Check the API URL and try again.':message); }
    finally { setLoading(''); }
  }
  async function sendChat(e: FormEvent<HTMLFormElement>): Promise<void> {
    e.preventDefault(); if(!chat.trim()||chatBusy)return;
    const next: ChatMessage[]=[...messages,{role:'user',content:chat.trim()}]; setMessages(next);setChat('');setChatBusy(true);setError('');
    try { const res=await fetch(`${API}/api/chat`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:chat.trim(),history:messages.slice(-12),problem,academic,context})});
      const data: ApiResponse=await res.json();if(!res.ok)throw new Error(data.error||'Chat is temporarily unavailable.');setMessages(v=>[...v,{role:'assistant',content:data.response||''}]);setMock(Boolean(data.mock));
    }catch(e: unknown){const message=e instanceof Error?e.message:'Something went wrong. Please try again.';setError(message==='Failed to fetch'?'CampusCare could not reach its service. Check the API URL and try again.':message)} finally{setChatBusy(false)}
  }
  return <main>
    <header className="top"><a className="brand" href="#top"><span className="brand-icon">✳</span> CampusCare <b>AI</b></a><span className="top-note">A little support, when you need it</span></header>
    <section className="hero" id="top"><div className="hero-copy"><div className="eyebrow"><i/> YOUR CAMPUS SUPPORT COMPANION</div><h1>You don’t have to<br/><em>figure it all out</em><br/>at once.</h1><p>Share what’s on your mind. We’ll help you find a next step that feels manageable.</p><a className="jump" href="#checkin">Start with a check-in <span>↓</span></a></div><div className="hero-art"><div className="orbit orbit-a"/><div className="orbit orbit-b"/><div className="sun">✳</div><div className="art-note note-one">One step at a time</div><div className="art-note note-two">You belong here <span>♡</span></div><div className="plant">✿</div></div></section>
    <div className="privacy"><span>♧</span><div><strong>Your space, your pace.</strong> Your messages are used only to generate a response and are not saved by this app. Avoid sharing details that could identify you.</div></div>
    <section className="workspace" id="checkin"><div className="section-head"><div><div className="eyebrow">01 — LET’S CHECK IN</div><h2>What’s going on?</h2><p>Share as much or as little as you’re comfortable with. The more context you give, the more tailored the guidance can be.</p></div><span className="step-badge">01</span></div>
      <label className="field-label" htmlFor="problem">What’s been weighing on you? <span>Required</span></label><textarea id="problem" value={problem} onChange={e=>setProblem(e.target.value)} maxLength={4000} placeholder="It can be academic stress, something personal, or anything else on your mind…" rows={5} />
      <div className="optional-grid"><label>Academic details <small>OPTIONAL</small><textarea value={academic} onChange={e=>setAcademic(e.target.value)} maxLength={2000} rows={3} placeholder="Exams, deadlines, workload…"/></label><label>Personal context <small>OPTIONAL</small><textarea value={context} onChange={e=>setContext(e.target.value)} maxLength={2000} rows={3} placeholder="Sleep, living situation, support…"/></label></div>
      {error&&<div className="error" role="alert">{error}</div>}
      <div className="actions-grid">{prompts.map(([id,title,desc],i)=><article className="action-card" key={id}><div className="action-icon">{['◉','▦','✦','⌖'][i]}</div><h3>{title}</h3><p>{desc}</p><button onClick={()=>run(id)} disabled={!!loading}>{loading===id?'Thinking…':'Get support'} <span>↗</span></button>{results[id]&&<div className="result" aria-live="polite">{typeof results[id].response==='string'?results[id].response:<><b>{results[id].level&&`Severity level: ${results[id].level}`}</b>{results[id].level&&<br/>}{results[id].response}</>}</div>}</article>)}</div>
      <div className="chat-panel"><div className="chat-title"><div className="chat-symbol">♡</div><div><div className="eyebrow">HERE WITH YOU</div><h2>Let’s talk it through</h2></div></div><p className="chat-intro">You can keep chatting here. I’ll listen and help you think about a next step. I’m an AI companion, not a counsellor.</p><div className="messages" aria-live="polite">{messages.map((m,i)=><div className={`bubble ${m.role}`} key={i}>{m.content}</div>)}{chatBusy&&<div className="bubble assistant">Finding the right words…</div>}</div><form className="chat-form" onSubmit={sendChat}><input aria-label="Message CampusCare" value={chat} onChange={e=>setChat(e.target.value)} maxLength={2000} placeholder="Write what’s on your mind…"/><button disabled={chatBusy||!chat.trim()} aria-label="Send message">↑</button></form></div>
    </section>
    <section className="safety"><div><div className="eyebrow">A NOTE ON SAFETY</div><h2>If you’re in immediate danger</h2><p>This tool does not provide medical diagnoses or mental health labels. If you or someone else is in immediate danger, contact your local emergency services or go to the nearest emergency department. For campus-specific support, contact your university’s official counselling or student services team. Numbers vary by location; we don’t list unverified contacts.</p></div><div className="safety-icon">✳</div></section>
    <footer><a className="brand" href="#top"><span className="brand-icon">✳</span> CampusCare <b>AI</b></a><span>Made with care for the days that feel like a lot.</span><span className="disclaimer">General guidance only · Not professional care</span></footer>
    {mock&&<div className="mock-banner" role="status">Demo mode · sample responses are active</div>}
  </main>
}
