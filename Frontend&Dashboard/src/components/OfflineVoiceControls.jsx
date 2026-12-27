import { useCallback, useEffect, useRef, useState } from 'react';
import { API_BASE_URL, AMBULANCE_ID } from '../constants/config';

const languages = [['tamil', 'Tamil'], ['english', 'English'], ['hindi', 'Hindi']];

export default function OfflineVoiceControls({ junctionId, enabled }) {
  const [status, setStatus] = useState('');
  const resource = useRef({ generation: 0 });
  const cancel = useCallback(() => {
    const r = resource.current;
    r.generation += 1;
    r.controller?.abort();
    if (r.audio) { r.audio.pause(); r.audio = null; }
    if (r.url) { URL.revokeObjectURL(r.url); r.url = null; }
  }, []);
  useEffect(() => {
    cancel();
    setStatus('');
    return cancel;
  }, [junctionId, enabled, cancel]);

  const play = async (language, label) => {
    cancel();
    const r = resource.current;
    const generation = r.generation;
    r.controller = new AbortController();
    setStatus(`Preparing ${label} voice...`);
    try {
      const res = await fetch(`${API_BASE_URL}/offline-advisory/${encodeURIComponent(AMBULANCE_ID)}/${encodeURIComponent(junctionId)}/${language}`, { signal: r.controller.signal });
      if (!res.ok) throw new Error('Voice unavailable');
      const blob = await res.blob();
      if (generation !== r.generation) return;
      if (blob.type !== 'audio/wav' || blob.size <= 44) throw new Error('Invalid audio');
      r.url = URL.createObjectURL(blob);
      r.audio = new Audio(r.url);
      r.audio.onended = () => { if (generation === r.generation) { cancel(); setStatus(`${label} voice completed`); } };
      r.audio.onerror = () => { if (generation === r.generation) { cancel(); setStatus('Voice unavailable; use text'); } };
      await r.audio.play();
      if (generation === r.generation) setStatus(`Playing ${label} voice`);
    } catch (error) {
      if (generation === r.generation) { cancel(); setStatus('Voice unavailable; use text or try again'); }
    }
  };
  if (!enabled || !junctionId) return null;
  return <div className="mb-3" style={{ color: '#e2e8f0' }}>
    <div style={{ fontSize: 11, marginBottom: 6 }}>OFFLINE SYNTHETIC VOICE · Current simulated advisory</div>
    <div className="demo-actions" aria-label="Offline advisory voice">
      {languages.map(([code, label]) => <button key={code} onClick={() => play(code, label)}>Speak {label}</button>)}
      <button onClick={() => { cancel(); setStatus('Voice stopped'); }}>Stop voice</button>
    </div>
    <div role="status" style={{ fontSize: 11, marginTop: 6 }}>{status}</div>
  </div>;
}
