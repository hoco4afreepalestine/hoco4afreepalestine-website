// Menu toggle, scroll reveal, and the sign-up forms (posted to the Worker).
document.documentElement.classList.add("js");

const toggle = document.querySelector(".menu-toggle");
const nav = document.getElementById("site-nav");
toggle?.addEventListener("click", () => {
  const open = toggle.getAttribute("aria-expanded") !== "true";
  toggle.setAttribute("aria-expanded", String(open));
  nav.classList.toggle("open", open);
});

const io = "IntersectionObserver" in window
  ? new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" })
  : null;
document.querySelectorAll(".reveal").forEach((el, i) => {
  el.style.transitionDelay = `${(i % 3) * 80}ms`;
  io ? io.observe(el) : el.classList.add("in");
});

const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
document.querySelectorAll(".js-form").forEach(form => {
  const msg = form.querySelector(".form-msg");
  const say = (text, ok) => { msg.textContent = text; msg.className = "form-msg " + (ok ? "ok" : "err"); };
  form.addEventListener("submit", async ev => {
    ev.preventDefault();
    const fd = new FormData(form);
    const data = Object.fromEntries(fd.entries());
    data.interests = fd.getAll("interests");
    if (!String(data.first_name || "").trim()) return say("Please enter your first name.");
    if (!EMAIL_RE.test(String(data.email || "").trim())) return say("Please enter a valid email address.");
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    try {
      const r = await fetch(form.dataset.endpoint, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(data) });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j.ok) throw new Error(j.error || "Something went wrong. Please try again.");
      form.reset();
      say(j.message || "Thank you! You’re in. Watch your inbox.", true);
    } catch (e) {
      say(e.message);
    } finally {
      btn.disabled = false;
    }
  });
});

// Header over the home photo turns solid once the page scrolls.
const hdr = document.querySelector(".site-header.over-hero");
if (hdr) {
  const onScroll = () => hdr.classList.toggle("scrolled", window.scrollY > 40);
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();
}
