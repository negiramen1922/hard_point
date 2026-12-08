// HARD POINT service worker
// 更新を配信するときは VERSION を上げてください（古いキャッシュが破棄されます）
const VERSION = 'hp-v11';
// 本番(/hard_point/)とテスト版(/hard_point/test/)は同じドメインなので、キャッシュ名に置き場所を含めて混ざらないようにする
const SCOPE = new URL(self.registration.scope).pathname;
const CACHE = VERSION + '@' + SCOPE;
const CORE = [
  './',
  './index.html',
  './vendor/three.min.js',
  './manifest.webmanifest',
  './icon-512.png',
  './icon-192.png'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => (k.endsWith('@' + SCOPE) || !k.includes('@')) && k !== CACHE && !k.startsWith('hpn@')).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // テスト版(test/以下)は本番の service worker では扱わない
  if (url.origin === location.origin && url.pathname.startsWith(SCOPE) && url.pathname.slice(SCOPE.length).startsWith('test/')) return;
  // 紹介ページ(about/以下)もゲームではないので扱わない（ページを開いたときに index.html のキャッシュを紹介ページで上書きしないように）
  if (url.origin === location.origin && url.pathname.startsWith(SCOPE) && url.pathname.slice(SCOPE.length).startsWith('about/')) return;

  // ゲーム本体(HTML)はネット優先 → 最新版をすぐ反映、オフライン時はキャッシュ
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req)
        .then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(new URL('./index.html', self.registration.scope).href, c)); return r; })
        .catch(() => caches.match(new URL('./index.html', self.registration.scope).href))
    );
    return;
  }

  // お知らせ(news.json)はネット優先 → 追加したらすぐ届く、オフライン時はキャッシュ
  if (url.origin === location.origin && url.pathname.endsWith('/news.json')) {
    e.respondWith(
      fetch(req, { cache: 'no-store' })
        .then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(req, c)); return r; })
        .catch(() => caches.match(req, { cacheName: CACHE }))
    );
    return;
  }

  // それ以外（three.js・アイコン・Googleフォント）はキャッシュ優先
  if (url.origin === location.origin || url.hostname.endsWith('gstatic.com') || url.hostname.endsWith('googleapis.com')) {
    e.respondWith(
      caches.match(req, { cacheName: CACHE }).then(hit => hit || fetch(req).then(r => {
        if (r.ok || r.type === 'opaque') { const c = r.clone(); caches.open(CACHE).then(async x => {
          // models/・tex/ は ?v=<中身のハッシュ> 付き：新しい版を入れるとき、同じファイルの古い版をキャッシュから消す（端末の容量を食わないように）
          if (url.search && /\/(models|tex)\//.test(url.pathname)) for (const k of await x.keys()) { const u = new URL(k.url); if (u.pathname === url.pathname && u.search !== url.search) x.delete(k); }
          x.put(req, c);
        }); }
        return r;
      }))
    );
  }
});

// 強化完了の通知：サーバー(hardpoint-notify)から中身なしのプッシュが届いたら、ゲームが覚えさせておいた内容で表示する
self.addEventListener('push', e => {
  e.waitUntil((async () => {
    let title = '強化が完了しました', body = 'HARD POINT';
    try {
      const c = await caches.open('hpn@' + SCOPE), r = await c.match('lvq');
      if (r) { const d = await r.json(); if (d.name) { title = d.name + ' の強化が完了しました'; body = 'Lv.' + d.lv + ' になりました'; } }
    } catch (err) {}
    await self.registration.showNotification(title, { body, icon: 'icon-192.png', badge: 'icon-192.png', tag: 'hp-lv' });
  })());
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
    for (const c of list) if (c.url.startsWith(self.registration.scope) && 'focus' in c) return c.focus();
    return self.clients.openWindow(self.registration.scope);
  }));
});
