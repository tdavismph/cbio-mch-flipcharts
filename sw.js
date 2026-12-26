// Service worker for the flipchart site: keeps every flipchart on the tablet, so that a lesson opens with no connection.
// It is switched on in two ways: by opening any page of this site, or by the MCH Register (same web address), if it is
// later set to register it while the tablet has a connection. Tablets connect about twice a month, so everything is stored at once.
// The stored copies are refreshed whenever the tablet is online; a version change is needed only if a file is renamed or added.
const VERSION = "mch-flipcharts-1";
const FILES = [
 "index.html",
 "lesson-a-your-work.html",
 "lesson-b-how-to-teach.html",
 "lesson-01-antenatal-care.html",
 "lesson-02-eating-tablets-net.html",
 "lesson-03-danger-signs-pregnancy.html",
 "lesson-04-birth-plan.html",
 "lesson-05-first-hour.html",
 "lesson-06-newborn-at-home.html",
 "lesson-07-danger-signs-after-birth.html",
 "lesson-08-only-breast-milk.html",
 "lesson-09-vaccines-on-time.html",
 "lesson-10-spacing-pregnancy.html",
 "lesson-11-cough-breathing-fever.html",
 "lesson-12-diarrhea-ors-zinc.html",
 "lesson-13-clean-hands-safe-water.html",
 "lesson-14-first-foods.html",
 "lesson-15-many-foods.html",
 "lesson-16-latrine-child-stool.html",
 "lesson-17-vitamin-a-deworming.html"
];

// Fetch and store one file; a file that fails is left for the next time, so one slow download does not lose the rest.
const store = (c, f) => fetch(new Request(f, { cache: "no-cache" })).then(r => r.ok ? c.put(f, r) : null).catch(() => null);
const storeAll = () => caches.open(VERSION).then(c => FILES.reduce((p, f) => p.then(() => store(c, f)), Promise.resolve()));

self.addEventListener("install", e => { e.waitUntil(storeAll().then(() => self.skipWaiting())); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith("mch-flipcharts-") && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
// The Register asks for a refresh each time it finds a connection.
self.addEventListener("message", e => { if (e.data === "refresh") e.waitUntil(storeAll()); });
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const u = new URL(req.url), scope = new URL(self.registration.scope);
  if (u.origin !== scope.origin || !u.pathname.startsWith(scope.pathname) || u.pathname.includes("/review/")) return;
  const key = u.pathname.endsWith("/") ? "index.html" : u.pathname.slice(scope.pathname.length);
  // Network first, so that a corrected flipchart arrives when there is a connection; the stored copy when there is none.
  e.respondWith(caches.open(VERSION).then(c =>
    fetch(req).then(res => { if (res.ok) c.put(key, res.clone()); return res; })
      .catch(() => c.match(key).then(hit => hit || new Response("<p style='font:18px sans-serif;padding:24px'>This flipchart is not stored on this tablet yet. Open it once with a connection to the internet.</p>", { status: 503, headers: { "Content-Type": "text/html" } })))));
});
