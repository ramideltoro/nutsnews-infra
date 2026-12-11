const STANDBYS = [
  { origin: "https://nutsnews-standby.netlify.app", target: "netlify-production" },
  { origin: "https://nutsnews.vercel.app", target: "vercel-production" },
];
const PUBLIC_HOSTS = new Set(["nutsnews.com", "www.nutsnews.com"]);
const PUBLIC_PAGES = new Set([
  "/", "/about", "/apps", "/contact", "/privacy", "/readyz", "/healthz",
  "/robots.txt", "/sitemap.xml", "/sitemap-index.xml", "/about/sitemap.xml", "/favicon.ico",
  "/icon.png", "/apple-icon.png", "/opengraph-image", "/privacy/android", "/privacy/ios", "/saved",
]);
const PUBLIC_API = new Set(["/api/articles", "/api/home-feed", "/api/runtime-config", "/api/search"]);
const READINESS_TIMEOUT_MS = 3500;
const ORIGIN_TIMEOUT_MS = 6000;
const HEALTH_CACHE_MS = 10000;

function canFailOver(request, pathname) {
  return ["GET", "HEAD"].includes(request.method) &&
    (PUBLIC_PAGES.has(pathname) || PUBLIC_API.has(pathname) ||
      pathname.startsWith("/articles/") || pathname.startsWith("/api/articles/") ||
      pathname.startsWith("/_next/static/") || pathname === "/_next/image");
}

function providerUnavailable(response) {
  return response.status >= 500 || [402, 421, 429].includes(response.status);
}

function requestStandby(request, readerUrl, standby) {
  const standbyUrl = new URL(standby.origin);
  standbyUrl.pathname = readerUrl.pathname;
  standbyUrl.search = readerUrl.search;
  const headers = new Headers();
  for (const name of [
    "accept", "accept-language", "range", "rsc", "next-router-state-tree",
    "next-router-prefetch", "next-router-segment-prefetch", "next-url",
  ]) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  return new Request(standbyUrl, { method: request.method, headers, redirect: "manual" });
}

function standbyResponse(response, readerUrl, standby, preview) {
  const headers = new Headers(response.headers);
  headers.delete("set-cookie");
  headers.set("X-NutsNews-Failover-Origin", standby.target);
  if (preview) headers.set("X-Robots-Tag", "noindex");

  const location = headers.get("Location");
  if (location) {
    const destination = URL.parse(location, standby.origin);
    if (destination?.origin === standby.origin) {
      headers.set("Location", readerUrl.origin + destination.pathname + destination.search + destination.hash);
    }
  }
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

function discard(response) {
  response?.body?.cancel().catch(() => {});
}

export function createOriginFailover(fetchOrigin = fetch, now = Date.now) {
  const healthCache = new Map();

  async function probe(standby) {
    const cached = healthCache.get(standby.origin);
    if (cached && cached.until > now()) return cached.ready;

    let ready = false;
    try {
      const response = await fetchOrigin(new URL("/readyz", standby.origin), {
        headers: { Accept: "application/json", "Cache-Control": "no-cache" },
        redirect: "manual",
        signal: AbortSignal.timeout(READINESS_TIMEOUT_MS),
      });
      if (response.ok && response.headers.get("content-type")?.includes("application/json")) {
        const status = await response.json();
        ready = status.ready === true && status.code === "ready" && status.deploymentTarget === standby.target;
      } else {
        discard(response);
      }
    } catch {
      ready = false;
    }
    healthCache.set(standby.origin, { ready, until: now() + HEALTH_CACHE_MS });
    return ready;
  }

  return async function handle(request, env = {}) {
    const readerUrl = new URL(request.url);
    const preview = env.ROUTING_MODE === "preview";
    if ((!preview && !PUBLIC_HOSTS.has(readerUrl.hostname)) ||
      (preview && readerUrl.hostname !== "nutsnews-web-failover-preview.nutsnews.workers.dev")) {
      return new Response("Not found", { status: 404 });
    }

    const eligible = canFailOver(request, readerUrl.pathname);
    let primary;
    if (!preview) {
      if (!eligible) return fetchOrigin(request, { redirect: "manual" });
      try {
        primary = await fetchOrigin(request, {
          redirect: "manual",
          signal: AbortSignal.timeout(ORIGIN_TIMEOUT_MS),
        });
        if (!providerUnavailable(primary)) return primary;
      } catch {
        primary = undefined;
      }
    }

    if (eligible) {
      for (const standby of STANDBYS) {
        if (!await probe(standby)) continue;
        try {
          const response = await fetchOrigin(requestStandby(request, readerUrl, standby), {
            signal: AbortSignal.timeout(ORIGIN_TIMEOUT_MS),
          });
          if (!providerUnavailable(response)) {
            discard(primary);
            return standbyResponse(response, readerUrl, standby, preview);
          }
          discard(response);
        } catch {
          // Try the next standby when this origin cannot serve the request.
        }
      }
    }
    return primary ?? new Response("NutsNews is temporarily unavailable.", {
      status: 503,
      headers: { "Cache-Control": "no-store", "Retry-After": "60" },
    });
  };
}

export default { fetch: createOriginFailover() };
