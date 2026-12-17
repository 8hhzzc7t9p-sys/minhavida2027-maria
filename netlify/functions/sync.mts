// Sincronização do Minha vida 2027 entre aparelhos.
// Guarda tudo num só JSON no Netlify Blobs; cada item leva a hora da última mudança e o mais novo vence.
// Só responde a quem manda a senha certa (variável de ambiente SYNC_PASSWORD).
import { getStore } from "@netlify/blobs";
import type { Config } from "@netlify/functions";

type Item = { v: unknown; t: number; d?: boolean };
type State = Record<string, Item>;

const same = (a: string, b: string) => {
  const x = new TextEncoder().encode(a), y = new TextEncoder().encode(b);
  let r = x.length ^ y.length;
  for (let i = 0; i < Math.max(x.length, y.length); i++) r |= (x[i] ?? 0) ^ (y[i] ?? 0);
  return r === 0;
};
const json = (body: unknown, status = 200) =>
  Response.json(body, { status, headers: { "cache-control": "no-store" } });

export default async (req: Request) => {
  const pass = Netlify.env.get("SYNC_PASSWORD");
  if (!pass) return json({ error: "sem-senha" }, 503);
  if (!same(req.headers.get("x-sync-key") ?? "", pass)) return json({ error: "senha" }, 401);

  const store = getStore({ name: "vida2027", consistency: "strong" });

  if (req.method === "GET") {
    const state = ((await store.get("state", { type: "json" })) ?? {}) as State;
    return json({ state });
  }

  let body: { changes?: State };
  try { body = await req.json(); } catch { return json({ error: "json" }, 400); }
  const changes = body.changes ?? {};

  for (let tent = 0; tent < 6; tent++) {
    const cur = await store.getWithMetadata("state", { type: "json" });
    const state = ((cur?.data as State) ?? {}) as State;
    for (const [k, it] of Object.entries(changes)) {
      if (!it || typeof it.t !== "number" || k.length > 200) continue;
      if (!state[k] || it.t > state[k].t) state[k] = it.d ? { v: null, t: it.t, d: true } : { v: it.v, t: it.t };
    }
    const res = cur
      ? await store.setJSON("state", state, { onlyIfMatch: cur.etag })
      : await store.setJSON("state", state, { onlyIfNew: true });
    if (res.modified) return json({ ok: true, state });
  }
  return json({ error: "ocupado" }, 409);
};

export const config: Config = { path: "/api/sync", method: ["GET", "PUT"] };
