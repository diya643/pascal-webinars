// Webinar page: a free preview clip, then a sign-up gate for the full recording.
// The preview clip is a cut of the full recording starting at data-preview-start (seconds into the full video).
// After sign-up the player switches to data-full-src (if set) and keeps playing from where the preview ended;
// if no full source is set, the viewer is told the recording is on its way by email.
(() => {
  const MAIL_API = "/api/mail";
  const RECAPTCHA_KEY = "6Ld0Bp4sAAAAAFMo6-sqVlHlb7qqwzQDuopcfjI8"; // public v3 site key used by pascalailabs.com
  const LIVE = /(^|\.)pascalailabs\.com$/.test(location.hostname);

  const player = document.querySelector(".wb-player");
  if (!player) return;
  const video = player.querySelector("video");
  const gate = player.querySelector(".wb-gate");
  const KEY = "pascal-webinar:" + player.dataset.webinar;
  const START = parseFloat(player.dataset.previewStart || "0");
  const LEN = parseFloat(player.dataset.previewLen || "300");
  // A preview can be two cuts: the first SEG seconds run straight on from START, then a card and a later excerpt.
  const SEG = parseFloat(player.dataset.segLen || player.dataset.previewLen || "300");
  const RESUME = parseFloat(player.dataset.resume || String(START + LEN)); // where the full video picks up after the preview
  const FULL = (player.dataset.fullSrc || "").trim();
  const status = document.querySelector("[data-status]");
  const badge = document.querySelector(".wb-badge");
  const form = document.querySelector("[data-webinar-form]");
  const done = document.querySelector(".wb-done");
  const store = {
    get() { try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; } },
    set(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} },
  };

  let full = false; // true once the player is on the full recording

  const showGate = () => { video.pause(); gate.hidden = false; };
  const hideGate = () => { gate.hidden = true; };

  video.addEventListener("timeupdate", () => { if (!full && video.currentTime >= LEN - 0.25) showGate(); });
  video.addEventListener("ended", () => { if (!full) showGate(); });
  video.addEventListener("play", () => { if (!full && video.currentTime >= LEN - 0.25) video.currentTime = 0; hideGate(); });
  player.querySelector(".wb-replay").addEventListener("click", () => { hideGate(); video.currentTime = 0; video.play(); });
  gate.querySelector("a").addEventListener("click", (e) => {
    e.preventDefault();
    document.getElementById("access").scrollIntoView({ behavior: "smooth", block: "center" });
    setTimeout(() => form && !form.hidden && form.elements.name.focus({ preventScroll: true }), 450);
  });

  const switchToFull = (at, autoplay) => {
    if (!FULL || full) return;
    full = true;
    video.src = FULL;
    video.addEventListener("loadedmetadata", () => { video.currentTime = at; if (autoplay) video.play().catch(() => {}); }, { once: true });
    video.load();
    document.querySelectorAll(".wb-ch .wb-lock").forEach((l) => l.remove());
    document.querySelectorAll(".wb-ch em").forEach((l) => l.remove());
    badge.textContent = "Full session";
    status.textContent = (player.dataset.length || "51 minutes") + ". Use the chapters below to jump to a topic.";
  };

  const unlocked = (who, onLoad) => {
    hideGate();
    if (form) form.hidden = true;
    done.hidden = false;
    const msg = done.querySelector("[data-done-msg]");
    if (FULL) {
      msg.textContent = "The full session is unlocked in the player above.";
      if (onLoad) switchToFull(0, false);
      else switchToFull(video.currentTime >= SEG - 0.5 ? RESUME : START + video.currentTime, true);
    } else {
      msg.textContent = "Thanks" + (who && who.name ? ", " + who.name.split(" ")[0] : "") + ". The full recording is on its way to " + ((who && who.email) || "your inbox") + ".";
      status.textContent = "Full recording sent by email.";
    }
  };

  // Chapters: inside the preview, seek the preview clip; outside it, open the gate (or seek the full video).
  document.querySelectorAll(".wb-ch li").forEach((li) => {
    li.querySelector("button").addEventListener("click", () => {
      const t = parseFloat(li.dataset.t);
      player.scrollIntoView({ behavior: "smooth", block: "center" });
      if (full) { video.currentTime = t; video.play().catch(() => {}); return; }
      if (li.dataset.pt) { hideGate(); video.currentTime = parseFloat(li.dataset.pt); video.play().catch(() => {}); return; }
      const rel = t - START;
      if (rel >= -1 && rel < SEG - 1) { hideGate(); video.currentTime = Math.max(0, rel); video.play().catch(() => {}); }
      else showGate();
    });
  });

  // Form: same /api/mail contract as the event and Academy forms.
  let recaptcha = null;
  const loadRecaptcha = () => {
    if (!LIVE) return Promise.resolve(null);
    if (!recaptcha) {
      recaptcha = new Promise((resolve) => {
        const s = document.createElement("script");
        s.src = "https://www.google.com/recaptcha/api.js?render=" + RECAPTCHA_KEY;
        s.async = true;
        s.onload = () => window.grecaptcha.ready(() => resolve(window.grecaptcha));
        s.onerror = () => resolve(null);
        document.head.appendChild(s);
      });
    }
    return recaptcha;
  };
  const token = async (action) => {
    const g = await loadRecaptcha();
    if (!g) return "";
    try { return await g.execute(RECAPTCHA_KEY, { action }); } catch (e) { return ""; }
  };
  const send = async (payload) => {
    const res = await fetch(MAIL_API, { method: "POST", credentials: "include", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    if (res.status === 200) return true;
    let m = "Request failed (" + res.status + ")";
    try { const j = await res.json(); if (j && j.message) m = String(j.message); } catch (e) {}
    throw new Error(m);
  };
  // Preview host has no mail route: unlock without sending.
  const submit = async (payload) => (LIVE ? send(payload) : (console.info("[webinar] preview: would POST", MAIL_API, payload), true));

  const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  const rules = [
    ["name", (v) => /^[A-Za-z][A-Za-z .'-]+$/.test(v), "Full name is required (letters only)."],
    ["email", (v) => EMAIL.test(v), "Please enter a valid work email."],
    ["organization", (v) => v.length > 1, "Company name is required."],
    ["jobTitle", (v) => v.length > 1, "Job title is required."],
  ];
  if (form) {
    const err = form.querySelector(".wb-err");
    const validate = () => {
      let msg = "";
      form.querySelectorAll("input").forEach((el) => el.removeAttribute("aria-invalid"));
      for (const [name, test, text] of rules) {
        const el = form.elements[name];
        if (!test((el.value || "").trim())) { el.setAttribute("aria-invalid", "true"); if (!msg) { msg = text; el.focus(); } }
      }
      err.textContent = msg; err.hidden = !msg;
      return !msg;
    };
    form.addEventListener("focusin", loadRecaptcha, { once: true });
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!validate()) return;
      const btn = form.querySelector("button[type=submit]");
      btn.disabled = true;
      const f = form.elements;
      const who = { name: f.name.value.trim(), email: f.email.value.trim() };
      try {
        await submit({
          formType: "webinar_access_request", webinar: player.dataset.webinar,
          webinarName: document.getElementById("page-title").textContent.trim(),
          pageUrl: location.origin + location.pathname,
          name: who.name, email: who.email, organization: f.organization.value.trim(), jobTitle: f.jobTitle.value.trim(),
          recaptchaToken: await token("webinar_access_request"),
        });
        store.set({ at: Date.now(), name: who.name, email: who.email });
        unlocked(who);
      } catch (ex) {
        err.textContent = "Something went wrong: " + ex.message + ". Please try again.";
        err.hidden = false;
      } finally { btn.disabled = false; }
    });
  }

  const prior = store.get();
  if (prior) unlocked(prior, true);
})();
