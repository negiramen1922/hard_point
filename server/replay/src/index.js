// HARD POINT replay server (Cloudflare Worker + KV)
// The game uploads a finished replay file (.hpr, gzip) and gets a short id back; anyone with the URL can watch it for 30 days.
// Files expire on their own (KV expirationTtl). Nothing lists the replays: only someone who knows the id can fetch one.
//   POST /r        body = the .hpr bytes        -> {id, exp}
//   GET  /r/<id>   -> the .hpr bytes (404 once expired)

const ORIGINS = ['https://negiramen1922.github.io'];
const TTL = 30 * 24 * 3600;          // 30 days
const MAX = 8 * 1024 * 1024;         // a long battle is a few MB at most
const PER_HOUR = 20;                 // uploads per IP per hour
const ID_CH = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789';

function cors(req) {
  const o = req.headers.get('Origin') || '';
  return {
    'Access-Control-Allow-Origin': ORIGINS.includes(o) || o.startsWith('http://localhost') ? o : ORIGINS[0],
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Expose-Headers': 'X-Expires',
    'Vary': 'Origin',
  };
}
const json = (req, body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', ...cors(req) } });

function newId() {
  const b = crypto.getRandomValues(new Uint8Array(10));
  let s = '';
  for (const x of b) s += ID_CH[x % ID_CH.length];
  return s;
}

async function upload(req, env) {
  const ip = req.headers.get('CF-Connecting-IP') || 'x';
  const rk = 'rate:' + ip + ':' + Math.floor(Date.now() / 3600000);
  const n = +(await env.REPLAYS.get(rk)) || 0;
  if (n >= PER_HOUR) return json(req, { error: 'too_many' }, 429);
  const len = +(req.headers.get('Content-Length') || 0);
  if (len > MAX) return json(req, { error: 'too_big' }, 413);
  const buf = await req.arrayBuffer();
  if (buf.byteLength < 64 || buf.byteLength > MAX) return json(req, { error: 'bad_size' }, 413);
  const h = new Uint8Array(buf, 0, 2);
  if (h[0] !== 0x1f || h[1] !== 0x8b) return json(req, { error: 'not_replay' }, 400); // .hpr files are gzip
  let id = newId();
  for (let i = 0; i < 3 && (await env.REPLAYS.get('r:' + id, { type: 'stream' })); i++) id = newId();
  const exp = Date.now() + TTL * 1000;
  await env.REPLAYS.put('r:' + id, buf, { expirationTtl: TTL, metadata: { exp, size: buf.byteLength } });
  await env.REPLAYS.put(rk, String(n + 1), { expirationTtl: 3700 });
  return json(req, { id, exp });
}

async function fetchReplay(req, env, id) {
  if (!/^[A-Za-z0-9]{6,16}$/.test(id)) return json(req, { error: 'not_found' }, 404);
  const r = await env.REPLAYS.getWithMetadata('r:' + id, { type: 'arrayBuffer' });
  if (!r.value) return json(req, { error: 'not_found' }, 404);
  return new Response(r.value, {
    headers: {
      'Content-Type': 'application/octet-stream',
      'Cache-Control': 'public, max-age=3600',
      'X-Expires': String((r.metadata && r.metadata.exp) || ''),
      ...cors(req),
    },
  });
}

export default {
  async fetch(req, env) {
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(req) });
    const u = new URL(req.url);
    try {
      if (u.pathname === '/r' && req.method === 'POST') return await upload(req, env);
      const m = u.pathname.match(/^\/r\/([^/]+)$/);
      if (m && req.method === 'GET') return await fetchReplay(req, env, m[1]);
      return json(req, { error: 'not_found' }, 404);
    } catch (e) {
      return json(req, { error: 'server' }, 500);
    }
  },
};
