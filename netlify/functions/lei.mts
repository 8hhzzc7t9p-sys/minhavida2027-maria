// Busca o texto oficial de uma lei no site do Planalto, separa por artigo e devolve em JSON.
// Só aceita páginas do Planalto (ccivil_03). Guarda uma cópia por 7 dias para abrir rápido.
import { getStore } from "@netlify/blobs";
import type { Config } from "@netlify/functions";

const BASE = "https://www.planalto.gov.br/ccivil_03/";
const DIAS7 = 7 * 864e5;
const json = (b: unknown, s = 200, cache = "no-store") =>
  Response.json(b, { status: s, headers: { "cache-control": cache } });

const ENT: Record<string, string> = { nbsp: " ", amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", ordm: "º", ordf: "ª", sect: "§", deg: "°", ndash: "–", mdash: "—", laquo: "«", raquo: "»", ldquo: "“", rdquo: "”", lsquo: "‘", rsquo: "’", hellip: "…", middot: "·" };
const ent = (s: string) => s
  .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
  .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
  .replace(/&([a-z]+);/gi, (m, n) => ENT[n.toLowerCase()] ?? (n.length <= 8 ? decodeNamed(m) : m));
function decodeNamed(m: string) {
  const map: Record<string, string> = { "&aacute;": "á", "&eacute;": "é", "&iacute;": "í", "&oacute;": "ó", "&uacute;": "ú", "&atilde;": "ã", "&otilde;": "õ", "&acirc;": "â", "&ecirc;": "ê", "&ocirc;": "ô", "&agrave;": "à", "&ccedil;": "ç", "&Aacute;": "Á", "&Eacute;": "É", "&Iacute;": "Í", "&Oacute;": "Ó", "&Uacute;": "Ú", "&Atilde;": "Ã", "&Otilde;": "Õ", "&Acirc;": "Â", "&Ecirc;": "Ê", "&Ocirc;": "Ô", "&Agrave;": "À", "&Ccedil;": "Ç", "&uuml;": "ü" };
  return map[m] ?? m;
}

function paraTexto(html: string) {
  return ent(html
    .replace(/<(script|style|head)[\s\S]*?<\/\1>/gi, "")
    .replace(/<(strike|s|del)\b[\s\S]*?<\/\1>/gi, "")          // trecho revogado ou com redação antiga
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<\/(p|div|tr|li|h\d|table|blockquote)>/gi, "\n")
    .replace(/<[^>]+>/g, ""))
    .replace(/\r/g, "")
    .split("\n").map(l => l.replace(/[ \t\u00a0]+/g, " ").trim()).filter(Boolean);
}

type Art = { n: string; t: string; p?: string };
function artigos(linhas: string[]) {
  const arts: Art[] = [];
  let parte = "", cur: Art | null = null, titulo = "";
  const reArt = /^Art\.?\s*(\d+(?:\.\d+)*)\s*(?:[º°o](?=[\s.\-–]|$))?\s*(?:[-–]\s*([A-Z])\b)?/i;
  for (const l of linhas) {
    if (!titulo && /^(Constitui|Lei|Decreto|C[óo]digo)/i.test(l) && l.length < 160) titulo = l;
    if (/^ATO DAS DISPOSI[ÇC][ÕO]ES CONSTITUCIONAIS TRANSIT[ÓO]RIAS/i.test(l) && (arts.length > 0 || cur)) { parte = "ADCT"; if (cur) arts.push(cur); cur = null; continue; }
    const m = l.match(reArt);
    if (m) {
      if (cur) arts.push(cur);
      const n = m[1].replace(/\./g, "") + (m[2] ? "-" + m[2].toUpperCase() : "");
      cur = { n, t: l, ...(parte ? { p: parte } : {}) };
    } else if (cur) {
      if (/^(T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|SUBSE[ÇC][ÃA]O|LIVRO|PARTE)\b/.test(l)) { arts.push(cur); cur = null; continue; }
      cur.t += "\n" + l;
    }
  }
  if (cur) arts.push(cur);
  return { titulo, arts };
}

export default async (req: Request) => {
  const u = new URL(req.url);
  const caminho = (u.searchParams.get("u") || "").replace(/^\/+/, "");
  if (!/^[\w\-./]+\.htm$/i.test(caminho) || caminho.includes("..")) return json({ erro: "endereço inválido" }, 400);

  const store = getStore("leis");
  const chave = caminho.replace(/\//g, "_");
  const salvo = await store.get(chave, { type: "json" }) as { t: number; dados: ReturnType<typeof artigos> } | null;
  let dados = salvo?.dados;
  if (!salvo || Date.now() - salvo.t > DIAS7 || u.searchParams.has("novo")) {
    try {
      const r = await fetch(BASE + caminho, { headers: { "user-agent": "Mozilla/5.0 (Minha vida 2027)" } });
      if (!r.ok) throw new Error("http " + r.status);
      const buf = new Uint8Array(await r.arrayBuffer());
      const cab = (r.headers.get("content-type") || "") + new TextDecoder("latin1").decode(buf.slice(0, 2000));
      const cs = /utf-?8/i.test(cab) ? "utf-8" : "windows-1252";
      const novo = artigos(paraTexto(new TextDecoder(cs).decode(buf)));
      if (novo.arts.length) { dados = novo; await store.setJSON(chave, { t: Date.now(), dados }); }
    } catch (e) {
      if (!dados) return json({ erro: "não consegui buscar a lei agora no site do Planalto" }, 502);
    }
  }
  if (!dados || !dados.arts.length) return json({ erro: "não encontrei artigos nesta página" }, 422);
  if (u.searchParams.has("resumo")) return json({ titulo: dados.titulo, total: dados.arts.length, primeiros: dados.arts.slice(0, 3), ultimo: dados.arts.at(-1)?.n, exemplo: dados.arts.find(a => a.n === "5") });
  return json({ fonte: BASE + caminho, ...dados }, 200, "public, max-age=3600");
};

export const config: Config = { path: "/api/lei", method: ["GET"] };
