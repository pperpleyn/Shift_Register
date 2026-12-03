/* Shared helpers. Guest progress lives in this browser's Local Storage. */
window.CAI = (() => {
  const KEY = 'cai_guest_v1';

  const load = () => {
    try {
      const d = JSON.parse(localStorage.getItem(KEY));
      return d && d.sections ? d : { sections: {} };
    } catch { return { sections: {} }; }
  };
  const save = d => { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch {} };
  const clear = () => { try { localStorage.removeItem(KEY); } catch {} };

  const record = (sid, score, total, passMark) => {
    const d = load();
    const s = d.sections[sid] || { best: 0, last: 0, attempts: 0, completed: false, history: [] };
    s.best = Math.max(s.best, score);
    s.last = score;
    s.attempts += 1;
    s.completed = s.completed || score >= passMark;
    s.history.push({ score, total, at: new Date().toISOString() });
    s.history = s.history.slice(-20);
    d.sections[sid] = s;
    save(d);
    return s;
  };

  const csrf = () => document.querySelector('meta[name="csrf-token"]').content;

  const post = async (url, body) => {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf() },
      body: JSON.stringify(body),
    });
    const json = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(json.error || 'Something went wrong. Please try again.');
    return json;
  };

  return { load, save, clear, record, csrf, post };
})();
