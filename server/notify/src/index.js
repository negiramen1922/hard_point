// HARD POINT notification server (Cloudflare Worker + D1)
// The game schedules "tell this device at this time" (an upgrade finishing); a cron trigger runs every minute
// and sends a Web Push to every device whose time has come. The push carries no payload: the game's service
// worker already knows what finished (the game stores it there) and shows the notification itself.
// Secrets: VAPID_PRIVATE (the private key as a JWK JSON string). Vars: VAPID_PUBLIC, VAPID_SUBJECT, FB_PROJECT (Firebase project id: login).

const ORIGINS = ['https://negiramen1922.github.io'];
const MAPS = ['deadcity', 'desert', 'harbor'];
const NG = ['死ね', 'しね', 'ころす', '殺す', 'fuck', 'shit', 'nigger', 'ちんこ', 'まんこ', 'セックス', 'sex'];
const MAX_AHEAD = 3 * 24 * 3600 * 1000; // upgrades take at most 16 h; refuse anything further out

function cors(req) {
  const o = req.headers.get('Origin') || '';
  return {
    'Access-Control-Allow-Origin': ORIGINS.includes(o) || o.startsWith('http://localhost') ? o : ORIGINS[0],
    'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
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


const okPid = (p) => /^[A-Za-z0-9_-]{8,64}$/.test(p || '');
const envOf = (e) => (e === 'test' ? 'test' : 'prod');
const jstDay = () => new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
function cleanName(n) {
  n = String(n || '').replace(/[\u0000-\u001f<>&"'`]/g, '').replace(/\s+/g, ' ').trim().slice(0, 12);
  const low = n.toLowerCase();
  return !n || NG.some((w) => low.includes(w)) ? '' : n;
}
const cleanIcon = (i) => (/^(mk|bs):[a-z_]{2,24}$/.test(i || '') ? i : 'mk:atlas');
function cleanCfg(c) {
  try {
    const o = typeof c === 'string' ? JSON.parse(c) : c, t = (v) => String(v || '').replace(/[^a-z0-9_]/gi, '').slice(0, 16);
    return JSON.stringify({ V: String(o.V || '').replace(/[^0-9.]/g, '').slice(0, 12), B: t(o.B), G: t(o.G), A: t(o.A), P: t(o.P), W: (o.W || []).slice(0, 6).map(t), L: (o.L || []).slice(0, 8).map((x) => Math.max(1, Math.min(10, x | 0))) });
  } catch { return '{}'; }
}
async function body(req) { try { return await req.json(); } catch { return null; } }

// ---- account saves: the player logs in with Firebase Authentication; the game sends its Firebase ID token ----
// The token is an RS256 JWT signed by Google: check it against Google's public keys (cached as long as Google says).
let FBK = { keys: null, exp: 0 };
async function fbKeys(fresh) {
  if (!fresh && FBK.keys && Date.now() < FBK.exp) return FBK.keys;
  const r = await fetch('https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com');
  const j = await r.json(), m = /max-age=(\d+)/.exec(r.headers.get('Cache-Control') || '');
  FBK = { keys: j.keys || [], exp: Date.now() + Math.min(86400, m ? +m[1] : 3600) * 1000 };
  return FBK.keys;
}
const b64uBytes = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat((4 - (s.length % 4)) % 4)), (c) => c.charCodeAt(0));
const dec = new TextDecoder();
// returns the Firebase user id (uid) of a valid token, or null
async function fbUser(req, env) {
  const m = /^Bearer ([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)$/.exec(req.headers.get('Authorization') || '');
  if (!m) return null;
  let H, P;
  try { H = JSON.parse(dec.decode(b64uBytes(m[1]))); P = JSON.parse(dec.decode(b64uBytes(m[2]))); } catch { return null; }
  const now = Date.now() / 1000, proj = env.FB_PROJECT;
  if (H.alg !== 'RS256' || P.aud !== proj || P.iss !== 'https://securetoken.google.com/' + proj) return null;
  if (!(P.exp > now) || !(P.iat <= now + 300) || typeof P.sub !== 'string' || !P.sub || P.sub.length > 128) return null;
  let k = (await fbKeys()).find((x) => x.kid === H.kid);
  if (!k) k = (await fbKeys(true)).find((x) => x.kid === H.kid); // Google rotated its keys
  if (!k) return null;
  const key = await crypto.subtle.importKey('jwk', { kty: 'RSA', n: k.n, e: k.e, alg: 'RS256', ext: true }, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
  const ok = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64uBytes(m[3]), enc.encode(m[1] + '.' + m[2]));
  return ok ? P.sub : null;
}
const SAVE_MAX = 900000;
function cleanSum(s) { try { const t = JSON.stringify(typeof s === 'string' ? JSON.parse(s) : s || {}); return t.length < 2000 ? t : '{}'; } catch { return '{}'; } }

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

    // ---- ranking / players / kills / transfer ----
    if (url.pathname === '/profile' && req.method === 'POST') {
      const b = await body(req); if (!b || !okPid(b.pid)) return json(req, { error: 'bad request' }, 400);
      const name = cleanName(b.name); if (!name) return json(req, { error: 'bad name' }, 400);
      await env.DB.prepare('INSERT OR REPLACE INTO players (pid, name, icon, at) VALUES (?1, ?2, ?3, ?4)').bind(b.pid, name, cleanIcon(b.icon), Date.now()).run();
      return json(req, { ok: true, name });
    }
    if (url.pathname === '/run' && req.method === 'POST') {
      const b = await body(req); if (!b || !okPid(b.pid)) return json(req, { error: 'bad request' }, 400);
      const map = String(b.map), prog = b.prog | 0, dif = b.dif | 0, ms = Math.round(+b.ms);
      if (!MAPS.includes(map) || prog < 1 || prog > 3 || dif < 0 || dif > 6) return json(req, { error: 'bad request' }, 400);
      if (!(ms >= 40000 * prog && ms <= 7200000)) return json(req, { error: 'rejected' }, 400); // no stage can be cleared in under 40 s
      const E = envOf(b.env), old = await env.DB.prepare('SELECT prog, ms FROM runs WHERE env=?1 AND map=?2 AND dif=?3 AND pid=?4').bind(E, map, dif, b.pid).first();
      if (old && (old.prog > prog || (old.prog === prog && old.ms <= ms))) return json(req, { ok: true, updated: false });
      await env.DB.prepare('INSERT OR REPLACE INTO runs (env, map, dif, pid, prog, ms, cfg, at) VALUES (?1,?2,?3,?4,?5,?6,?7,?8)').bind(E, map, dif, b.pid, prog, ms, cleanCfg(b.cfg), Date.now()).run();
      return json(req, { ok: true, updated: true });
    }
    if (url.pathname === '/rank' && req.method === 'GET') {
      const E = envOf(url.searchParams.get('env')), map = url.searchParams.get('map'), dif = +url.searchParams.get('dif') | 0, pid = url.searchParams.get('pid') || '';
      if (!MAPS.includes(map)) return json(req, { error: 'bad request' }, 400);
      const { results } = await env.DB.prepare('SELECT r.prog, r.ms, r.cfg, r.pid, p.name, p.icon FROM runs r LEFT JOIN players p ON p.pid = r.pid WHERE r.env=?1 AND r.map=?2 AND r.dif=?3 ORDER BY r.prog DESC, r.ms ASC LIMIT 50').bind(E, map, dif).all();
      const list = (results || []).map((r, i) => ({ rank: i + 1, prog: r.prog, ms: r.ms, cfg: JSON.parse(r.cfg || '{}'), name: r.name || '名もなき傭兵', icon: r.icon || 'mk:atlas', me: r.pid === pid }));
      let mine = null;
      if (okPid(pid)) {
        const m = await env.DB.prepare('SELECT prog, ms, cfg FROM runs WHERE env=?1 AND map=?2 AND dif=?3 AND pid=?4').bind(E, map, dif, pid).first();
        if (m) { const c = await env.DB.prepare('SELECT count(*) AS n FROM runs WHERE env=?1 AND map=?2 AND dif=?3 AND (prog > ?4 OR (prog = ?4 AND ms < ?5))').bind(E, map, dif, m.prog, m.ms).first(); mine = { rank: c.n + 1, prog: m.prog, ms: m.ms, cfg: JSON.parse(m.cfg || '{}') }; }
      }
      const tot = await env.DB.prepare('SELECT count(*) AS n FROM runs WHERE env=?1 AND map=?2 AND dif=?3').bind(E, map, dif).first();
      return json(req, { list, mine, total: tot ? tot.n : 0 });
    }
    if (url.pathname === '/kills' && req.method === 'POST') {
      const b = await body(req); const n = Math.max(0, Math.min(5000, b && b.n | 0)); if (!b || !okPid(b.pid) || !n) return json(req, { error: 'bad request' }, 400);
      const E = envOf(b.env), d = jstDay();
      await env.DB.prepare('INSERT INTO kills (env, day, n) VALUES (?1, ?2, ?3) ON CONFLICT(env, day) DO UPDATE SET n = n + ?3').bind(E, d, n).run();
      return json(req, { ok: true });
    }
    if (url.pathname === '/kills' && req.method === 'GET') {
      const E = envOf(url.searchParams.get('env')), r = await env.DB.prepare('SELECT n FROM kills WHERE env=?1 AND day=?2').bind(E, jstDay()).first();
      return json(req, { day: jstDay(), n: r ? r.n : 0 });
    }
    // GET /save?env=test|prod  (Authorization: Bearer <Firebase ID token>) -> {at, data, sum}; at = 0 when nothing is saved yet
    // POST /save {env, data, sum, base, force}: base = the server's `at` this device last synced with. If the account was
    // saved from another device since then, nothing is written: 409 {conflict, at, sum} (the game asks which to keep).
    if (url.pathname === '/save') {
      const uid = await fbUser(req, env); if (!uid) return json(req, { error: 'auth' }, 401);
      if (req.method === 'GET') {
        const r = await env.DB.prepare('SELECT data, sum, at FROM saves WHERE uid=?1 AND env=?2').bind(uid, envOf(url.searchParams.get('env'))).first();
        return json(req, r ? { at: r.at, data: r.data, sum: JSON.parse(r.sum || '{}') } : { at: 0 });
      }
      if (req.method === 'POST') {
        const b = await body(req); if (!b || typeof b.data !== 'string' || b.data.length > SAVE_MAX) return json(req, { error: 'bad request' }, 400);
        const E = envOf(b.env), old = await env.DB.prepare('SELECT sum, at FROM saves WHERE uid=?1 AND env=?2').bind(uid, E).first();
        if (old && !b.force && old.at !== +b.base) return json(req, { conflict: true, at: old.at, sum: JSON.parse(old.sum || '{}') }, 409);
        const at = Math.max(Date.now(), old ? old.at + 1 : 0);
        await env.DB.prepare('INSERT OR REPLACE INTO saves (uid, env, data, sum, at) VALUES (?1, ?2, ?3, ?4, ?5)').bind(uid, E, b.data, cleanSum(b.sum), at).run();
        return json(req, { ok: true, at });
      }
    }
    if (url.pathname === '/xfer/new' && req.method === 'POST') {
      const b = await body(req); if (!b || typeof b.data !== 'string' || b.data.length > 400000) return json(req, { error: 'bad request' }, 400);
      const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', r = crypto.getRandomValues(new Uint8Array(12)); let code = ''; for (const x of r) code += A[x % A.length];
      await env.DB.prepare('INSERT INTO xfer (code, data, at) VALUES (?1, ?2, ?3)').bind(code, b.data, Date.now()).run();
      await env.DB.prepare('DELETE FROM xfer WHERE at < ?1').bind(Date.now() - 7 * 24 * 3600 * 1000).run();
      return json(req, { code });
    }
    if (url.pathname === '/xfer/use' && req.method === 'POST') {
      const b = await body(req); const code = String(b && b.code || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
      if (code.length !== 12) return json(req, { error: 'bad code' }, 400);
      const r = await env.DB.prepare('SELECT data FROM xfer WHERE code=?1').bind(code).first(); if (!r) return json(req, { error: 'not found' }, 404);
      await env.DB.prepare('DELETE FROM xfer WHERE code=?1').bind(code).run();
      return json(req, { data: r.data });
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
