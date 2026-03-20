const CACHE_NAME = 'finance-quiz-v3';
const ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './questions/module1_financial_statements.json',
  './questions/module2_financial_ratios.json',
  './questions/module3_valuation_theory.json',
  './questions/module4_valuation_models.json',
  './questions/module5_applied_exercises.json',
  './lessons/module1_lessons.json',
  './lessons/module2_lessons.json',
  './lessons/module3_lessons.json',
  './lessons/module4_lessons.json',
  './lessons/module5_lessons.json'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request).then(cached => {
      const fetchPromise = fetch(event.request).then(response => {
        if (response.ok) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        }
        return response;
      }).catch(() => cached);
      return cached || fetchPromise;
    })
  );
});
