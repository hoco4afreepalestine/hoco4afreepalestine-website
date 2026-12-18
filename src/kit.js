// Adds a person to Kit (kit.com, the email list) and tags them.
// Replaces the old Action Network push. Skipped when KIT_API_KEY is missing.
//
// Secret: KIT_API_KEY  (Kit > Settings > Developer > API keys, a "v4" key)
// Kit custom fields used: last_name, zip, phone, organization. If one doesn't exist in Kit,
// the person is still added, just without those fields.

const KIT = "https://api.kit.com/v4";

// Returns true once the person is in Kit (tags are best effort).
export async function addToKit(env, { email, first_name = "", last_name = "", zip = "", phone = "", organization = "", tags = [] }) {
  if (!env.KIT_API_KEY || !email) return false;
  const headers = { "Content-Type": "application/json", Accept: "application/json", "X-Kit-Api-Key": env.KIT_API_KEY };
  const post = (path, body) => fetch(`${KIT}${path}`, { method: "POST", headers, body: JSON.stringify(body) });

  const fields = {};
  if (last_name) fields.last_name = last_name;
  if (zip) fields.zip = zip;
  if (phone) fields.phone = phone;
  if (organization) fields.organization = organization;

  // Creates the subscriber, or updates the name of an existing one. Kit never
  // re-subscribes someone who unsubscribed through this call.
  let r = await post("/subscribers", { email_address: email, first_name, fields });
  if (!r.ok && Object.keys(fields).length) {
    console.log("kit subscriber", r.status, await r.text());
    r = await post("/subscribers", { email_address: email, first_name });
  }
  if (!r.ok) { console.log("kit subscriber", r.status, await r.text()); return false; }

  for (const name of tags) {
    // Returns the existing tag when one with this name already exists.
    const t = await post("/tags", { name });
    if (!t.ok) { console.log("kit tag", name, t.status, await t.text()); continue; }
    const id = (await t.json()).tag?.id;
    if (!id) continue;
    const s = await post(`/tags/${id}/subscribers`, { email_address: email });
    if (!s.ok) console.log("kit tag subscriber", name, s.status, await s.text());
  }
  return true;
}
