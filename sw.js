/* ImgsCompressor service worker: offline app shell.
   Paths are resolved against the registration scope, so the same file
   works at a domain root and under a subpath such as GitHub Pages
   (/imgscompressor/). Bump CACHE_VERSION when the shell changes. */
"use strict";

var CACHE_VERSION = "imgscompressor-v5";
var SCOPE = self.registration.scope;

var PRECACHE_PATHS = [
  "./",
  "./compress-image-to-10kb/",
  "./compress-image-to-20kb/",
  "./compress-image-to-25kb/",
  "./compress-image-to-30kb/",
  "./compress-image-to-50kb/",
  "./compress-image-to-100kb/",
  "./compress-image-to-200kb/",
  "./passport-photo-size/",
  "./signature-resize/",
  "./about/",
  "./contact/",
  "./privacy/",
  "./terms/",
  "./assets/app.css",
  "./assets/app.js",
  "./assets/favicon.svg",
  "./assets/icon-192.png",
  "./assets/icon-512.png",
  "./assets/apple-touch-icon.png",
  "./site.webmanifest",
  "./og-image.png"
];

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE_VERSION).then(function (cache) {
      return Promise.allSettled(
        PRECACHE_PATHS.map(function (path) {
          return cache.add(new URL(path, SCOPE).toString());
        })
      );
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(
        keys.filter(function (key) { return key !== CACHE_VERSION; })
          .map(function (key) { return caches.delete(key); })
      );
    }).then(function () {
      return self.clients.claim();
    })
  );
});

self.addEventListener("fetch", function (event) {
  var request = event.request;
  if (request.method !== "GET") return;
  var url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.indexOf("/preview/") !== -1) return;

  if (request.mode === "navigate") {
    // Network-first for pages so new deploys show up, cache as offline fallback.
    event.respondWith(
      fetch(request).then(function (response) {
        var copy = response.clone();
        caches.open(CACHE_VERSION).then(function (cache) {
          cache.put(request, copy);
        });
        return response;
      }).catch(function () {
        return caches.match(request, { ignoreSearch: true }).then(function (cached) {
          return cached || caches.match(new URL("./", SCOPE).toString());
        });
      })
    );
    return;
  }

  // Cache-first with background refresh for static assets.
  event.respondWith(
    caches.match(request, { ignoreSearch: true }).then(function (cached) {
      var network = fetch(request).then(function (response) {
        if (response && response.ok) {
          var copy = response.clone();
          caches.open(CACHE_VERSION).then(function (cache) {
            cache.put(request, copy);
          });
        }
        return response;
      }).catch(function () {
        return cached;
      });
      return cached || network;
    })
  );
});
