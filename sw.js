// Uygulama kabuğunu saklar; indirilen ses dosyalarını internetsiz çalar.
const ON = 'hatim-dinle-3';
const SES = 'hatim-ses-1';
const DOSYALAR = ['./', './index.html', './manifest.webmanifest', './ikon-192.png', './ikon-512.png', './metin.json', './fontlar/amiri-quran.woff2'];
self.addEventListener('install', e => { e.waitUntil(caches.open(ON).then(c => c.addAll(DOSYALAR))); self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== ON && x !== SES).map(x => caches.delete(x)))));
  self.clients.claim();
});
async function parcaCevap(istek, kayit) {
  const aralik = istek.headers.get('range');
  if (!aralik) return kayit;
  const blob = await kayit.blob();
  const m = /bytes=(\d*)-(\d*)/.exec(aralik) || [];
  let bas = m[1] ? +m[1] : 0, son = m[2] ? +m[2] : blob.size - 1;
  if (!m[1] && m[2]) { bas = Math.max(0, blob.size - +m[2]); son = blob.size - 1; }
  son = Math.min(son, blob.size - 1);
  if (bas >= blob.size || bas > son) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${blob.size}` } });
  const parca = blob.slice(bas, son + 1);
  return new Response(parca, { status: 206, statusText: 'Partial Content', headers: {
    'Content-Type': 'audio/mpeg', 'Content-Range': `bytes ${bas}-${son}/${blob.size}`,
    'Content-Length': String(parca.size), 'Accept-Ranges': 'bytes' } });
}
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  if (u.hostname === 'download.quranicaudio.com') {
    e.respondWith((async () => {
      const kayit = await (await caches.open(SES)).match(u.origin + u.pathname, { ignoreSearch: true, ignoreVary: true });
      return kayit ? parcaCevap(e.request, kayit) : fetch(e.request);
    })());
    return;
  }
  if (u.origin !== location.origin) return;
  e.respondWith(
    fetch(e.request)
      .then(r => { const k = r.clone(); caches.open(ON).then(c => c.put(e.request, k)); return r; })
      .catch(() => caches.match(e.request).then(r => r || caches.match('./index.html')))
  );
});
