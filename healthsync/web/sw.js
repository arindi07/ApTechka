const CACHE_NAME = 'aptechka-v1';
const urlsToCache = [
    './',
    './index.html',
    './manifest.json'
];

// Устанавливаем кеш
self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => {
                console.log('Cache открыт');
                return cache.addAll(urlsToCache);
            })
    );
});

// Активируем и очищаем старый кеш
self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => {
                    if (cacheName !== CACHE_NAME) {
                        console.log('Удаляем старый кеш:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
});

// Перехватываем запросы
self.addEventListener('fetch', event => {
    const url = new URL(event.request.url);

    // НЕ перехватываем API запросы (отдаём их напрямую)
    if (url.pathname.startsWith('/api/')) {
        event.respondWith(fetch(event.request));
        return;
    }

    // Для статических файлов используем кеш
    event.respondWith(
        caches.match(event.request)
            .then(response => {
                if (response) {
                    return response;
                }
                return fetch(event.request).then(response => {
                    // Кешируем только успешные ответы
                    if (!response || response.status !== 200) {
                        return response;
                    }
                    const responseClone = response.clone();
                    caches.open(CACHE_NAME).then(cache => {
                        cache.put(event.request, responseClone);
                    });
                    return response;
                });
            })
    );
});