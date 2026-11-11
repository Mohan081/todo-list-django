
const CACHE_NAME = "my-tasks-v1";

const OFFLINE_PAGE = "/static/todo/offline.html";

// Install service worker
self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            return cache.add(OFFLINE_PAGE);
        })
    );

    self.skipWaiting();
});

// Activate service worker
self.addEventListener("activate", (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter((name) => name !== CACHE_NAME)
                    .map((name) => caches.delete(name))
            );
        })
    );

    self.clients.claim();
});

// Handle network requests
self.addEventListener("fetch", (event) => {
    const request = event.request;

    // Only handle GET requests from this website
    if (request.method !== "GET") return;

    const url = new URL(request.url);

    if (url.origin !== self.location.origin) return;

    // Navigation: network first, offline page as fallback
    if (request.mode === "navigate") {
        event.respondWith(
            fetch(request).catch(async () => {
                return await caches.match(OFFLINE_PAGE);
            })
        );
        return;
    }

    // Static assets: cache first
    if (url.pathname.startsWith("/static/")) {
        event.respondWith(
            caches.match(request).then(async (cachedResponse) => {
                if (cachedResponse) return cachedResponse;

                try {
                    const response = await fetch(request);

                    if (response.ok) {
                        const cache = await caches.open(CACHE_NAME);
                        cache.put(request, response.clone());
                    }

                    return response;
                } catch (error) {
                    return Response.error();
                }
            })
        );
    }
});
