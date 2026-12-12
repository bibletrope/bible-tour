const CACHE = 'brp2027-v5';
const ASSETS = [
    './',
    './index.html',
    './home.html',
    './styles.css',
    './app.js',
    './manifest.webmanifest',
    './assets/splash-bg.svg',
    './icons/icon.svg',
    './weeks/week-01.html',
    './weeks/week-02.html',
    './weeks/week-03.html',
    './weeks/week-04.html',
    './weeks/week-05.html',
    './weeks/week-06.html',
    './weeks/week-07.html',
    './weeks/week-08.html',
    './weeks/week-09.html',
    './weeks/week-10.html',
    './weeks/week-11.html',
    './weeks/week-12.html',
    './weeks/week-13.html',
    './weeks/week-14.html',
    './weeks/week-15.html',
    './weeks/week-16.html',
    './weeks/week-17.html',
    './weeks/week-18.html',
    './weeks/week-19.html',
    './weeks/week-20.html',
    './weeks/week-21.html',
    './weeks/week-22.html',
    './weeks/week-23.html',
    './weeks/week-24.html',
    './weeks/week-25.html',
    './weeks/week-26.html',
    './weeks/week-27.html',
    './weeks/week-28.html',
    './weeks/week-29.html',
    './weeks/week-30.html',
    './weeks/week-31.html',
    './weeks/week-32.html',
    './weeks/week-33.html',
    './weeks/week-34.html',
    './weeks/week-35.html'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request).then((response) => {
      const copy = response.clone();
      caches.open(CACHE).then((cache) => cache.put(event.request, copy));
      return response;
    }).catch(() => caches.match('./index.html')))
  );
});
