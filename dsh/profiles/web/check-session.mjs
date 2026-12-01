// Call via Playwright: page.evaluate(checkSession, { historyId, cwd, blankId }).
// One blank health-check session can be created or reused; no prompts or model calls.
export async function checkSession({ historyId, cwd, blankId, preset = 'standard' }) {
  if (!window.__DSH_BOOT__ || !historyId || !cwd || !blankId || historyId === blankId) {
    throw new Error('Provide an authenticated DSH page, an ordinary historical session, and a distinct test ID and working directory');
  }
  async function rpc(method, args) {
    const rpcId = crypto.randomUUID();
    const response = await fetch('/api/' + method, {
      method: 'POST', credentials: 'same-origin', redirect: 'error',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ type: 'client-request', method, rpcId, payload: { args } }),
    });
    if (!response.ok) throw new Error(`${method}: HTTP ${response.status}`);
    const body = await response.json();
    if (body.rpcId !== rpcId || !body.result?.ok) throw new Error(`${method}: ${body.result?.error?.code ?? 'invalid reply'}`);
    return body.result.value;
  }
  const history = await rpc('session/events', { request: { address: { kind: 'session', sessionId: historyId }, maxMessages: 1 } });
  if (!history.records?.length) throw new Error('No historical events returned');
  const created = await rpc('session/create', { request: { cwd, agentPreset: preset, sessionId: blankId } });
  if (created.agentPreset !== preset || created.sessionId !== blankId) throw new Error('Unexpected session or preset; reserve a fresh test ID');
  const state = await rpc('session/state', { request: { sessionId: created.sessionId } });
  if (state.running !== false) throw new Error('Health-check session not idle');
  return { preset, historyRecords: history.records.length, sessionReady: true };
}
