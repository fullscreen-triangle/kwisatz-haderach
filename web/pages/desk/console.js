import { useState, useEffect, useRef, useCallback } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import dynamic from 'next/dynamic';
import Markdown from '../../components/console/Markdown';
import FindRun from '../../components/desk/FindRun';
import TaskPanel from '../../components/console/TaskPanel';
import AgentTaskPanel from '../../components/console/AgentTaskPanel';
import { C, CSS, Reader, linkBtn, post, sans } from '../../components/console/Reader';
import { KIND_COLOR } from '../../components/console/ForceGraph';

// The console — the phone's home screen (PWA start_url).
//
//   Say it       type or dictate a command; agents perform it. "?words" searches instead.
//   Models       the same box, switched to "models": the task goes to primitive's trie of
//                agents, each routed to a model, checks put to other families (TaskPanel)
//   Now / next   what the plan says to be doing
//   Feed         one line per thing that moved: runs, mail, notes, drafts, repos, keys
//   Reader       tap anything → it opens in full, as clean text; links inside open in place
//   Graph        the selected run as a live force graph: command → subtasks → agents →
//                sources → answer (drag, pinch/scroll to zoom, tap a node to read it)

const ForceGraph = dynamic(() => import('../../components/console/ForceGraph'), { ssr: false });

const MARK = { run: '◉', mail: '✉', note: '✎', draft: '✉︎', repo: '⎇', key: '⚿' };
const STATE_COLOR = { running: C.warn, planning: C.warn, failed: C.bad, done: C.ok, action: C.warn,
                      pending: C.faint, moved: C.signal, dead: C.bad, expired: C.bad, soon: C.warn, draft: C.warn };

const hm = iso => new Date(iso).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
function ago(iso) {
  if (!iso) return '';
  const s = (Date.now() - new Date(iso).getTime()) / 1000;
  if (s < 60) return 'now';
  if (s < 3600) return `${Math.floor(s / 60)}m`;
  if (s < 86400) return `${Math.floor(s / 3600)}h`;
  return new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
}

function useDictation(onText) {
  const [listening, setListening] = useState(false);
  const rec = useRef(null);
  const [supported, setSupported] = useState(false);   // after mount: the server can't know, and must match
  useEffect(() => setSupported(!!(window.SpeechRecognition || window.webkitSpeechRecognition)), []);
  const toggle = useCallback(() => {
    if (!supported) return;
    if (listening) { rec.current?.stop(); return; }
    const R = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    R.lang = navigator.language?.startsWith('de') ? 'de-DE' : 'en-GB';
    R.interimResults = true;
    R.continuous = false;
    R.onresult = e => onText(Array.from(e.results).map(r => r[0].transcript).join(' '));
    R.onend = () => setListening(false);
    R.onerror = () => setListening(false);
    rec.current = R;
    R.start();
    setListening(true);
  }, [listening, onText, supported]);
  return { supported, listening, toggle };
}

// Models mode: the task goes to primitive (backend/primitive) — routed to the model that
// suits each agent, checks put to other families — or to one model picked here.
function useModels(enabled) {
  const [models, setModels] = useState(null);
  useEffect(() => {
    if (!enabled || models) return;
    fetch('/api/desk/primitive/models').then(r => r.json()).then(d => !d.error && setModels(d)).catch(() => {});
  }, [enabled, models]);
  return models;
}

function ModelPicker({ models, value, onChange }) {
  const ids = [];
  for (const s of ['general', 'reasoning', 'code', 'verify']) {
    for (const m of models?.pool?.[s] || []) if (m.served && !ids.includes(m.id)) ids.push(m.id);
  }
  if (models?.local && !ids.includes(models.local)) ids.push(models.local);
  const off = Object.entries(models?.providers || {}).filter(([, p]) => !p.available);
  return (
    <div style={{ display: 'flex', gap: 10, alignItems: 'center', marginTop: 8, fontSize: 13, color: C.faint, flexWrap: 'wrap' }}>
      <select value={value} onChange={e => onChange(e.target.value)} style={{
        background: C.panel, color: C.ink, border: `1px solid ${C.line}`, borderRadius: 8, padding: '6px 8px', fontSize: 13 }}>
        <option value="">routed — each agent to the model that suits it</option>
        {ids.map(id => <option key={id} value={id}>{id}</option>)}
      </select>
      {off.length > 0 && <span>off: {off.map(([id, p]) => `${p.label} (${p.why})`).join(', ')}</span>}
    </div>
  );
}

function CommandBar({ onRun, onSearch, onAsk, onTask, busy }) {
  const [text, setText] = useState('');
  const [mode, setMode] = useState('task');
  const [model, setModel] = useState('');
  const models = useModels(mode === 'models');
  const dict = useDictation(setText);
  const submit = () => {
    const t = text.trim();
    if (!t) return;
    if (t.startsWith('?')) onSearch(t.slice(1).trim());
    else if (mode === 'task') onTask(t);
    else if (mode === 'models') onAsk(t, model);
    else onRun(t);
    setText('');
  };
  const tab = m => ({ ...linkBtn, padding: '2px 10px', borderRadius: 8, color: mode === m ? C.ink : C.faint,
                      background: mode === m ? C.panel2 : 'transparent' });
  return (
    <div>
    <div style={{ display: 'flex', gap: 4, marginBottom: 8, fontSize: 13 }}>
      <button onClick={() => setMode('task')} style={tab('task')}>task</button>
      <button onClick={() => setMode('models')} style={tab('models')}>ask the models</button>
      <button onClick={() => setMode('desk')} style={tab('desk')}>desk</button>
    </div>
    <div style={{ display: 'flex', gap: 8, alignItems: 'flex-end' }}>
      <textarea value={text} onChange={e => setText(e.target.value)} rows={mode === 'desk' ? 2 : 4}
        onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submit(); } }}
        placeholder={mode === 'task'
          ? 'Give a task — e.g. find the forms Mandy Sadewasser sent me for my salary and fill them in from my mail'
          : mode === 'models'
          ? 'Ask the models — a question; checks go to other model families'
          : 'Say what to do — or ?words to search the laptop, mail and web'}
        style={{ flex: 1, resize: 'none', background: C.panel, color: C.ink, border: `1px solid ${C.line}`,
                 borderRadius: 12, padding: '12px 14px', fontSize: 16, fontFamily: sans, outline: 'none' }} />
      {dict.supported && (
        <button onClick={dict.toggle} title="Dictate" style={{
          width: 48, height: 48, borderRadius: 24, border: `1px solid ${dict.listening ? C.bad : C.line}`,
          background: dict.listening ? 'rgba(239,107,107,0.15)' : C.panel, color: dict.listening ? C.bad : C.soft,
          fontSize: 20, cursor: 'pointer' }}>🎙</button>
      )}
      <button onClick={submit} disabled={busy} style={{
        height: 48, padding: '0 18px', borderRadius: 12, border: 'none', background: C.signal, color: C.ground,
        fontWeight: 700, fontSize: 15, cursor: 'pointer' }}>Go</button>
    </div>
    {mode === 'models' && <ModelPicker models={models} value={model} onChange={setModel} />}
    </div>
  );
}

function NowNext({ feed }) {
  if (!feed?.now && !feed?.next) return null;
  return (
    <div style={{ display: 'flex', gap: 10, fontSize: 13, color: C.soft, margin: '14px 0 4px', flexWrap: 'wrap' }}>
      {feed.now && <span><b style={{ color: C.ink }}>now</b> {feed.now.title} <span style={{ color: C.faint }}>→ {hm(feed.now.end)}</span></span>}
      {feed.next && <span style={{ color: C.faint }}>next {hm(feed.next.start)} · {feed.next.title}</span>}
      {!!feed.at_risk?.length && <span style={{ color: C.warn }}>{feed.at_risk.length} at risk</span>}
    </div>
  );
}

function FeedRow({ item, onOpen, selected }) {
  const color = STATE_COLOR[item.state] || C.faint;
  return (
    <div onClick={() => onOpen(item)} style={{
      display: 'flex', gap: 12, padding: '11px 4px', borderBottom: `1px solid ${C.line}`, cursor: 'pointer',
      background: selected ? C.panel2 : 'transparent', borderRadius: selected ? 8 : 0 }}>
      <div style={{ width: 20, textAlign: 'center', color: KIND_COLOR[item.kind] || C.soft, fontSize: 15 }}>
        {MARK[item.kind] || '•'}
      </div>
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ color: C.ink, fontSize: 15, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
          {item.title}
        </div>
        <div style={{ color: C.faint, fontSize: 13, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
          {item.sub}
        </div>
      </div>
      <div style={{ textAlign: 'right', flexShrink: 0 }}>
        <div style={{ color: C.faint, fontSize: 12 }}>{ago(item.at)}</div>
        <div style={{ width: 8, height: 8, borderRadius: 4, background: color, marginLeft: 'auto', marginTop: 6 }} />
      </div>
    </div>
  );
}

function RunPanel({ runId, onRead }) {
  const [run, setRun] = useState(null);
  useEffect(() => {
    if (!runId) return undefined;
    setRun(null);
    const es = new EventSource(`/api/desk/agents/runs/${encodeURIComponent(runId)}/stream`);
    es.addEventListener('run', e => setRun(JSON.parse(e.data)));
    return () => es.close();
  }, [runId]);
  const opened = useRef(null);              // "open the Mietvertrag": show the file itself, once per run
  useEffect(() => {
    if (run?.status === 'done' && run.open && opened.current !== run.id) {
      opened.current = run.id;
      onRead(run.open.kind, run.open.ref);
    }
  }, [run, onRead]);
  if (!runId) return null;
  if (!run) return <div style={{ color: C.faint, fontSize: 13, padding: 12 }}>starting…</div>;
  const busy = run.status === 'planning' || run.status === 'running';
  return (
    <div style={{ background: C.panel, border: `1px solid ${C.line}`, borderRadius: 14, padding: 14, margin: '16px 0' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', gap: 12, marginBottom: 10 }}>
        <div style={{ color: C.ink, fontSize: 15, fontWeight: 600 }}>{run.text}</div>
        <div style={{ color: STATE_COLOR[run.status], fontSize: 12, flexShrink: 0 }}>
          {busy ? '● ' : ''}{run.status}{run.brain ? ` · ${run.brain}` : ''}
        </div>
      </div>
      <ForceGraph graph={run.graph} height={320}
        onNodeClick={n => (n.ref ? onRead(n.kind, n.ref) : n.kind === 'result' || n.kind === 'command' ? onRead('run', run.id) : null)} />
      {run.note && <div style={{ color: C.faint, fontSize: 12, marginTop: 8 }}>{run.note}</div>}
      {run.error && <div style={{ color: C.bad, fontSize: 13, marginTop: 8 }}>{run.error}</div>}
      {run.find && <div style={{ marginTop: 12 }}><FindRun run={run.find} onRead={onRead} /></div>}
      {run.answer && !run.find && (
        <div style={{ marginTop: 12 }}>
          <Markdown text={run.answer} onRead={onRead} />
          <button onClick={() => onRead('run', run.id)} style={linkBtn}>sources & steps →</button>
        </div>
      )}
      {busy && !run.answer && (
        <div style={{ color: C.faint, fontSize: 13, marginTop: 10 }}>
          {run.subtasks.map(s => `${s.id} ${s.status}`).join(' · ') || 'planning…'}
        </div>
      )}
    </div>
  );
}

// The brief (backend/briefing.py): at most three things first, then what else waits for you,
// each with one thing to do and where it was read. Nothing waiting → nothing shown.
function Brief({ version }) {
  const [b, setB] = useState(null);
  const [more, setMore] = useState(false);
  useEffect(() => {
    fetch('/api/desk/console/briefing').then(r => r.json()).then(d => d.first && setB(d)).catch(() => {});
  }, [version]);
  if (!b || (!b.first.length && !b.needs_you.length)) return null;
  const Item = ({ it, big }) => (
    <div style={{ padding: '8px 0', borderBottom: `1px solid ${C.line}` }}>
      <div style={{ color: C.ink, fontSize: big ? 15 : 14 }}>{it.title}</div>
      {big && it.why && <div style={{ color: C.soft, fontSize: 13, margin: '2px 0' }}>{it.why}</div>}
      <div style={{ display: 'flex', gap: 12, fontSize: 12, color: C.faint, alignItems: 'baseline' }}>
        {it.do?.href && <a href={it.do.href} target={it.do.href.startsWith('http') ? '_blank' : undefined}
          rel="noreferrer" style={{ color: C.signal, textDecoration: 'none', fontSize: 13 }}>{it.do.label} →</a>}
        <span>{it.source}</span>
      </div>
    </div>
  );
  return (
    <div style={{ background: C.panel, border: `1px solid ${C.line}`, borderRadius: 14, padding: '10px 14px', margin: '14px 0' }}>
      <div style={{ color: C.faint, fontSize: 12, marginBottom: 2 }}>First</div>
      {b.first.map((it, i) => <Item key={i} it={it} big />)}
      {b.needs_you.length > 0 && (
        <button onClick={() => setMore(!more)} style={{ ...linkBtn, paddingBottom: 0 }}>
          {more ? 'less' : `${b.needs_you.length} more waiting for you`}
        </button>
      )}
      {more && b.needs_you.map((it, i) => <Item key={i} it={it} />)}
      {b.unread_sources?.length > 0 && <div style={{ color: C.faint, fontSize: 11, marginTop: 6 }}>not read: {b.unread_sources.join(', ')}</div>}
    </div>
  );
}

// ?words: search everywhere (laptop, mail, web) as a Harare run, each source judged by
// spraypaint (components/desk/FindRun); above it, the mail's phrased answer when it has one.
function SearchResults({ q, onRead, onClose }) {
  const [run, setRun] = useState(null);
  const [err, setErr] = useState('');
  const [answer, setAnswer] = useState(null);
  useEffect(() => {
    setRun(null); setErr(''); setAnswer(null);
    post('/api/desk/find', { query: q })
      .then(j => (j.run ? setRun(j.run) : setErr(j.detail || j.error || 'the search could not start')))
      .catch(() => setErr('the node did not answer'));
    fetch(`/api/desk/mail/ask?q=${encodeURIComponent(q)}`).then(r => r.json()).then(setAnswer).catch(() => {});
  }, [q]);
  return (
    <div style={{ background: C.panel, border: `1px solid ${C.line}`, borderRadius: 14, padding: 14, margin: '16px 0' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
        <div style={{ color: C.ink, fontWeight: 600 }}>“{q}”</div>
        <button onClick={onClose} style={{ ...linkBtn, padding: 0 }}>close</button>
      </div>
      {answer && !answer.error && answer.status !== 'declined' && (
        <div style={{ color: C.soft, fontSize: 14, margin: '0 0 10px', borderLeft: `3px solid ${C.signal}`, paddingLeft: 10 }}>
          <span style={{ color: C.faint, fontSize: 12 }}>{answer.status}</span><br />{answer.claim?.slice(0, 400)}
        </div>
      )}
      {err && <div style={{ color: C.bad, fontSize: 13 }}>{err}</div>}
      {!run && !err && <div style={{ color: C.faint, fontSize: 13 }}>starting…</div>}
      {run && <FindRun run={run} onRead={onRead} />}
    </div>
  );
}

export default function Console() {
  const [feed, setFeed] = useState(null);
  const [live, setLive] = useState(false);
  const [runId, setRunId] = useState(null);
  const [doc, setDoc] = useState(null);
  const [query, setQuery] = useState('');
  const [busy, setBusy] = useState(false);
  const [taskId, setTaskId] = useState(null);
  const [agentTaskId, setAgentTaskId] = useState(null);
  const [recentTasks, setRecentTasks] = useState([]);
  useEffect(() => {
    fetch('/api/desk/tasks').then(r => r.json()).then(d => Array.isArray(d) && setRecentTasks(d)).catch(() => {});
  }, [agentTaskId]);

  useEffect(() => {
    fetch('/api/desk/console/feed').then(r => r.json()).then(d => !d.error && setFeed(d)).catch(() => {});
    const es = new EventSource('/api/desk/console/feed/stream');
    es.addEventListener('feed', e => setFeed(JSON.parse(e.data)));
    es.onopen = () => setLive(true);
    es.onerror = () => setLive(false);
    return () => es.close();
  }, []);

  const run = useCallback(async (text, tool, args) => {
    setBusy(true);
    const r = await post('/api/desk/agents/runs', tool ? { text, tool, args } : { text }).catch(() => null);
    setBusy(false);
    if (r?.id) { setRunId(r.id); setDoc(null); setQuery(''); window.scrollTo({ top: 0, behavior: 'smooth' }); }
  }, []);

  const giveTask = useCallback(async text => {
    setBusy(true);
    const r = await post('/api/desk/tasks', { text }).catch(() => null);
    setBusy(false);
    if (r?.id) { setAgentTaskId(r.id); setDoc(null); setQuery(''); window.scrollTo({ top: 0, behavior: 'smooth' }); }
  }, []);

  const ask = useCallback(async (task, model) => {
    setBusy(true);
    const r = await post('/api/desk/primitive/tasks', model ? { task, model } : { task }).catch(() => null);
    setBusy(false);
    if (r?.id) { setTaskId(r.id); setDoc(null); setQuery(''); window.scrollTo({ top: 0, behavior: 'smooth' }); }
  }, []);

  const read = useCallback(async (kind, ref) => {
    const path = ['read', kind, ...ref.split('/')].map(encodeURIComponent).join('/');
    const d = await fetch(`/api/desk/console/${path}`).then(r => r.json()).catch(() => null);
    if (d && !d.error && !d.detail) setDoc(d);
  }, []);

  useEffect(() => {                       // links from the brief: ?task=<id>, ?read=<kind>/<ref>
    const q = new URLSearchParams(window.location.search);
    if (q.get('task')) setTaskId(q.get('task'));
    const r = q.get('read');
    if (r && r.includes('/')) read(r.split('/')[0], r.slice(r.indexOf('/') + 1));
  }, [read]);

  const open = item => (item.kind === 'run' ? setRunId(item.ref) : read(item.kind === 'draft' ? 'note' : item.kind, item.ref));

  return (
    <div style={{ minHeight: '100vh', background: C.ground, color: C.ink, fontFamily: sans }}>
      <Head>
        <title>Agent Smith</title>
        <meta name="robots" content="noindex" />
        <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
        <meta name="theme-color" content={C.ground} />
        <link rel="icon" href="/img/favicon.ico" />
      </Head>
      <style dangerouslySetInnerHTML={{ __html: CSS }} />

      <div style={{ maxWidth: 760, margin: '0 auto', padding: '18px 16px 80px' }}>
        {/* brand, then the pages as one row that scrolls sideways on a phone (44 px targets) */}
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center',
                      columnGap: 14, marginBottom: 10 }}>
          <div style={{ fontWeight: 700, letterSpacing: '0.02em', whiteSpace: 'nowrap' }}>
            <span style={{ color: live ? C.ok : C.warn }}>●</span> Agent Smith
          </div>
          <div style={{ display: 'flex', gap: 2, fontSize: 14, overflowX: 'auto', maxWidth: '100%',
                        WebkitOverflowScrolling: 'touch', scrollbarWidth: 'none' }}>
            {[['today', '/desk/brief'], ['plan', '/desk/plan'], ['inbox', '/desk/inbox'], ['work', '/desk/work'], ['forms', '/desk/forms'], ['repos', '/desk/forges'], ['runtime', '/desk/runtime'], ['keys', '/desk/keys']].map(([l, h]) => (
              <Link key={h} href={h} style={{ color: C.faint, textDecoration: 'none', display: 'inline-flex', alignItems: 'center',
                                              minHeight: 44, padding: '0 8px', whiteSpace: 'nowrap' }}>{l}</Link>
            ))}
          </div>
        </div>

        <CommandBar onRun={run} onSearch={setQuery} onAsk={ask} onTask={giveTask} busy={busy} />
        <NowNext feed={feed} />
        {agentTaskId && <AgentTaskPanel taskId={agentTaskId} onRead={read} onClose={() => setAgentTaskId(null)} />}
        <Brief version={feed?.version?.join('.')} />
        {recentTasks.length > 0 && (
          <div style={{ margin: '10px 0', fontSize: 13 }}>
            <div style={{ color: C.faint, fontSize: 12, marginBottom: 4 }}>Your tasks</div>
            {recentTasks.slice(0, 6).map(rt => (
              <div key={rt.id} onClick={() => setAgentTaskId(rt.id)} style={{ cursor: 'pointer', padding: '5px 0', display: 'flex', justifyContent: 'space-between', gap: 10, borderBottom: `1px solid ${C.line}` }}>
                <span style={{ color: rt.id === agentTaskId ? C.signal : C.soft, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{rt.text}</span>
                <span style={{ color: rt.status === 'failed' ? C.bad : C.faint, flexShrink: 0 }}>{rt.status}{rt.forms ? ` · ${rt.forms} form${rt.forms > 1 ? 's' : ''}` : ''}</span>
              </div>
            ))}
          </div>
        )}

        {query && <SearchResults q={query} onRead={read} onClose={() => setQuery('')} />}
        {taskId && <TaskPanel taskId={taskId} onRead={read} onClose={() => setTaskId(null)} />}
        {runId && <RunPanel runId={runId} onRead={read} />}

        <div style={{ marginTop: 12 }}>
          {!feed && <div style={{ color: C.faint, fontSize: 13 }}>loading…</div>}
          {feed?.items?.map(it => <FeedRow key={it.id} item={it} onOpen={open} selected={it.kind === 'run' && it.ref === runId} />)}
          {feed && !feed.items?.length && <div style={{ color: C.faint, fontSize: 13 }}>Nothing yet — say something above.</div>}
        </div>
      </div>

      <Reader doc={doc} onClose={() => setDoc(null)} onRead={read} onRun={run} />
    </div>
  );
}

Console.bare = true;   // no portfolio chrome over the controls (see pages/_app.js)
