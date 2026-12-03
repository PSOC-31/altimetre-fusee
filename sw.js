// Service worker : l'application fonctionne sans réseau sur le terrain.
// - Fichiers de l'application : servis depuis le cache, mis à jour en arrière-plan.
//   Quand une nouvelle VERSION s'installe, la page ouverte propose de recharger.
// - Polices Google (Outfit, Lora) : gardées en cache après la première visite en ligne.
// Changer VERSION pour forcer le renouvellement complet du cache.
// Les firmwares sont aussi enregistrés à l'installation : la mise à jour d'une carte fonctionne sans réseau.
// (À chaque nouveau firmware : mettre à jour la liste ci-dessous si les noms changent, et VERSION.)
const VERSION = "altimetre-v9";
const FIRMWARES = ["ultimate", "ttgo-n8"].flatMap((c) =>
  ["bootloader.bin", "partitions.bin", "boot_app0.bin", "application.bin"].map((f) => `./firmwares/${c}/${f}`));
const APP = [
  "./",
  "./altimetre.html",
  "./manifest.webmanifest",
  "./firmwares/firmwares.json",
  ...FIRMWARES,
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-512.png",
  "./icons/apple-touch-icon.png",
  "./icons/favicon-32.png",
];

self.addEventListener("install", (e) => {
  // cache: "reload" : télécharge depuis le serveur, sans reprendre une copie du cache HTTP du navigateur
  // (GitHub Pages la garde 10 min : le nouveau cache aurait pu recevoir l'ancienne version de l'application)
  e.waitUntil(caches.open(VERSION)
    .then((c) => c.addAll(APP.map((u) => new Request(u, { cache: "reload" }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  const sameOrigin = url.origin === self.location.origin;
  const isFont = url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com";
  if (!sameOrigin && !isFont) return;

  // cache d'abord, puis mise à jour en arrière-plan (« stale-while-revalidate »)
  e.respondWith(
    caches.open(VERSION).then(async (cache) => {
      const cached = await cache.match(req, { ignoreSearch: sameOrigin });
      // fichiers de l'application : revalidés auprès du serveur (cache HTTP ignoré s'il a changé)
      const network = fetch(sameOrigin ? new Request(req.url, { cache: "no-cache", credentials: "same-origin" }) : req)
        .then((res) => { if (res && (res.ok || res.type === "opaque")) cache.put(req, res.clone()); return res; })
        .catch(() => null);
      if (cached) { e.waitUntil(network); return cached; }
      const res = await network;
      return res || new Response("Hors ligne", { status: 503, headers: { "Content-Type": "text/plain; charset=utf-8" } });
    })
  );
});
