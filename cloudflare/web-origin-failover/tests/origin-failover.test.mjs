import assert from "node:assert/strict";
import { test } from "node:test";
import { createOriginFailover } from "../src/index.mjs";

const primary = "https://www.nutsnews.com";
const netlify = "https://nutsnews-standby.netlify.app";
const vercel = "https://nutsnews.vercel.app";

function readiness(deploymentTarget) {
  return Response.json({ ready: true, code: "ready", deploymentTarget });
}

function scenario(routes) {
  const requests = [];
  const handle = createOriginFailover(async (input) => {
    const request = input instanceof Request ? input : new Request(input);
    requests.push(request);
    const route = routes[request.url];
    if (!route) throw new Error("Origin unavailable");
    return route();
  });
  return { handle, requests };
}

test("a healthy primary stays on the direct path", async () => {
  const { handle, requests } = scenario({ [primary + "/"]: () => new Response("primary") });
  const response = await handle(new Request(primary));
  assert.equal(await response.text(), "primary");
  assert.deepEqual(requests.map(({ url }) => url), [primary + "/"]);
});

test("a primary outage sends public reads to ready Netlify without forwarding credentials", async () => {
  const path = "/api/articles?page=0";
  const { handle, requests } = scenario({
    [primary + path]: () => new Response(null, { status: 503 }),
    [netlify + "/readyz"]: () => readiness("netlify-production"),
    [netlify + path]: () => new Response("articles", { headers: { "Set-Cookie": "session=value" } }),
  });
  const response = await handle(new Request(primary + path, {
    headers: { Authorization: "Bearer sample", Cookie: "session=sample", Accept: "application/json" },
  }));
  assert.equal(response.headers.get("X-NutsNews-Failover-Origin"), "netlify-production");
  assert.equal(response.headers.get("Set-Cookie"), null);
  assert.equal(await response.text(), "articles");
  assert.deepEqual(requests.map(({ url }) => url), [primary + path, netlify + "/readyz", netlify + path]);
  assert.equal(requests[2].headers.get("Authorization"), null);
  assert.equal(requests[2].headers.get("Cookie"), null);
  assert.equal(requests[2].headers.get("Accept"), "application/json");
});

test("Vercel is used only after Netlify fails readiness or cannot serve the request", async () => {
  for (const netlifyReadiness of [() => readiness("vercel-production"), () => readiness("netlify-production")]) {
    const { handle, requests } = scenario({
      [netlify + "/readyz"]: netlifyReadiness,
      [netlify + "/"]: () => new Response(null, { status: 429 }),
      [vercel + "/readyz"]: () => readiness("vercel-production"),
      [vercel + "/"]: () => new Response("vercel"),
    });
    const response = await handle(new Request(primary));
    assert.equal(response.headers.get("X-NutsNews-Failover-Origin"), "vercel-production");
    assert.equal(await response.text(), "vercel");
    assert.equal(requests[1].url, netlify + "/readyz");
    assert.equal(requests.at(-2).url, vercel + "/readyz");
  }
});

test("the original primary response survives when both standbys are unavailable", async () => {
  const { handle } = scenario({
    [primary + "/"]: () => new Response("primary error", { status: 502 }),
    [netlify + "/readyz"]: () => new Response(null, { status: 401 }),
    [vercel + "/readyz"]: () => new Response(null, { status: 402 }),
  });
  const response = await handle(new Request(primary));
  assert.equal(response.status, 502);
  assert.equal(await response.text(), "primary error");
});

test("an ordinary 404, a private read, and a write never trigger standby calls", async () => {
  const { handle, requests } = scenario({
    [primary + "/articles/absent"]: () => new Response(null, { status: 404 }),
    [primary + "/admin"]: () => new Response(null, { status: 503 }),
    [primary + "/api/articles"]: () => new Response(null, { status: 503 }),
  });
  assert.equal((await handle(new Request(primary + "/articles/absent"))).status, 404);
  assert.equal((await handle(new Request(primary + "/admin"))).status, 503);
  assert.equal((await handle(new Request(primary + "/api/articles", { method: "POST" }))).status, 503);
  assert.equal(requests.length, 3);
});

test("a standby redirect stays under the original hostname", async () => {
  const { handle } = scenario({
    [netlify + "/readyz"]: () => readiness("netlify-production"),
    [netlify + "/"]: () => Response.redirect(netlify + "/articles/next?lang=en", 308),
  });
  const response = await handle(new Request(primary));
  assert.equal(response.status, 308);
  assert.equal(response.headers.get("Location"), primary + "/articles/next?lang=en");
});
