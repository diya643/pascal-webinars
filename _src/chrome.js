// Live-site chrome without React: light/dark nav switching, dropdowns, mobile menu, FAQ accordion, Book a demo.
(() => {
  const DEMO = "https://www.pascalailabs.com/demo";

  // nav: dark variant over [data-nav-surface="dark"|"hero"] sections, light variant elsewhere
  const light = document.querySelector('nav[data-wbx-nav="light"]'), dark = document.querySelector('nav[data-wbx-nav="dark"]');
  const surface = () => {
    const y = 36 + 40;
    const darkOn = [...document.querySelectorAll('[data-nav-surface="dark"],[data-nav-surface="hero"]')]
      .some((s) => { const r = s.getBoundingClientRect(); return r.top <= y && r.bottom > y; });
    dark.classList.toggle("wbx-solid", scrollY > 8);
    light.classList.toggle("wbx-off", darkOn);
    dark.classList.toggle("wbx-off", !darkOn);
  };
  if (light && dark) { surface(); addEventListener("scroll", surface, { passive: true }); addEventListener("resize", surface); }

  const dds = [...document.querySelectorAll("[data-dd]")];
  const close = (except) => dds.forEach((b) => { if (b !== except) { b.setAttribute("aria-expanded", "false"); b.nextElementSibling.hidden = true; } });
  dds.forEach((b) => {
    const menu = b.nextElementSibling, wrap = b.parentElement;
    let t;
    const open = () => { clearTimeout(t); close(b); b.setAttribute("aria-expanded", "true"); menu.hidden = false; };
    const shut = () => { t = setTimeout(() => { b.setAttribute("aria-expanded", "false"); menu.hidden = true; }, 120); };
    b.addEventListener("click", (e) => { e.stopPropagation(); open(); });
    menu.addEventListener("click", (e) => e.stopPropagation());
    wrap.addEventListener("mouseenter", open);
    wrap.addEventListener("mouseleave", shut);
  });
  document.addEventListener("click", () => close());
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });

  const mNav = document.querySelector(".wbx-mnav");
  document.querySelectorAll('[aria-label="Open navigation menu"]').forEach((mBtn) => mBtn.addEventListener("click", () => {
    const on = mNav.hidden; mNav.hidden = !on; mBtn.setAttribute("aria-expanded", String(on));
    document.body.style.overflow = on ? "hidden" : "";
  }));

  document.querySelectorAll("[data-demo]").forEach((b) => b.addEventListener("click", () => { location.href = DEMO; }));

  document.querySelectorAll(".wbx-faq button").forEach((b) => b.addEventListener("click", () => {
    const open = b.getAttribute("aria-expanded") !== "true";
    b.setAttribute("aria-expanded", String(open));
    b.nextElementSibling.hidden = !open;
    const chev = b.querySelector("svg");
    chev.classList.toggle("rotate-180", open); chev.classList.toggle("text-gray-25", open); chev.classList.toggle("text-gray-400", !open);
  }));
})();
