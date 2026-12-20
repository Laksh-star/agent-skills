// fetch_recorder.js — paste into the live app's page (DevTools console or the
// agent's page-script tool) BEFORE clicking through the demo.
// Records every fetch() as {m, u, b, s, t}: method, absolute URL, request body,
// status, response text. Read-only: it changes nothing the app sends.
//
// Export afterwards:
//   copy(JSON.stringify(window.__rec))          // DevTools: copies the log
//   window.__recExport(60000)                   // returns base64 chunks wrapped
//                                               // as PART<i>...END<i> for tools
//                                               // with a result-size limit
// Save the joined, decoded JSON as api_log.json for replay_harness.py.
(() => {
  if (window.__rec) return 'recorder already installed';
  window.__rec = [];
  const orig = window.fetch.bind(window);
  window.fetch = async (input, init = {}) => {
    const url = new URL(typeof input === 'string' ? input : input.url, location.href).href;
    const method = (init.method || (input && input.method) || 'GET').toUpperCase();
    const body = typeof init.body === 'string' ? init.body : null;
    const res = await orig(input, init);
    try {
      const text = await res.clone().text();
      window.__rec.push({ m: method, u: url, b: body, s: res.status, t: text });
    } catch (e) { /* streaming or opaque responses are skipped */ }
    return res;
  };
  window.__recExport = (size = 60000) => {
    const b64 = btoa(unescape(encodeURIComponent(JSON.stringify(window.__rec))));
    const parts = [];
    for (let i = 0; i * size < b64.length; i++) {
      parts.push('PART' + i + b64.slice(i * size, (i + 1) * size) + 'END' + i);
    }
    return { count: parts.length, parts };
  };
  return 'recorder installed';
})();
