(function () {
  const D = window.DATA;
  const byId = new Map(D.restaurants.map(r => [r.id, r]));
  const zoneById = new Map(D.zones.map(z => [z.id, z]));
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const linkify = s => esc(s).replace(/https?:\/\/[^\s·]+/g, u => {
    const label = u.replace(/^https?:\/\//, "");
    return `<a href="${u}" target="_blank" rel="noopener">${label.length > 30 ? label.slice(0, 30) + "…" : label}</a>`;
  });

  const now = L.parseNowParam(location.search) || L.beijingNow(new Date());
  const pick = L.pickDay(D.days, now);
  let dayIndex = pick.index;
  const state = { category: 0, query: "", showExcluded: false };
  const dayNum = d => Number(d.date.slice(8));

  function copyBtn(zh, small) {
    return `<button class="copy" data-copy="${esc(zh)}">📋${small ? "" : " คัดลอก"}</button>`;
  }

  function amapBtn(r, cls, short) {
    if (!r.amap) return "";
    const label = r.app_only ? (short ? "Amap (ในแอป)" : "เปิดในแอป Amap เท่านั้น") : (short ? "Amap ›" : "เปิดใน Amap");
    return `<a class="${cls}${r.app_only ? " app" : ""}" href="${esc(r.amap)}" target="_blank" rel="noopener">${label}</a>`;
  }

  function mealCard(item, st) {
    const r = byId.get(item.rid);
    const cls = ["card", st === "next" ? "next" : "", st === "past" || item.backup ? "dim" : ""].join(" ").trim();
    let badges = st === "next" ? `<span class="badge b-next">ต่อไป</span>` : "";
    if (item.backup) badges += `<span class="badge b-backup">สำรอง</span>`;
    badges += `<span class="badge b-type">${esc(r.type)}</span>`;
    if (r.warn) badges += `<span class="badge b-warn">⚠ เช็กสาขา</span>`;
    const meta = [item.detail, item.note, r.note, r.amap_note].filter(Boolean).map(x => `<div>${linkify(x)}</div>`).join("");
    return `<div class="${cls}">${badges}
      <div class="zh">${esc(r.zh)} ${copyBtn(r.zh)}</div>
      <div class="en">${esc(r.en)} · ${esc(r.area)}</div>
      ${meta ? `<div class="meta">${meta}</div>` : ""}
      <div class="btns">${amapBtn(r, "amap")}</div></div>`;
  }

  function miniRow(r) {
    const plan = r.plan_label ? ` <span class="badge b-plan">📅 ${esc(r.plan_label)}</span>` : "";
    return `<div class="mini"><div><b>${esc(r.zh)}</b>${plan}<br>${esc(r.en)} · ${esc(r.type)} · ${esc(r.area)}</div>
      <span class="r">${copyBtn(r.zh, true)}${amapBtn(r, "amap-s", true)}</span></div>`;
  }

  function renderNearby(day) {
    const planned = day.items.filter(i => i.rid).map(i => i.rid);
    const groups = L.nearby(D.restaurants, day.zones, planned).filter(g => g.items.length);
    const total = groups.reduce((n, g) => n + g.items.length, 0);
    const body = groups.map(g => {
      const cats = L.groupByCategory(g.items, D.categories)
        .map(c => `<div class="cat">${esc(c.category.label)}</div>${c.items.map(miniRow).join("")}`).join("");
      return `<details class="zone"${g.zone === "hotel" ? "" : " open"}><summary>โซน ${esc(zoneById.get(g.zone).label)} (${g.items.length})</summary>${cats}</details>`;
    }).join("");
    return `<details class="near"><summary>🍜 ร้านอื่นแถวที่ไปวันนี้ (${total})</summary>${body}</details>`;
  }

  function renderPlan() {
    const day = D.days[dayIndex];
    const isToday = pick.isToday && dayIndex === pick.index;
    $("today").textContent = `${isToday ? "วันนี้ " : ""}${dayNum(day)} ธ.ค. · Day ${day.n}/${D.days.length}`;
    $("sub").textContent = (pick.daysUntil > 0 ? `อีก ${pick.daysUntil} วันออกเดินทาง · ` : "") + day.title;
    $("days").innerHTML = D.days.map((d, i) =>
      `<button class="chip${i === dayIndex ? " on" : ""}" data-day="${i}">${dayNum(d)}${pick.isToday && i === pick.index ? " วันนี้" : ""}</button>`).join("");
    const states = L.mealStates(day.items, isToday, now.minutes);
    let lastSlot = null, html = "";
    day.items.forEach((it, i) => {
      if (it.slot && it.slot !== lastSlot) {
        html += `<div class="slot">${esc(it.slot)}${it.time ? " · ~" + esc(it.time) : ""}</div>`;
        lastSlot = it.slot;
      }
      html += it.kind === "meal"
        ? mealCard(it, states[i])
        : `<div class="act"><span class="dot"></span><div>${esc(it.text)}${it.note ? `<small>${linkify(it.note)}</small>` : ""}</div></div>`;
    });
    $("view-plan").innerHTML = `<div class="tl">${html}${renderNearby(day)}</div>`;
    const on = $("days").querySelector(".on");
    if (on) on.scrollIntoView({ inline: "center", block: "nearest" });
  }

  function renderAll() {
    const list = L.filterRestaurants(D.restaurants, state);
    const hidden = D.restaurants.filter(r => r.excluded).length;
    $("today").textContent = `ร้านทั้งหมด ${list.length} ร้าน`;
    $("sub").textContent = state.showExcluded ? "แสดงร้านที่ตัดออกด้วย" : `ซ่อนร้านที่ตัดออก ✖ ${hidden} ร้าน`;
    $("cats").innerHTML = [{ id: 0, short: "ทั้งหมด" }, ...D.categories].map(c =>
      `<button class="chip${state.category === c.id ? " on" : ""}" data-cat="${c.id}">${esc(c.short)}</button>`).join("");
    $("list").innerHTML = list.map(r => {
      let badges = r.plan_label ? `<span class="badge b-plan">📅 ${esc(r.plan_label)}</span>` : "";
      if (r.excluded) badges += `<span class="badge b-x">✖ ${esc(r.excluded_label)}</span>`;
      if (r.warn) badges += `<span class="badge b-warn">⚠ เช็กสาขา</span>`;
      const notes = [r.note, r.amap_note].filter(Boolean).map(n => `<div class="lnote">${esc(n)}</div>`).join("");
      return `<div class="lc">${badges}<div class="zh">${esc(r.zh)} ${copyBtn(r.zh, true)}</div>
        <div class="en">${esc(r.en)} · ${esc(r.type)}${r.type_guessed ? "*" : ""}</div>${notes}
        <div class="lcrow"><span>${esc(r.area)}</span>${amapBtn(r, "amap-s", true)}</div></div>`;
    }).join("") || `<p class="empty">ไม่พบร้าน</p>`;
  }

  function showView(v) {
    $("view-plan").hidden = v !== "plan";
    $("view-all").hidden = v !== "all";
    $("days").hidden = v !== "plan";
    document.querySelectorAll(".tab").forEach(t => t.classList.toggle("on", t.dataset.view === v));
    if (v === "plan") renderPlan(); else renderAll();
    window.scrollTo(0, 0);
  }

  let toastTimer;
  async function copy(text) {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const t = document.createElement("textarea");
      t.value = text;
      document.body.appendChild(t);
      t.select();
      document.execCommand("copy");
      t.remove();
    }
    $("toast").hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { $("toast").hidden = true; }, 1200);
  }

  document.addEventListener("click", e => {
    const b = e.target.closest("[data-copy],[data-day],[data-cat],[data-view]");
    if (!b) return;
    if (b.dataset.copy !== undefined) copy(b.dataset.copy);
    else if (b.dataset.day !== undefined) { dayIndex = Number(b.dataset.day); renderPlan(); }
    else if (b.dataset.cat !== undefined) { state.category = Number(b.dataset.cat); renderAll(); }
    else if (b.dataset.view) showView(b.dataset.view);
  });
  $("q").addEventListener("input", e => { state.query = e.target.value; renderAll(); });
  $("showx").addEventListener("change", e => { state.showExcluded = e.target.checked; renderAll(); });

  const built = `อัปเดต ${D.built}`;
  $("foot").textContent = built;
  if ("serviceWorker" in navigator) {
    const hadController = !!navigator.serviceWorker.controller;
    navigator.serviceWorker.register("sw.js");
    navigator.serviceWorker.addEventListener("controllerchange", () => { if (hadController) location.reload(); });
    navigator.serviceWorker.ready.then(() => { $("foot").textContent = `${built} · ใช้ออฟไลน์ได้`; });
  }

  showView(/[?&]view=all/.test(location.search) ? "all" : "plan");
})();
