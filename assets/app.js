// Small Garage: programarea -> WhatsApp, evenimente pentru GA4.
(() => {
  const G = window.SG, u = G.ui;
  const wa = t => `https://wa.me/${G.wa}?text=${encodeURIComponent(t)}`;

  document.querySelectorAll(".book:not(.b2b)").forEach(f => {
    const st = { sym: null, when: null };
    const send = f.querySelector(".t-send"), car = f.querySelector("[name=car]"), out = f.querySelector(".book-out");
    const o = k => f.querySelector(`[data-o="${k}"]`);
    function render() {
      const lines = [u.msg_hello];
      if (st.sym) {
        const sym = G.sym[st.sym], s = G.svc[sym.s];
        o("svc").textContent = s.name; o("time").textContent = s.time; out.hidden = false;
        lines.push(`${u.msg_problem}: ${sym.t}`, `${u.msg_service}: ${s.name}`);
      } else lines.push(u.msg_default);
      if (car.value.trim()) lines.push(`${u.msg_car}: ${car.value.trim()}`);
      if (st.when) lines.push(`${u.msg_when}: ${st.when}`);
      send.href = wa(lines.join("\n"));
    }
    f.addEventListener("click", e => {
      const b = e.target.closest(".chip, .tile"); if (!b) return;
      const group = b.dataset.sym ? "[data-sym]" : "[data-when]";
      f.querySelectorAll(group).forEach(x => x.setAttribute("aria-pressed", x === b));
      if (b.dataset.sym) st.sym = b.dataset.sym; else st.when = b.textContent;
      render();
    });
    car.addEventListener("input", render);
    // pe pagina unui serviciu, simptomul lui e deja ales: un singur clic până la WhatsApp
    const first = f.dataset.only && f.querySelector(`[data-sym]`);
    if (first) first.click();
  });

  document.addEventListener("click", e => {
    const a = e.target.closest("[data-ev]");
    if (a) (window.dataLayer = window.dataLayer || []).push({ event: ({wa:"click_whatsapp",viber:"click_viber",callback:"click_callback"})[a.dataset.ev] || "click_call" });
  });
})();

// formularul pentru companii -> WhatsApp
document.querySelectorAll(".b2b").forEach(f => {
  const G = window.SG, u = G.ui, a = f.querySelector(".b2b-send");
  const upd = () => {
    const co = f.querySelector("[name=co]").value.trim(), n = f.querySelector("[name=n]").value.trim();
    const lines = [u.msg_b2b];
    if (co) lines.push(`${u.msg_company}: ${co}`);
    if (n) lines.push(`${u.msg_cars}: ${n}`);
    a.href = `https://wa.me/${G.wa}?text=${encodeURIComponent(lines.join("\n"))}`;
  };
  f.addEventListener("input", upd);
});

// taburile cu avantaje (click + săgeți stânga/dreapta)
document.querySelectorAll(".adv").forEach(w => {
  const tabs = [...w.querySelectorAll('[role="tab"]')];
  const show = t => tabs.forEach(x => {
    const on = x === t;
    x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1;
    w.querySelector("#" + x.getAttribute("aria-controls")).hidden = !on;
  });
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => show(t));
    t.addEventListener("keydown", e => {
      const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!k) return;
      const n = tabs[(i + k + tabs.length) % tabs.length]; show(n); n.focus();
    });
  });
});

// „Solicită un apel”: trimite numărul clientului pe WhatsApp, cu problema aleasă
document.querySelectorAll(".book:not(.b2b)").forEach(f => {
  const G = window.SG, u = G.ui, b = f.querySelector(".t-cb"), ph = f.querySelector("[name=cb]");
  if (!b) return;
  b.addEventListener("click", e => {
    const n = ph.value.trim();
    if (!n) { e.preventDefault(); ph.focus(); ph.placeholder = u.cb_need; return; }
    const sel = f.querySelector('[data-sym][aria-pressed="true"]'), car = f.querySelector("[name=car]").value.trim();
    const lines = [u.msg_hello, `${u.msg_cb}: ${n}`];
    if (sel) lines.push(`${u.msg_problem}: ${G.sym[sel.dataset.sym].t}`);
    if (car) lines.push(`${u.msg_car}: ${car}`);
    b.href = `https://wa.me/${G.wa}?text=${encodeURIComponent(lines.join("\n"))}`;
  });
});

// cifre care cresc când ajungi la ele
(() => {
  const els = document.querySelectorAll(".cnt b[data-to]");
  if (!els.length) return;
  const run = el => {
    const to = +el.dataset.to, t0 = performance.now(), dur = 1200;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { el.textContent = to; return; }
    const step = t => { const k = Math.min(1, (t - t0) / dur); el.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  };
  if (!("IntersectionObserver" in window)) return;
  els.forEach(el => el.textContent = "0");
  const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { run(x.target); io.unobserve(x.target); } }), { threshold: .4 });
  els.forEach(el => io.observe(el));
})();

// graficul „Când faci întreținerea”
document.querySelectorAll(".m-box").forEach(box => {
  const G = window.SG, u = G.ui, range = box.querySelector("input[type=range]"), out = box.querySelector("output"), send = box.querySelector(".m-send");
  const fmt = n => n.toLocaleString("ro-RO").replace(/\./g, " ");
  const upd = () => {
    const km = +range.value, due = [];
    out.textContent = fmt(km);
    box.querySelectorAll("li[data-km]").forEach(li => {
      const I = +li.dataset.km, since = km % I, left = I - since, st = li.querySelector(".m-st");
      li.querySelector(".m-bar i").style.width = (km === 0 ? 0 : (since === 0 ? 100 : since / I * 100)) + "%";
      let cls = "ok", txt = `${u.maint_ok} ${fmt(left)} km`;
      if (km > 0 && (since === 0 || left <= I * 0.1)) { cls = "due"; txt = u.maint_due; due.push(li.querySelector("a").textContent); }
      else if (km > 0 && left <= I * 0.3) { cls = "soon"; txt = `${u.maint_soon}: ${fmt(left)} km`; }
      li.className = cls; st.textContent = txt;
    });
    const lines = [u.msg_hello, `${u.msg_maint}: ${fmt(km)} km`]; if (due.length) lines.push(due.join(", "));
    send.href = `https://wa.me/${G.wa}?text=${encodeURIComponent(lines.join("\n"))}`;
  };
  range.addEventListener("input", upd); upd();
});

// bara de progres a pașilor se umple când ajungi la ea
document.querySelectorAll(".proc").forEach(p => {
  if (!("IntersectionObserver" in window)) return p.classList.add("in");
  const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { p.classList.add("in"); io.disconnect(); } }), { threshold: .3 });
  io.observe(p);
});

// apariție la scroll pentru blocurile .rv
(() => {
  const els = document.querySelectorAll(".rv");
  if (!("IntersectionObserver" in window)) return els.forEach(x => x.classList.add("in"));
  const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add("in"); io.unobserve(x.target); } }), { rootMargin: "0px 0px -6% 0px" });
  els.forEach(x => io.observe(x));
})();
