// Cloudflare Worker for hocofreepalestine.org
//
// Serves the static site in ../public and two small form endpoints that
// replace Action Network. Both add the person to Kit (kit.com) with tags:
//
//   POST /api/join     Join page and footer sign-up -> tag "join"
//                      plus "interest_<area>" for each box ticked
//   POST /api/endorse  Draft resolution support      -> tag "resolution_supporter"
//                      and "resolution_org_endorser" when an organization is given
//
// Secrets (set in Cloudflare > Worker > Settings > Variables and Secrets):
//   KIT_API_KEY        Kit > Settings > Developer > API keys (v4)
//   TURNSTILE_SECRET   optional bot check
import { addToKit } from "./kit.js";

const INTERESTS = ["events", "advocacy", "outreach", "media", "education"];
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const clean = (v, n = 200) => String(v ?? "").trim().slice(0, n);
const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    // Bare domain -> www, keeping the path (www is the address people know).
    if (url.hostname === "hocofreepalestine.org") {
      return Response.redirect(`https://www.hocofreepalestine.org${url.pathname}${url.search}`, 301);
    }
    if (url.pathname === "/api/join") return form(request, env, "join");
    if (url.pathname === "/api/endorse") return form(request, env, "endorse");
    return env.ASSETS.fetch(request);
  },
};

async function form(request, env, kind) {
  if (request.method !== "POST") return json({ ok: false, error: "Method not allowed" }, 405);
  let d;
  try { d = await request.json(); } catch { return json({ ok: false, error: "Bad request" }, 400); }
  if (d.website) return json({ ok: false, error: "Bot activity detected." }, 400); // honeypot
  if (env.TURNSTILE_SECRET) {
    const v = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: String(d.turnstile || ""), remoteip: request.headers.get("CF-Connecting-IP") || "" }),
    }).then(r => r.json()).catch(() => ({ success: false }));
    if (!v.success) return json({ ok: false, error: "Please complete the “verify you are human” check and try again." }, 400);
  }

  const p = {
    email: clean(d.email).toLowerCase(), first_name: clean(d.first_name, 100), last_name: clean(d.last_name, 100),
    zip: clean(d.zip, 10), phone: clean(d.phone, 40), organization: clean(d.organization, 200),
  };
  if (!p.first_name || !p.email) return json({ ok: false, error: "Please enter your first name and email." }, 400);
  if (!EMAIL_RE.test(p.email)) return json({ ok: false, error: "Please enter a valid email address." }, 400);
  if (!env.KIT_API_KEY) return json({ ok: false, error: "Sign-up isn’t switched on yet. Please email hoco4afreepalestine@gmail.com." }, 503);

  let tags, message;
  if (kind === "join") {
    const picked = (Array.isArray(d.interests) ? d.interests : []).map(String).filter(i => INTERESTS.includes(i));
    tags = ["join", ...picked.map(i => `interest_${i}`)];
    message = "Thank you for joining! Watch your inbox for what’s next.";
  } else {
    tags = ["resolution_supporter", ...(p.organization ? ["resolution_org_endorser"] : [])];
    message = p.organization ? `Thank you! ${p.organization} is added as a supporter.` : "Thank you for adding your support!";
  }
  const ok = await addToKit(env, { ...p, tags }).catch(e => { console.log("kit", e.message); return false; });
  if (!ok) return json({ ok: false, error: "We couldn’t save that just now. Please try again in a minute." }, 502);
  return json({ ok: true, message });
}
