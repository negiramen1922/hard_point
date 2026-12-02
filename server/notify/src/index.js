// HARD POINT notification server (Cloudflare Worker + D1)
// The game schedules "tell this device at this time" (an upgrade finishing); a cron trigger runs every minute
// and sends a Web Push to every device whose time has come. The push carries no payload: the game's service
// worker already knows what finished (the game stores it there) and shows the notification itself.
// Secrets: VAPID_PRIVATE (the private key as a JWK JSON string). Vars: VAPID_PUBLIC, VAPID_SUBJECT.

const ORIGINS = ['https://negiramen1922.github.io'];
const MAX_AHEAD = 3 * 24 * 3600 * 1000; // upgrades take at most 16 h; refuse anything further out

function cors(req) {
  const o = req.headers.get('Origin') || '';
  return {
    'Access-Control-Allow-Origin': ORIGINS.includes(o) || o.startsWith('http://localhost') ? o : ORIGINS[0],
    'Access-Control-Allow-Methods': 'POST, DELETE, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Vary': 'Origin',
  };
}
const json = (req, body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', ...cors(req) } });

const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const enc = new TextEncoder();

// VAPID: an ES256-signed JWT for the push service's origin (WebCrypto returns the raw r||s signature JWS wants)
async function vapidAuth(env, endpoint) {
  const aud = new URL(endpoint).origin;
  const head = b64u(enc.encode(JSON.stringify({ typ: 'JWT', alg: 'ES256' })));
  const body = b64u(enc.encode(JSON.stringify({ aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: env.VAPID_SUBJECT })));
  const key = await crypto.subtle.importKey('jwk', JSON.parse(env.VAPID_PRIVATE), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, enc.encode(head + '.' + body));
  return `vapid t=${head}.${body}.${b64u(sig)}, k=${env.VAPID_PUBLIC}`;
}

async function sendPush(env, sub) {
  const r = await fetch(sub.endpoint, { method: 'POST', headers: { Authorization: await vapidAuth(env, sub.endpoint), TTL: '86400', Urgency: 'normal', 'Content-Length': '0' } });
  return r.status;
}

function validSub(s) {
  try { const u = new URL(s.endpoint); return u.protocol === 'https:' && s.endpoint.length < 1000; } catch { return false; }
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(req) });
    if (url.pathname === '/health') return json(req, { ok: true });
    if (url.pathname === '/tick') return json(req, await runDue(env));
    // POST /notify {id, at, sub}: schedule (replaces an earlier one with the same id)
    if (url.pathname === '/notify' && req.method === 'POST') {
      let b; try { b = await req.json(); } catch { return json(req, { error: 'bad json' }, 400); }
      const id = String(b.id || ''), at = Number(b.at), sub = b.sub;
      if (!/^[A-Za-z0-9_-]{8,64}$/.test(id) || !Number.isFinite(at) || !sub || !validSub(sub)) return json(req, { error: 'bad request' }, 400);
      if (at > Date.now() + MAX_AHEAD) return json(req, { error: 'too far' }, 400);
      await env.DB.prepare('INSERT OR REPLACE INTO notif (id, at, sub) VALUES (?1, ?2, ?3)').bind(id, Math.floor(at), JSON.stringify({ endpoint: sub.endpoint })).run();
      return json(req, { ok: true });
    }
    // DELETE /notify?id=...: cancel (the upgrade was finished early with shards)
    if (url.pathname === '/notify' && req.method === 'DELETE') {
      const id = url.searchParams.get('id') || '';
      if (!/^[A-Za-z0-9_-]{8,64}$/.test(id)) return json(req, { error: 'bad request' }, 400);
      await env.DB.prepare('DELETE FROM notif WHERE id = ?1').bind(id).run();
      return json(req, { ok: true });
    }
    return json(req, { error: 'not found' }, 404);
  },

  async scheduled(event, env) { await runDue(env); },
};

// send every due notification (also callable as GET /tick to check the job by hand)
async function runDue(env) {
    const now = Date.now(), out = { sent: 0, errors: [] };
    const { results } = await env.DB.prepare('SELECT id, sub FROM notif WHERE at <= ?1 LIMIT 200').bind(now).all();
    for (const r of results || []) {
      try { const st = await sendPush(env, JSON.parse(r.sub)); out.sent++; out.last = st; } catch (e) { out.errors.push(String(e).slice(0, 200)); }
      await env.DB.prepare('DELETE FROM notif WHERE id = ?1').bind(r.id).run();
    }
    // anything stuck for more than a day is dropped
    await env.DB.prepare('DELETE FROM notif WHERE at < ?1').bind(now - 24 * 3600 * 1000).run();
    return out;
}
